(ns pastafari.alternatieve-p3332-v1-test
  (:require [clojure.edn :as edn]
            [clojure.string :as string]
            [pastafari.alternatieve-datumprojectie :as adapter]
            [pastafari.alternatieve-prefix :as prefix]
            [pastafari.dagfundament :as dagen]
            [pastafari.keuzestroom :as keuzes]
            [pastafari.koteletverdeling :as verdelingen]
            [pastafari.maandlengtes :as lengtes]
            [pastafari.maandnamen :as namen]
            [pastafari.maandrang :as rang]
            [pastafari.maandweving :as weving]
            [pastafari.normative-oracle :as oracle]
            [pastafari.poortposities :as poorten])
  (:import [java.security MessageDigest]
           [java.nio.charset StandardCharsets]
           [java.util Arrays]))

(def ^:private day -15055694N)
(def ^:private search-budget 128N)
(def ^:private position 3332N)
(def ^:private cap 8579804N)
(def ^:private expected-profile-sha
  "b290832a92b40ad3233d5c13d7ea73b8e891d22a5a98c7d756d3febe29df35c9")
(def ^:private expected-rank-sha
  "cbae80b00460b3032e1ecb803ed6310750fded100208a6440977cd802c51c819")
(def ^:private expected-prefix-sha
  "1ac0ecade1ffc8a722df5307ecf4836bd3a511db60aca4678035c31148d02d37")
(def ^:private output "qa/clojure-dutch/discovery24_p3332_v1_native.edn")
(def ^:private input-path "qa/clojure-dutch/discovery24_p3332_v1_input.json")
(def ^:private oracle-path "qa/clojure-dutch/discovery24_p3332_v1_oracle.edn")

(defn- require! [ok code details]
  (when-not ok
    (throw (ex-info "p3332 v1 gate" (assoc details :code code)))))

(defn- sha [s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes s StandardCharsets/US_ASCII)))))

(defn- within? [t]
  (and (<= (:elapsed-nanos t) 180000000000N)
       (<= (:heap-delta-bytes t) 268435456)
       (<= (:dp-cell-writes t) 11000000N)
       (<= (:scalar-primitives t) 5600000000000N)
       (<= (:bit-work t) 820000000000000000000000N)
       (<= (:live-payload-upper-bound-bits t) 1550000000N)
       (<= (:max-word-bits t) (:word-bits t))
       (= 180000000000 (:wall-limit-nanos t))
       (= 268435456 (:heap-delta-limit-bytes t))
       (= 11000000N (:dp-cell-write-limit t))
       (= 5600000000000N (:scalar-limit t))
       (= 820000000000000000000000N (:bit-limit t))
       (= 1550000000N (:payload-limit t))))

(defn- refusal [f]
  (let [called (atom false)
        data (with-redefs [namen/maandnamen-op-rang
                           (fn [& _]
                             (reset! called true)
                             (throw (ex-info "Unexpected name selection"
                                             {:code :unexpected-name-selection})))]
               (try (f) nil
                    (catch clojure.lang.ExceptionInfo e (ex-data e))))]
    (require! (and data (not @called) (not (contains? data :date-components)))
              :refusal-not-closed {:data data :name-selection @called})
    data))

(defn- private-var [symbol]
  (or (ns-resolve 'pastafari.alternatieve-prefix symbol)
      (throw (ex-info "Private test target missing" {:symbol symbol}))))

(defn- binomial-product-qa! []
  (let [old (private-var 'binomial)
        product (private-var 'binomial-product-exact)
        cases (concat (for [n (range 31) k (range (inc n))] [n k])
                      (for [n [122 123 1024 3699 3700]
                            k [0 1 2 17 61 121 122]
                            :when (<= k n)] [n k]))
        ledger ((private-var 'new-arithmetic-ledger) {:W 88866N :payload 1311791198N})
        context {:ledger ledger}]
    (doseq [[n k] cases]
      (require! (= (old n k) (product nil n k))
                :binomial-product-mismatch {:n n :k k}))
    (require! (= (old 100 7) (product context 100 7))
              :binomial-product-ledger-value {})
    (require! (= {:add 7 :sub 1 :mul 14 :div 1 :mod 1 :compare 0}
                 @(:ops ledger))
              :binomial-product-ledger-drift {:actual @(:ops ledger)})
    {:cases (count cases) :ledger-ops @(:ops ledger) :result :PASS}))

(defn- binomial-factorial-cache-qa! []
  (let [old (private-var 'binomial)
        cached (private-var 'binomial-product-cached-exact)
        context (assoc ((private-var 'new-context)) :budget-contract :canonical-p3332-v1)
        cases (concat (for [n (range 31) k (range (inc n))] [n k])
                      (for [n [122 123 1024 3699 3700]
                            k [0 1 2 17 61 121 122]
                            :when (<= k n)] [n k]))
        ledger ((private-var 'new-arithmetic-ledger) {:W 88866N :payload 1311791198N})
        charged (assoc ((private-var 'new-context) {:ledger ledger})
                       :budget-contract :canonical-p3332-v1)
        cache (:suffix-cache charged)]
    (doseq [[n k] cases]
      (require! (= (old n k) (cached context n k))
                :binomial-factorial-cache-mismatch {:n n :k k}))
    (require! (<= (.size ^java.util.LinkedHashMap (:suffix-cache context)) 122)
              :binomial-factorial-cache-key-bound {})
    (require! (= (old 100 7) (cached charged 100 7))
              :binomial-factorial-cache-miss-value {})
    (require! (= (old 101 7) (cached charged 101 7))
              :binomial-factorial-cache-hit-value {})
    (require! (= {:add 14 :sub 2 :mul 21 :div 2 :mod 2 :compare 0}
                 @(:ops ledger))
              :binomial-factorial-cache-ledger-drift {:actual @(:ops ledger)})
    (require! (= 2 @(:control-count ledger))
              :binomial-factorial-cache-control-drift {})
    (require! (= 1 (.size ^java.util.LinkedHashMap cache))
              :binomial-factorial-cache-reuse-drift {})
    (require! (.containsKey ^java.util.LinkedHashMap cache
                            [:canonical-p3332-v1 :binomial-factorial 7])
              :binomial-factorial-cache-key-missing {})
    ;; Vul dezelfde LRU met verschillende gewone suffixsleutels.
    ;; De echte P3332-factorialsleutel moet verdwijnen; er is geen aparte cache.
    (doseq [i (range 2048)]
      ((private-var 'cache-put!) cache [[i] 0 0] 1N))
    (require! (and (= 2048 (.size ^java.util.LinkedHashMap cache))
                   (not (.containsKey ^java.util.LinkedHashMap cache
                                      [:canonical-p3332-v1 :binomial-factorial 7])))
              :binomial-factorial-cache-eviction-drift {})
    (require! (= (old 102 7) (cached charged 102 7))
              :binomial-factorial-cache-recompute-value {})
    (require! (and (= 2048 (.size ^java.util.LinkedHashMap cache))
                   (= {:add 21 :sub 3 :mul 35 :div 3 :mod 3 :compare 0}
                      @(:ops ledger))
                   (= 3 @(:control-count ledger)))
              :binomial-factorial-cache-recompute-ledger-drift {})
    {:cases (count cases) :cache-limit 2048 :ledger-ops @(:ops ledger)
     :result :PASS}))

(defn- profile-sha [profile]
  (sha (string/join "," (map str profile))))

(defn- rank-sha [rank]
  (sha (str rank)))

(defn write-canonical-input! []
  (let [source (System/getenv "GITHUB_SHA")
        line (poorten/bouw-poortlijn search-budget)
        production-basis (lengtes/kies-maandlengtes line day day search-budget)
        production-year (:year production-basis)
        production-profile (:month-lengths production-basis)
        normative-state (oracle/new-gate-state)
        normative-year (oracle/find-target-year normative-state day day)
        first-day (inc (:open-gate-day normative-year))
        sauce (oracle/sauce day first-day)
        month-count (oracle/choose-month-count sauce normative-year)
        normative-profile (oracle/choose-month-lengths sauce normative-year month-count)
        normative-total (weving/aantal-wevingen-groot normative-profile)
        normative-rank (oracle/choose-rank
                        (oracle/ask-bowl sauce 4N oracle/seal-month-weaving)
                        normative-total)
        production-sauce (verdelingen/structuur-saus day production-year)
        production-total (weving/aantal-wevingen-groot production-profile)
        production-rank (keuzes/kies-rang
                         (keuzes/vraag-kom production-sauce 4N 32N)
                         production-total)
        open (:open-gate-day production-year)
        close (:close-gate-day production-year)
        selected-position (-' day open)
        profile-digest (profile-sha production-profile)
        rank-digest (rank-sha production-rank)
        year-days (reduce +' 0N production-profile)]
    (require! (re-matches #"[0-9a-f]{40}" (or source "")) :source-sha-missing {})
    (require! (= (-' dagen/stichtingsdag 23N) day) :calculation-anchor-drift {})
    (require! (and (= (:number production-year) (:number normative-year))
                   (= open (:open-gate-day normative-year))
                   (= close (:close-gate-day normative-year))
                   (= production-profile normative-profile)
                   (= production-total normative-total)
                   (= production-rank normative-rank))
              :production-normative-selection-mismatch
              {:production-year production-year :normative-year normative-year
               :production-profile production-profile :normative-profile normative-profile})
    (require! (and (= 5000N (:number production-year))
                   (= -15059026N open) (= -15055326N close)
                   (= 41 (count production-profile)) (= 41N month-count)
                   (= 3700N year-days) (= 3332N selected-position)
                   (= expected-profile-sha profile-digest)
                   (= expected-rank-sha rank-digest))
              :canonical-p3332-identity-mismatch
              {:year (:number production-year) :open open :close close
               :month-count (count production-profile) :days year-days
               :position selected-position :profile-sha256 profile-digest
               :rank-sha256 rank-digest})
    (spit input-path
          (str "{\"project_id\":\"PC-BRANCH-CLOJURE-DUTCH\""
               ",\"source_sha\":\"" source "\""
               ",\"calculation_day\":" day
               ",\"target_day\":" day
               ",\"year\":" (:number production-year)
               ",\"open_gate_day\":" open
               ",\"close_gate_day\":" close
               ",\"search_budget\":" search-budget
               ",\"month_count\":" month-count
               ",\"year_days\":" year-days
               ",\"position\":" selected-position
               ",\"profile\":[" (string/join "," (map str production-profile)) "]"
               ",\"weaving_total\":\"" production-total "\""
               ",\"weaving_rank\":\"" production-rank "\""
               ",\"production_weaving_rank\":\"" production-rank "\""
               ",\"profile_sha256\":\"" profile-digest "\""
               ",\"rank_sha256\":\"" rank-digest "\""
               ",\"production_year_matches_normative\":true"
               ",\"production_profile_matches_normative\":true"
               ",\"production_rank_matches_normative\":true"
               "}\n"))
    (println "P3332_V1_INPUT_READY" source profile-digest rank-digest)
    {:source-sha source :profile-sha256 profile-digest :rank-sha256 rank-digest
     :position selected-position :year-days year-days}))

(defn- canonical-rank []
  (let [json (slurp input-path)
        match (re-find #"\"weaving_rank\"\s*:\s*\"([0-9]+)\"" json)]
    (require! match :canonical-rank-missing {})
    (bigint (second match))))

(defn- frame-chunks
  ([profile rank] (frame-chunks profile rank position))
  ([profile rank p]
   (let [frame (str "{\"profile\":[" (string/join "," (map str profile))
                    "],\"p\":" p ",\"rank\":\"" rank "\"}")
         ^bytes bytes (.getBytes frame StandardCharsets/US_ASCII)
         length (alength bytes)]
     (loop [offset 0 chunks []]
       (if (= offset length)
         chunks
         (let [end (min length (+ offset 4096))]
           (recur end (conj chunks (Arrays/copyOfRange bytes offset end)))))))))

(defn- versioned-context []
  (prefix/begin-call-context :canonical-p3332-v1))

(defn- versioned-input-qa [profile rank]
  (let [bad-profile (-> profile (update 0 inc) (update 1 dec))
        rank-text (str rank)
        bad-rank-text (str (subs rank-text 0 (dec (count rank-text)))
                           (if (= \0 (last rank-text)) "1" "0"))
        bad-rank (bigint bad-rank-text)
        profile-failure
        (refusal #(prefix/prefix-kern-stream-in-context
                   (versioned-context) (frame-chunks bad-profile rank)
                   bad-profile rank position cap))
        rank-failure
        (refusal #(prefix/prefix-kern-stream-in-context
                   (versioned-context) (frame-chunks profile bad-rank)
                   profile bad-rank position cap))
        position-failure
        (refusal #(prefix/prefix-kern-stream-in-context
                   (versioned-context) (frame-chunks profile rank 3331)
                   profile rank 3331 cap))]
    (require! (= :alternative-p3332-v1-input-mismatch (:code profile-failure))
              :malformed-profile-not-refused profile-failure)
    (require! (= :alternative-p3332-v1-input-mismatch (:code rank-failure))
              :malformed-rank-not-refused rank-failure)
    (require! (= :alternative-p3332-v1-input-mismatch (:code position-failure))
              :malformed-position-not-refused position-failure)
    {:malformed-profile-code (:code profile-failure)
     :malformed-profile-sum-preserved? (= (reduce +' 0N profile)
                                          (reduce +' 0N bad-profile))
     :malformed-rank-code (:code rank-failure)
     :malformed-rank-digit-count-preserved? (= (count rank-text) (count bad-rank-text))
     :malformed-position-code (:code position-failure)}))

(defn- resource-refusal-qa [profile rank]
  (let [limits-var (private-var 'p3332-v1-admission-limits)
        rank-parser-var (private-var 'parse-rank-after-admission)
        original-limits @limits-var
        certificate-fn (private-var 'alternative-admission-certificate)
        admission-failure-fn (private-var 'admission-failure)
        certificate (certificate-fn profile position)
        injected-limit (dec (:scalar certificate))
        context (versioned-context)
        rank-decoded? (atom false)
        failure
        (with-redefs-fn
          {limits-var (assoc original-limits :scalar injected-limit)
           rank-parser-var (fn [& _]
                             (reset! rank-decoded? true)
                             (throw (ex-info "Unexpected rank decode"
                                             {:code :unexpected-rank-decode})))}
          #(refusal
            (fn []
              (prefix/prefix-kern-stream-in-context
               context (frame-chunks profile rank) profile rank position cap))))
        telemetry (prefix/call-telemetry context)]
    (require! (= :alternative-c-resource-bound (:code failure))
              :resource-bound-not-refused failure)
    (require! (= :scalar (:dimension failure))
              :resource-refusal-wrong-dimension failure)
    (require! (nil? (admission-failure-fn certificate original-limits))
              :canonical-p3332-outside-configured-limits certificate)
    (require! (= (inc injected-limit) (get-in failure [:certificate :scalar]))
              :resource-refusal-boundary-invalid failure)
    (require! (false? @rank-decoded?)
              :resource-refusal-decoded-rank failure)
    (require! (and (zero? (:dp-cell-writes telemetry))
                   (zero? (:scalar-primitives telemetry)))
              :resource-refusal-performed-work telemetry)
    {:dimension (:dimension failure)
     :certificate-scalar (get-in failure [:certificate :scalar])
     :injected-scalar-limit injected-limit
     :rank-decoded-after-admission? @rank-decoded?
     :dp-cell-writes (:dp-cell-writes telemetry)
     :scalar-primitives (:scalar-primitives telemetry)}))

(defn- normative-fields [proof]
  (let [state (oracle/new-gate-state)
        year (oracle/find-target-year state day day)
        sauce (oracle/sauce day (inc (:open-gate-day year)))
        count-cutlets (oracle/choose-cutlet-count sauce year)
        partition (oracle/choose-cutlet-partition state day sauce year count-cutlets)
        cutlets (oracle/materialize-cutlets state year partition
                                           (oracle/choose-cutlet-names sauce count-cutlets))
        cutlet (some #(when (<= (:first-day %) day (:last-day %)) %) cutlets)
        month-count (oracle/choose-month-count sauce year)
        profile (oracle/choose-month-lengths sauce year month-count)
        names (oracle/choose-month-names sauce month-count)
        success (:success proof)]
    (require! (and (= position (-' day (:open-gate-day year)))
                   (= profile (:profile proof))
                   (= 41N month-count)
                   (= 3700N (reduce +' 0N profile))
                   (= 17N (:month-id success))
                   (= 110N (:day-in-month success))
                   cutlet)
              :normative-identity {})
    [(:number year) (:name-index cutlet) (inc (-' day (:first-day cutlet)))
     (nth names (dec (int (:month-id success))))
     (:day-in-month success)]))

(defn run-native! []
  (let [source (System/getenv "GITHUB_SHA")
        evidence (atom {:project-id "PC-BRANCH-CLOJURE-DUTCH" :source-sha source
                        :github-run-id (System/getenv "GITHUB_RUN_ID")
                        :stage2 :OPEN :stage2-accepted? false :result :NOT_ACCEPTED})
        save! #(spit output (str (pr-str @evidence) "\n"))]
    (save!)
    (try
      (let [proof (edn/read-string (slurp oracle-path))
            _ (require! (and (re-matches #"[0-9a-f]{40}" (or source ""))
                             (= source (:source-sha proof))
                             (= "PC-BRANCH-CLOJURE-DUTCH" (:project-id proof)))
                        :source-mismatch {})
            profile (:profile proof)
            rank (canonical-rank)
            _ (require! (and (= (:rank-sha256 proof) (rank-sha rank))
                             (= expected-profile-sha (profile-sha profile))
                             (= expected-rank-sha (rank-sha rank))
                             (= 5704 (count (str rank))))
                        :canonical-rank-or-profile-mismatch {})
            _ (require! (and (= expected-prefix-sha (get-in proof [:success :prefix-sha256]))
                             (= expected-prefix-sha (get-in proof [:inplace-success :prefix-sha256]))
                             (= 8579804 (get-in proof [:success :production-shared-cost]))
                             (= 8579804 (get-in proof [:inplace-success :billed]))
                             (= 6018028 (get-in proof [:inplace-success :dp-cell-writes]))
                             (= 3331 (get-in proof [:minus-one :prefix-length]))
                             (= 8579804 (get-in proof [:minus-one :required-next]))
                             (= 28 (get-in proof [:legacy-refusal :refusal-position]))
                             (= 5020237 (get-in proof [:legacy-refusal :required-next]))
                             (= 5020237 (get-in proof [:inplace-legacy-refusal :required-next])))
                        :independent-oracle-disagreement {})
            _ (swap! evidence assoc :binomial-product-qa (binomial-product-qa!)
                     :binomial-factorial-cache-qa (binomial-factorial-cache-qa!))
            _ (save!)
            malformed-input-qa (versioned-input-qa profile rank)
            resource-qa (resource-refusal-qa profile rank)
            _ (swap! evidence assoc :malformed-input-qa malformed-input-qa
                     :resource-refusal-qa resource-qa)
            _ (save!)
            line (poorten/bouw-poortlijn search-budget)
            expected (normative-fields proof)
            _ (require! (and (= 5 (count expected))
                             (every? integer? expected)
                             (= 5000N (first expected))
                             (= 110N (peek expected)))
                        :normative-fields-drift {:fields expected})
            date-selection-called? (atom false)
            wrong-day
            (with-redefs [lengtes/kies-maandlengtes
                          (fn [& _]
                            (reset! date-selection-called? true)
                            (throw (ex-info "Date selection must not start"
                                            {:code :unexpected-date-selection})))]
              (refusal #(adapter/kies-prefixdatum-p3332-v1-opt-in
                         line day (inc day) search-budget cap)))
            _ (require! (and (= :alternative-p3332-v1-date-mismatch (:code wrong-day))
                             (false? @date-selection-called?))
                        :scope-refusal wrong-day)
            legacy (refusal #(rang/prefix-op-rang-begrensd profile rank position 5000000N))
            _ (require! (= :bounded-prefix-budget-unproven (:code legacy))
                        :legacy-cap-weakened legacy)
            _ (swap! evidence assoc :legacy-refusal-code (:code legacy)
                     :legacy-independent-first-refusal (:legacy-refusal proof))
            _ (save!)
            under (refusal #(adapter/kies-prefixdatum-p3332-v1-opt-in
                             line day day search-budget (dec cap)))
            ref (:minus-one proof)
            ;; Persist the observed refusal BEFORE asserting the gate. A
            ;; watchdog/resource refusal is not the expected budget refusal.
            _ (swap! evidence assoc :minus-one-refusal under
                     :minus-one-expected (select-keys ref [:prefix-length :billed-before
                                                          :next-charge :required-next]))
            _ (save!)
            _ (println "P3332_V1_MINUS_ONE_OBSERVED"
                       (pr-str (select-keys under [:code :prefix-length :billed-before
                                                   :required-next :next-charge
                                                   :elapsed-nanos :heap-delta-bytes
                                                   :dp-cell-writes :alternative-c-telemetry])))
            _ (require! (and (= :bounded-prefix-budget-unproven (:code under))
                             (= cap (:required-next under))
                             (= (:prefix-length ref) (:prefix-length under))
                             (= (:billed-before ref) (:billed-before under))
                             (= (:next-charge ref) (:next-charge under))
                             (within? (:alternative-c-telemetry under)))
                        :minus-one-refusal-drift under)
            actual (adapter/kies-prefixdatum-p3332-v1-opt-in
                    line day day search-budget cap)
            digest (sha (string/join "," (map str (:month-prefix actual))))
            telemetry (:whole-call-telemetry actual)
            transport (:streaming-transport actual)
            alternative (:alternative-c actual)
            success (:success proof)
            month-id (peek (:month-prefix actual))
            day-in-month (count (filter #(= month-id %) (:month-prefix actual)))]
        (swap! evidence assoc :actual-fields (:date-components actual)
               :normative-fields expected :prefix-sha256 digest
               :month-id month-id :day-in-month day-in-month
               :billed (:month-prefix-cell-upper-bound actual)
               :telemetry telemetry :streaming-transport transport
               :alternative-c alternative)
        (save!)
        (require! (and (= expected (:date-components actual))
                       (= position (:prefix-position actual))
                       (= cap (:month-prefix-cell-upper-bound actual))
                       (= expected-prefix-sha digest)
                       (= (:prefix-sha256 success) digest)
                       (= (:month-id success) month-id)
                       (= (:day-in-month success) day-in-month)
                       (= :canonical-p3332-v1 (:budget-contract actual))
                       (= :bounded-prefix-only (:date-proof-scope actual))
                       (false? (:month-weaving-computed? actual))
                       (false? (:full-frame-buffer-allocated? actual))
                       (true? (:production-date-selection-invoked? actual))
                       (= 5879 (:frame-bytes transport))
                       (= 5879 (:streaming-frame-bytes actual))
                       (= 2 (:chunk-count transport))
                       (= 5704 (:rank-digits transport))
                       (= 44432N (:rank-capacity transport))
                       (true? (:rank-decoded-after-admission? transport))
                       (= 44432N (get-in alternative [:certificate :B]))
                       (= 88866N (get-in alternative [:certificate :W]))
                       (= 136572N (get-in alternative [:certificate :Q]))
                       (= 5566966253824N (get-in alternative [:certificate :scalar]))
                       (= 703427984782694736170240N (get-in alternative [:certificate :bit]))
                       (= 1311791198N (get-in alternative [:certificate :payload]))
                       (within? telemetry))
                  :p3332-differential-failed @evidence)
        (swap! evidence assoc :result :PASS_CANONICAL_P3332_V1_ONLY)
        (save!)
        (println "P3332_V1_NATIVE" (:result @evidence)))
      (catch Throwable e
        (swap! evidence assoc :error-code (:code (ex-data e))
               :error-message (.getMessage e)
               :error-data (ex-data e))
        (save!)
        (throw e)))))
