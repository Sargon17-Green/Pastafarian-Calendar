(ns pastafari.alternatieve-prefix-test
  (:require [clojure.test :refer [deftest is]]
            [pastafari.alternatieve-prefix :as alt]))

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

;; De groep wordt afgeleid uit de expliciete woordenfamilie, niet uit de DP.
(defn- expected-charge [family prefix m n]
  (loop [i 1 total 0N]
    (if (= i (count prefix)) total
      (let [prior (subvec prefix 0 i)
            opened (apply max prior)
            candidates (set (map #(nth % i)
                                 (filter #(= prior (subvec % 0 i)) family)))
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
  ;; Exhaustive full rank/position checks for the two-month cases; a
  ;; three-month subset keeps this first native gate bounded.
  (doseq [profile [[4 4] [4 5] [5 4] [4 4 4]]
          :let [family (words profile) n (reduce + profile)]
          idx (if (= 3 (count profile)) (distinct [0 (quot (count family) 2) (dec (count family))]) (range (count family)))
          p (range 1 n)
          :let [prefix (subvec (nth family idx) 0 p)
                charge (expected-charge family prefix (count profile) n)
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
