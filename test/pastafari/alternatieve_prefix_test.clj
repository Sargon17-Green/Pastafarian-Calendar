(ns pastafari.alternatieve-prefix-test
  (:require [clojure.string :as string]
            [clojure.test :refer [deftest is]]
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


(defn- private-var [symbol]
  (or (ns-resolve 'pastafari.alternatieve-prefix symbol)
      (throw (ex-info "Private test target missing" {:symbol symbol}))))


(defn- reachable-states [profile]
  (let [moves (private-var 'legal-moves)]
    (loop [pending [[profile 0 0]]
           seen #{}]
      (if (empty? pending)
        seen
        (let [state (peek pending)
              children (->> (moves state) (map second) distinct (remove seen))]
          (recur (into (pop pending) children) (conj seen state)))))))

(deftest p2122-optimized-suffix-equivalence
  (let [context-fn (private-var 'new-context)
        suffix-count (private-var 'suffix-count-inplace)
        binomial (private-var 'binomial)
        cached-binomial (private-var 'binomial-product-cached-exact)
        weights-fn (private-var 'p2122-binomial-weights)
        weight-context (assoc (context-fn) :budget-contract :canonical-p2122-v1)
        weights (weights-fn weight-context 5 10)]
    (is (= [1N 4N 10N 20N 35N 56N]
           (mapv #(aget ^objects weights %) (range 6))))
    (doseq [[n k] [[10 3] [123 50] [4243 120]]]
      (is (= (binomial nil n k) (cached-binomial weight-context n k))))
    (doseq [profile [[4 4] [4 5] [5 4] [4 4 4]]]
      (let [legacy-context (context-fn)
            p2122-context (assoc (context-fn) :budget-contract :canonical-p2122-v1)]
        (doseq [state (reachable-states profile)]
          (is (= (suffix-count state legacy-context)
                 (suffix-count state p2122-context))
              (str "profile=" profile " state=" state)))
        (is (pos? (.size ^java.util.HashMap
                         (:p2122-binomial-weight-cache p2122-context))))))))

(defn- frame-string [profile position rank]
  (str "{\"profile\":[" (string/join "," (map str profile))
       "],\"p\":" position ",\"rank\":\"" rank "\"}"))

(defn- invalid-frame-chunks [size]
  (loop [remaining size chunks []]
    (if (zero? remaining)
      chunks
      (let [part (min 4096 remaining)]
        (recur (- remaining part)
               (conj chunks (byte-array (repeat part (byte 120)))))))))

(deftest exact-and-one-over-alternative-admission
  (let [certificate-fn (private-var 'alternative-admission-certificate)
        failure-fn (private-var 'admission-failure)
        limits @(private-var 'alternative-admission-limits)
        profile [103 119 108 107 112 95 116 113 117 70 85 120 111 122 110 75 116
                 107 121 122 100 93 119 106 80 114 123 117 113 114 117 102 122]
        certificate (certificate-fn profile 520)]
    (is (= {:B 42860N :W 85722N :Q 17128N
            :scalar 548176392704N :bit 64451838941170797954816N :payload 987726308N}
           (select-keys certificate [:B :W :Q :scalar :bit :payload])))
    (is (nil? (failure-fn limits limits)))
    (doseq [dimension [:scalar :bit :payload]]
      (is (= dimension (failure-fn (update limits dimension inc) limits)))
      (is (= dimension (failure-fn limits (update limits dimension dec)))))))

(deftest exact-and-one-over-streaming-transport
  (let [chunk-exact (refusal #(alt/prefix-kern-stream
                               [(byte-array (repeat 4096 (byte 120)))] [4 4] 1N 1 1N))
        chunk-over (refusal #(alt/prefix-kern-stream
                              [(byte-array (repeat 4097 (byte 120)))] [4 4] 1N 1 1N))
        frame-exact (refusal #(alt/prefix-kern-stream
                               (invalid-frame-chunks 176120) [4 4] 1N 1 1N))
        frame-over (refusal #(alt/prefix-kern-stream
                              (invalid-frame-chunks 176121) [4 4] 1N 1 1N))]
    (is (= :grammar (:code chunk-exact)))
    (is (= :chunk-size (:code chunk-over)))
    (is (= :grammar (:code frame-exact)))
    (is (= :frame-size (:code frame-over)))))

(deftest rank-buffer-width-and-post-admission-bit-width
  (let [certificate-fn (private-var 'alternative-admission-certificate)
        parser (private-var 'parse-streamed-frame)
        context-fn (private-var 'whole-call-context)
        rank-parser (private-var 'parse-rank-after-admission)
        ledger-fn (private-var 'new-arithmetic-ledger)
        profile [4 4]
        certificate (certificate-fn profile 1)
        capacity (int (:B certificate))
        exact-rank (apply str (repeat capacity "1"))
        over-rank (str exact-rank "1")
        exact-frame (ascii (frame-string profile 1 exact-rank))
        over-frame (ascii (frame-string profile 1 over-rank))
        parsed (parser [exact-frame] (context-fn))
        over (refusal #(parser [over-frame] (context-fn)))]
    (is (= capacity (:rank-capacity parsed)))
    (is (= capacity (alength ^bytes (:rank-bytes parsed))))
    (is (= :rank-width (:code over)))
    (let [context (context-fn)
          ledger (ledger-fn certificate)
          context (assoc context :ledger ledger)
          large-frame (ascii (frame-string profile 1 (apply str (repeat capacity "9"))))
          large-parsed (parser [large-frame] context)
          failed (refusal #(rank-parser large-parsed certificate context))]
      (is (= :alternative-c-word-width (:code failed))))))

(deftest invalid-profile-and-position-edges
  (doseq [profile [[3 5] [4] (vec (repeat 34 4)) (vec (repeat 33 123))]]
    (let [failed (refusal #(alt/prefix-kern-stream
                            [(ascii (frame-string profile 1 "1"))] profile 1N 1 1N))]
      (is (= :profile-scope (:code failed)))))
  (let [leading-zero (refusal #(alt/prefix-kern-stream
                                  [(ascii (frame-string [4 4] 0 "1"))]
                                  [4 4] 1N 0 1N))]
    (is (= :leading-zero (:code leading-zero))))
  (let [out-of-range (refusal #(alt/prefix-kern-stream
                                [(ascii (frame-string [4 4] 8 "1"))]
                                [4 4] 1N 8 1N))]
    (is (= :position-scope (:code out-of-range)))))
