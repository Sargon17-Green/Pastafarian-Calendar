(ns pastafari.restledger-v3-test
  (:require [clojure.edn :as edn]
            [clojure.string :as str]
            [pastafari.restledger-v3-prefix]
            [pastafari.restledger-v3-datum :as datum]
            [pastafari.alternatieve-prefix]
            [pastafari.alternatieve-p520-v2-test]
            [pastafari.poortposities :as poorten]
            [pastafari.maandnamen :as namen])
  (:import [java.security MessageDigest]
           [java.nio.charset StandardCharsets]))

(def dag -15055654N)
(def cap 3455694N)
(defn eis [ok code data]
  (when-not ok (throw (ex-info "Restledger-v3 QA" (assoc data :code code)))))
(defn privaat [ns naam]
  (or (ns-resolve ns naam) (throw (ex-info "Ontbrekende testnaad" {:naam naam}))))
(defn hash-tekst [s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes s StandardCharsets/US_ASCII)))))
(defn weigering [f]
  (try
    (f)
    (throw (ex-info "Onverwacht resultaat" {:code :unexpected-result}))
    (catch clojure.lang.ExceptionInfo e
      (let [d (ex-data e)]
        (when (= :unexpected-result (:code d)) (throw e))
        (eis (not (contains? d :date-components)) :partial-output {})
        d))))
(defn geldige-woorden [profiel]
  (let [m (count profiel)]
    (letfn [(bouw [rest woord]
              (if (every? zero? rest)
                (let [firsts (mapv #(.indexOf ^java.util.List woord %) (range 1 (inc m)))
                      lasts (mapv #(.lastIndexOf ^java.util.List woord %) (range 1 (inc m)))]
                  (if (and (= firsts (vec (sort firsts))) (= lasts (vec (sort lasts))))
                    [woord] []))
                (mapcat (fn [j]
                          (when (pos? (nth rest j))
                            (bouw (update rest j dec) (conj woord (inc j)))))
                        (range m))))]
      (vec (bouw profiel [])))))
(defn groepen [profiel woord]
  ;; Onafhankelijke boeking uit het gekozen woord, niet uit de kandidaat.
  (loop [p 1 rest (update profiel 0 dec) geopend 1 uit []]
    (if (= p (count woord))
      uit
      (let [j (nth woord p)
            r (reduce + rest)
            u (- (count rest) geopend)
            eerste (first (keep-indexed #(when (pos? %2) %1) rest))
            a? (some #(and (pos? (nth rest %))
                           (or (> (nth rest %) 1) (= % eerste))) (range geopend))
            n? (> j geopend)]
        (recur (inc p) (update rest (dec j) dec) (max geopend j)
               (cond-> uit
                 a? (conj {:pos p :groep :ACTIVE :oud (inc (* u r)) :v3 (inc (* u r))})
                 n? (conj {:pos p :groep :NEW :oud (inc (* (dec u) r)) :v3 1})))))))
(defn kleine-profiel! [p counters pick ctx old-pick old-ctx]
  (let [woorden (geldige-woorden p)
        total (bigint (count woorden))
        c (ctx) oc (old-ctx)
        prefixes (fn [w] (mapv #(subvec w 0 %) (range 1 (inc (count w)))))
        counts (frequencies (mapcat prefixes woorden))
        starts (reduce (fn [a [i w]]
                         (reduce (fn [acc x] (if (contains? acc x) acc (assoc acc x (inc i))))
                                 a (prefixes w)))
                       {} (map-indexed vector woorden))]
    (swap! counters update :profielen inc)
    (swap! counters update :woorden + (count woorden))
    (doseq [[ix w] (map-indexed vector woorden) want (prefixes w)]
      (let [rank (bigint (inc ix)) k (count want)
            g (groepen p want) used (reduce +' 0N (map :v3 g))
            x (pick p rank k 5000000N c total)
            y (old-pick p rank k 5000000N oc)]
        (eis (and (= want (:month-prefix x) (:month-prefix y))
                  (= (reduce +' 0N (map :oud g)) (:prefix-cell-upper-bound y))
                  (= used (:prefix-cell-upper-bound x))
                  (= (counts want) (get-in x [:restledger :block-total]))
                  (= (inc (- rank (starts want))) (get-in x [:restledger :rest-rank]))
                  (= (count (filter #(= :ACTIVE (:groep %)) g)) (get-in x [:restledger :active-groups]))
                  (= (count (filter #(= :NEW (:groep %)) g)) (get-in x [:restledger :new-groups])))
             :klein-verschil {:profiel p :rank rank :k k})
        (swap! counters update :vergelijkingen inc)
        (when (> used 1)
          (let [eq (pick p rank k used c total)
                low (weigering #(pick p rank k (dec used) c total))
                lastg (peek g)]
            (eis (and (= x eq) (= :bounded-prefix-budget-unproven (:code low))
                      (= used (:required-next low)) (= (:groep lastg) (:group low))
                      (= (:pos lastg) (:prefix-length low))
                      (= (:v3 lastg) (:next-charge low))) :grens-verschil low)
            (swap! counters update :grenzen inc)))))))
(defn small! []
  (let [ns 'pastafari.restledger-v3-prefix
        old-ns 'pastafari.alternatieve-prefix
        pick (privaat ns 'interne-restprefix)
        ctx (privaat ns 'new-context)
        old-pick (privaat old-ns 'interne-prefix)
        old-ctx (privaat old-ns 'new-context)
        tel (privaat ns 'suffix-count-inplace)
        afleid (privaat ns 'leid-restblok-af)
        boek (privaat ns 'betaal-restblok!)
        profielen (distinct (concat [[2 2] [2 3] [3 2] [2 2 2] [2 3 2] [3 2 2] [2 2 2 2] [4 4] [4 4 4]]
                                     (for [a [1 2 3] b [1 2 3] c [1 2 3]] [a b c])))
        counters (atom {:profielen 0 :woorden 0 :vergelijkingen 0 :grenzen 0 :fouten 0})]
    (doseq [p profielen] (kleine-profiel! p counters pick ctx old-pick old-ctx))
    (let [p [2 2 2] woorden (geldige-woorden p) total (bigint (count woorden))
          rank total k (count (peek woorden)) original @boek booked (atom false)
          f (weigering #(with-redefs-fn {tel (fn [& _] (throw (ex-info "Injected count" {:code :injected-active})))}
                           (fn [] (pick p rank k 5000000N (ctx) total))))
          g (weigering #(with-redefs-fn
                           {boek (fn [& args] (let [v (apply original args)] (reset! booked true) v))
                            afleid (fn [& _] (eis @booked :not-precharged {})
                                     (throw (ex-info "Injected residual" {:code :injected-new})))}
                           (fn [] (pick p rank k 5000000N (ctx) total))))]
      (eis (= :injected-active (:code f)) :active-fault f)
      (eis (= :injected-new (:code g)) :new-fault g)
      (swap! counters update :fouten + 2))
    (eis (and (= 33 (:profielen @counters)) (= 1558 (:woorden @counters))
              (= 17592 (:vergelijkingen @counters)) (= 2 (:fouten @counters)))
         :onvolledige-matrix @counters)
    @counters))

(defn binnen? [t]
  (and (<= 0 (:elapsed-nanos t) 90000000000N)
       (<= 0 (:heap-delta-bytes t) 268435456)
       (<= 0 (:dp-cell-writes t) 5000000N)
       (<= 0 (:scalar-primitives t) 550000000000N)
       (<= 0 (:bit-work t) 65000000000000000000000N)
       (<= (:live-payload-upper-bound-bits t) 1000000000N)
       (<= (:max-word-bits t) (:word-bits t))
       (= 90000000000 (:wall-limit-nanos t))
       (= 268435456 (:heap-delta-limit-bytes t))
       (= 5000000N (:dp-cell-write-limit t))))
(defn canoniek! [mode dir]
  (let [proof (edn/read-string (slurp (str dir "/oracle.edn")))
        input (edn/read-string (slurp (str dir "/oracle-input.edn")))
        expected ((privaat 'pastafari.alternatieve-p520-v2-test 'normative-fields) proof)
        lijn (poorten/bouw-poortlijn 128N)]
    (eis (and (= [5000N 7N 17N 27N 18N] expected)
              (= (:profile proof) (:profile input))
              (= (:rank-sha256 proof) (hash-tekst (:rank input))))
         :oracle-identiteit {})
    (if (= mode "exact")
      (let [x (datum/kies-prefixdatum-restledger-v3-opt-in lijn dag dag 128N cap)
            digest (hash-tekst (str/join "," (map str (:month-prefix x))))
            t (:whole-call-telemetry x)
            m (:restledger x)]
        (eis (and (= expected (:date-components x))
                  (= (:profile input) (:month-lengths x))
                  (= (bigint (:total input)) (:root-total m))
                  (= 519 (:active-groups m)) (= 32 (:new-groups m))
                  (= 520N (:prefix-position x)) (= cap (:month-prefix-cell-upper-bound x))
                  (= (:prefix-sha256 (:success proof)) digest)
                  (= :canonical-p520-restledger-v3 (:budget-contract x))
                  (= :bounded-prefix-only (:date-proof-scope x))
                  (false? (:month-weaving-computed? x))
                  (false? (:full-frame-buffer-allocated? x))
                  (true? (:production-date-selection-invoked? x))
                  (binnen? t)) :canoniek-verschil {:telemetrie t :ledger m :velden (:date-components x) :digest digest})
        {:velden (:date-components x) :onafhankelijk expected :prefix (:month-prefix x)
         :prefix-sha256 digest :billed cap :restledger m :telemetrie t
         :contract (:budget-contract x) :transport (:streaming-transport x)})
      (let [called (atom false)
            low (with-redefs [namen/maandnamen-op-rang
                              (fn [& _] (reset! called true)
                                (throw (ex-info "Naam na weigering" {:code :unexpected-name})))]
                  (weigering #(datum/kies-prefixdatum-restledger-v3-opt-in lijn dag dag 128N (dec cap))))]
        (eis (and (= :bounded-prefix-budget-unproven (:code low))
                  (= :ACTIVE (:group low)) (= 519 (:prefix-length low))
                  (= (dec cap) (:billed-before low) (:budget low))
                  (= 1N (:next-charge low)) (= cap (:required-next low))
                  (not @called) (binnen? (:alternative-c-telemetry low)))
             :canonieke-weigering low)
        {:weigering low :naamselectie @called}))))

(defn -main [mode dir]
  (let [out (str dir "/resultaat.edn")
        identity {:project-id "PC-BRANCH-CLOJURE-DUTCH"
                  :head (System/getenv "GITHUB_SHA") :run (System/getenv "GITHUB_RUN_ID")
                  :attempt (System/getenv "GITHUB_RUN_ATTEMPT") :mode mode
                  :stage2-accepted? false :integrated? false}]
    (spit out (pr-str (assoc identity :result :STARTED)))
    (try
      (let [data (case mode "small" (small!) ("exact" "minus") (canoniek! mode dir))]
        (spit out (str (pr-str (assoc identity :result :PASS_RESTLEDGER_V3_QA_ONLY :data data)) "\n"))
        (println "PASS_RESTLEDGER_V3_QA_ONLY" mode))
      (catch Throwable e
        (spit out (str (pr-str (assoc identity :result :NOT_ACCEPTED :error (.getMessage e) :data (ex-data e))) "\n"))
        (throw e)))))
