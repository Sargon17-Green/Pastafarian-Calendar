(ns pastafari.alternatieve-prefix-test
  (:require [clojure.test :refer [deftest is]]
            [pastafari.alternatieve-prefix :as alt]
            [pastafari.maandweving :as weving]))

;; Onafhankelijke enumeratie: eerste en laatste voorkomens moeten beide
;; in maandvolgorde staan. Geen productie-unranking of invoeg-DP.
(defn- words [profile]
  (let [m (count profile)]
    (letfn [(walk [remaining prefix]
              (if (every? zero? remaining)
                (let [firsts (mapv #(.indexOf ^java.util.List prefix %) (range 1 (inc m)))
                      lasts (mapv #(.lastIndexOf ^java.util.List prefix %) (range 1 (inc m)))]
                  (if (and (apply < firsts) (apply < lasts)) [prefix] []))
                (mapcat (fn [i]
                          (when (pos? (nth remaining i))
                            (walk (update remaining i dec) (conj prefix (inc i)))))
                        (range m))))]
      (vec (walk profile [])))))

;; Literal prefix index derived only from independent word enumeration.
(defn- candidate-index [family]
  (reduce (fn [index word]
            (reduce (fn [idx i]
                      (update idx (subvec word 0 i) (fnil conj #{}) (nth word i)))
                    index (range 1 (count word))))
          {} family))

;; De groep wordt afgeleid uit de expliciete woordenfamilie, niet uit de DP.
(defn- expected-charge [index prefix m n]
  (loop [i 1 total 0N]
    (if (= i (count prefix)) total
      (let [prior (subvec prefix 0 i)
            opened (apply max prior)
            candidates (get index prior)
            chosen (nth prefix i)
            remaining (- n i)
            active-charge (if (some #(<= % opened) candidates)
                            (+ 1 (* (- m opened) remaining)) 0)
            new-charge (if (> chosen opened)
                         (+ 1 (* (- m opened 1) remaining)) 0)]
        (recur (inc i) (+ total active-charge new-charge))))))

(defn- refusal [f]
  (try (f) nil (catch clojure.lang.ExceptionInfo e (ex-data e))))

(deftest exact-small-family
  ;; All ranks and all interior positions, including the three-month family.
  (doseq [profile [[4 4] [4 5] [5 4] [4 4 4]]
          :let [family (words profile) index (candidate-index family)
                n (reduce + profile)]
          idx (range (count family))
          p (range 1 n)
          :let [prefix (subvec (nth family idx) 0 p)
                charge (expected-charge index prefix (count profile) n)
                budget (max 1 charge)
                actual (alt/prefix-kern profile (inc idx) p budget)]]
    (is (= prefix (:month-prefix actual)))
    (is (= charge (:prefix-cell-upper-bound actual)))
    (is (= (peek prefix) (:month-id actual)))
    (is (= (count (filter #(= (peek prefix) %) prefix)) (:day-in-month actual)))
    (when (> charge 1)
      (let [failure (refusal #(alt/prefix-kern profile (inc idx) p (dec charge)))]
        (is (= :bounded-prefix-budget-unproven (:code failure)))
        (is (> (:required-next failure) (:budget failure)))
        (is (not (contains? failure :month-prefix)))))))

(deftest validation-precedence
  (doseq [[args code] [[[[] 0 0 0] :invalid-prefix-profile]
                      [[[4 4] 0 0 0] :invalid-prefix-position]
                      [[[4 4] 0 1 0] :invalid-weaving-budget]
                      [[[4 4] 0 1 5000001] :invalid-weaving-budget]
                      [[[4 4] 0 1 1] :invalid-weaving-rank]]]
    (is (= code (:code (refusal #(apply alt/prefix-kern args)))))))

(deftest independently-counted-families
  (doseq [profile [[4 4] [4 5] [5 4] [4 4 4]]]
    (let [family (words profile)]
      (is (= (count family) (weving/aantal-wevingen-groot profile)))
      (is (= (count family) (count (set family))))
      (is (= family (vec (sort family))))))
  ;; Independently enumerated: 1301 words x 11 interior positions.
  (is (= 1301 (count (words [4 4 4])))))

(deftest blocked-group-before-counting
  ;; Instrument actual functions; no stubs in the exhaustive differential.
  (let [bill-var (ns-resolve 'pastafari.alternatieve-prefix 'betaal-groep!)
        count-var (ns-resolve 'pastafari.alternatieve-prefix 'suffix-count-inplace)
        original-bill @bill-var
        original-count @count-var
        last-rank (count (words [4 4]))]
    (doseq [[rank budget group expected-events]
            [[1 7 :ACTIVE [[:bill :ACTIVE] [:blocked :ACTIVE]]]
             [last-rank 8 :NEW [[:bill :ACTIVE] [:count]
                               [:bill :NEW] [:blocked :NEW]]]]]
      (let [events (atom [])
            failure
            (with-redefs-fn
              {bill-var (fn [context counts opened group budget billed position]
                          (swap! events conj [:bill group])
                          (try (original-bill context counts opened group budget billed position)
                               (catch clojure.lang.ExceptionInfo e
                                 (swap! events conj [:blocked group])
                                 (throw e))))
               count-var (fn [state context]
                           (swap! events conj [:count])
                           (original-count state context))}
              #(refusal (fn [] (alt/prefix-kern [4 4] rank 2 budget))))]
        (is (= :bounded-prefix-budget-unproven (:code failure)))
        (is (= group (:group failure)))
        (is (= (inc budget) (:required-next failure)))
        (is (= expected-events @events))
        (is (not (contains? failure :month-prefix)))))))

(defn- ascii [s] (.getBytes s java.nio.charset.StandardCharsets/US_ASCII))

(deftest streamed-internal-frame
  (let [profile [4 4]
        family (words profile)
        index (candidate-index family)
        rank (count family)
        prefix (subvec (peek family) 0 2)
        charge (expected-charge index prefix 2 8)
        frame (ascii (str "{\"profile\":[4,4],\"p\":2,\"rank\":\"" rank "\"}"))
        n (alength frame)]
    (doseq [split (range 1 n)]
      (let [chunks [(java.util.Arrays/copyOfRange frame 0 split)
                    (java.util.Arrays/copyOfRange frame split n)]
            actual (alt/prefix-kern-stream chunks profile rank 2 charge)]
        (is (= prefix (:month-prefix actual)))
        (is (= charge (:prefix-cell-upper-bound actual)))
        (is (= n (get-in actual [:streaming-transport :frame-bytes])))
        (is (= 2 (get-in actual [:streaming-transport :chunk-count])))
        (is (true? (get-in actual [:streaming-transport :rank-decoded-after-admission?])))))
    (let [failed (refusal #(alt/prefix-kern-stream [frame] profile rank 2 (dec charge)))]
      (is (= :bounded-prefix-budget-unproven (:code failed)))
      (is (not (contains? failed :month-prefix))))
    (doseq [[chunks p r position budget code]
            [[[frame] [4 5] rank 2 charge :alternative-c-frame-mismatch]
             [[frame] profile (dec rank) 2 charge :alternative-c-frame-mismatch]
             [[frame] profile rank 3 charge :alternative-c-frame-mismatch]
             [[frame] profile rank 2 0 :invalid-weaving-budget]
             [[] profile rank 2 charge :chunk-size]
             [[(byte-array 4097)] profile rank 2 charge :chunk-size]
             [(vec (repeat 44 (byte-array 4096))) profile rank 2 charge :frame-size]
             [[(java.util.Arrays/copyOfRange frame 0 (dec n))] profile rank 2 charge :truncated]
             [[(ascii "{\"profile\":[4,4],\"p\":2,\"rank\":\"01\"}")] profile rank 2 charge :leading-zero]
             [[(ascii (str "{\"profile\":[4,4],\"p\":2,\"rank\":\"" rank "\"}x"))] profile rank 2 charge :trailing-bytes]]]
      (let [failed (refusal #(alt/prefix-kern-stream chunks p r position budget))]
        (is (= code (:code failed)))
        (is (not (contains? failed :month-prefix)))))))
