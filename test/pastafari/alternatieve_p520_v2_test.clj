(ns pastafari.alternatieve-p520-v2-test
  (:require [clojure.edn :as edn]
            [clojure.string :as string]
            [pastafari.alternatieve-datumprojectie :as adapter]
            [pastafari.alternatieve-prefix :as prefix]
            [pastafari.normative-oracle :as oracle]
            [pastafari.poortposities :as poorten]
            [pastafari.maandnamen :as namen])
  (:import [java.security MessageDigest]
           [java.nio.charset StandardCharsets]
           [java.util Arrays]))

(def ^:private day -15055654N)
(def ^:private cap 5218257N)
(def ^:private output "qa/clojure-dutch/discovery24_p520_v2_native.edn")
(defn- require! [ok code details]
  (when-not ok (throw (ex-info "p520 v2 gate" (assoc details :code code)))))
(defn- sha [s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes s StandardCharsets/US_ASCII)))))
(defn- within? [t]
  (and (<= (:elapsed-nanos t) 90000000000N)
       (<= (:heap-delta-bytes t) 268435456)
       (<= (:dp-cell-writes t) 5000000N)
       (<= (:scalar-primitives t) 550000000000N)
       (<= (:bit-work t) 65000000000000000000000N)
       (<= (:live-payload-upper-bound-bits t) 1000000000N)
       (<= (:max-word-bits t) (:word-bits t))
       (= 90000000000 (:wall-limit-nanos t))
       (= 268435456 (:heap-delta-limit-bytes t))
       (= 5000000N (:dp-cell-write-limit t))))
(defn- refusal [f]
  (let [called (atom false)
        data (with-redefs [namen/maandnamen-op-rang
                           (fn [& _] (reset! called true)
                             (throw (ex-info "Unexpected name selection" {:code :unexpected-name-selection})))]
               (try (f) nil (catch clojure.lang.ExceptionInfo e (ex-data e))))]
    (require! (and data (not @called) (not (contains? data :date-components)))
              :refusal-not-closed {:data data :name-selection @called})
    data))
(defn- private-var [symbol]
  (or (ns-resolve 'pastafari.alternatieve-prefix symbol)
      (throw (ex-info "Private test target missing" {:symbol symbol}))))
(defn- canonical-rank []
  (let [json (slurp "qa/clojure-dutch/discovery24_canonical_dp_input.json")
        match (re-find #"\"weaving_rank\"\s*:\s*\"([0-9]+)\"" json)]
    (require! match :canonical-rank-missing {})
    (bigint (second match))))
(defn- frame-chunks [profile rank]
  (let [frame (str "{\"profile\":[" (string/join "," (map str profile))
                   "],\"p\":520,\"rank\":\"" rank "\"}")
        ^bytes bytes (.getBytes frame StandardCharsets/US_ASCII)
        length (alength bytes)]
    (loop [offset 0 chunks []]
      (if (= offset length)
        chunks
        (let [end (min length (+ offset 4096))]
          (recur end (conj chunks (Arrays/copyOfRange bytes offset end))))))))
(defn- versioned-context []
  (assoc (prefix/begin-call-context) :budget-contract :canonical-p520-v2))
(defn- versioned-input-qa [profile rank]
  (let [bad-profile (-> profile (update 0 inc) (update 1 dec))
        rank-text (str rank)
        bad-rank-text (str (subs rank-text 0 (dec (count rank-text)))
                           (if (= \0 (last rank-text)) "1" "0"))
        bad-rank (bigint bad-rank-text)
        profile-failure
        (refusal #(prefix/prefix-kern-stream-in-context
                   (versioned-context) (frame-chunks bad-profile rank)
                   bad-profile rank 520 cap))
        rank-failure
        (refusal #(prefix/prefix-kern-stream-in-context
                   (versioned-context) (frame-chunks profile bad-rank)
                   profile bad-rank 520 cap))]
    (require! (= :alternative-p520-v2-input-mismatch (:code profile-failure))
              :malformed-profile-not-refused profile-failure)
    (require! (= :alternative-p520-v2-input-mismatch (:code rank-failure))
              :malformed-rank-not-refused rank-failure)
    {:malformed-profile-code (:code profile-failure)
     :malformed-profile-sum-preserved? (= (reduce +' 0N profile)
                                          (reduce +' 0N bad-profile))
     :malformed-rank-code (:code rank-failure)
     :malformed-rank-digit-count-preserved? (= (count rank-text) (count bad-rank-text))}))
(defn- resource-refusal-qa [profile rank]
  (let [limits-var (private-var 'alternative-admission-limits)
        rank-parser-var (private-var 'parse-rank-after-admission)
        original-limits @limits-var
        certificate-fn (private-var 'alternative-admission-certificate)
        admission-failure-fn (private-var 'admission-failure)
        certificate (certificate-fn profile 520)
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
               context (frame-chunks profile rank) profile rank 520 cap))))
        telemetry (prefix/call-telemetry context)]
    (require! (= :alternative-c-resource-bound (:code failure))
              :resource-bound-not-refused failure)
    (require! (= :scalar (:dimension failure))
              :resource-refusal-wrong-dimension failure)
    (require! (nil? (admission-failure-fn certificate original-limits))
              :canonical-p520-outside-configured-limits certificate)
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
        m (oracle/choose-month-count sauce year)
        profile (oracle/choose-month-lengths sauce year m)
        names (oracle/choose-month-names sauce m)]
    (require! (and (= 520N (-' day (:open-gate-day year)))
                   (= profile (:profile proof)) cutlet)
              :normative-identity {})
    [(:number year) (:name-index cutlet) (inc (-' day (:first-day cutlet)))
     (nth names (dec (int (:month-id (:success proof)))))
     (:day-in-month (:success proof))]))
(defn run-native! []
  (let [source (System/getenv "GITHUB_SHA")
        evidence (atom {:project-id "PC-BRANCH-CLOJURE-DUTCH" :source-sha source
                        :github-run-id (System/getenv "GITHUB_RUN_ID")
                        :stage2 :OPEN :stage2-accepted? false :result :NOT_ACCEPTED})
        save! #(spit output (str (pr-str @evidence) "\n"))]
    (save!)
    (try
      (let [proof (edn/read-string (slurp "qa/clojure-dutch/discovery24_p520_v2_oracle.edn"))
            _ (require! (and (re-matches #"[0-9a-f]{40}" (or source ""))
                             (= source (:source-sha proof))
                             (= "PC-BRANCH-CLOJURE-DUTCH" (:project-id proof)))
                        :source-mismatch {})
            profile (:profile proof)
            rank (canonical-rank)
            _ (require! (= (:rank-sha256 proof) (sha (str rank)))
                        :canonical-rank-mismatch {})
            malformed-input-qa (versioned-input-qa profile rank)
            resource-qa (resource-refusal-qa profile rank)
            _ (swap! evidence assoc :malformed-input-qa malformed-input-qa
                     :resource-refusal-qa resource-qa)
            _ (save!)
            line (poorten/bouw-poortlijn 128N)
            expected (normative-fields proof)
            _ (require! (= [5000 7 17 27 18] expected) :normative-fields-drift {:fields expected})
            wrong-day (refusal #(adapter/kies-prefixdatum-p520-v2-opt-in line day (inc day) 128N cap))
            _ (require! (= :alternative-p520-v2-date-mismatch (:code wrong-day)) :scope-refusal wrong-day)
            _ (require! (= :invalid-weaving-budget
                           (:code (refusal #(adapter/kies-prefixdatum-opt-in line day day 128N cap))))
                        :legacy-cap-weakened {})
            legacy (refusal #(adapter/kies-prefixdatum-opt-in line day day 128N 5000000N))
            _ (require! (and (= :bounded-prefix-budget-unproven (:code legacy))
                             (= 5002652N (:required-next legacy))
                             (= 81 (:prefix-length legacy))
                             (within? (:alternative-c-telemetry legacy)))
                        :legacy-refusal-drift legacy)
            _ (swap! evidence assoc :legacy-refusal legacy)
            _ (save!)
            under (refusal #(adapter/kies-prefixdatum-p520-v2-opt-in line day day 128N (dec cap)))
            ref (:minus-one proof)
            _ (require! (and (= :bounded-prefix-budget-unproven (:code under))
                             (= cap (:required-next under))
                             (= (:prefix-length ref) (:prefix-length under))
                             (= (:billed-before ref) (:billed-before under))
                             (= (:next-charge ref) (:next-charge under))
                             (= (:group ref) (name (:group under)))
                             (within? (:alternative-c-telemetry under)))
                        :minus-one-refusal-drift under)
            _ (swap! evidence assoc :minus-one-refusal under)
            _ (save!)
            actual (adapter/kies-prefixdatum-p520-v2-opt-in line day day 128N cap)
            digest (sha (string/join "," (map str (:month-prefix actual))))
            t (:whole-call-telemetry actual)]
        (swap! evidence assoc :actual-fields (:date-components actual) :normative-fields expected
               :prefix-sha256 digest :billed (:month-prefix-cell-upper-bound actual)
               :telemetry t :streaming-transport (:streaming-transport actual))
        (save!)
        (require! (and (= expected (:date-components actual))
                       (= 520N (:prefix-position actual))
                       (= cap (:month-prefix-cell-upper-bound actual))
                       (= (:prefix-sha256 (:success proof)) digest)
                       (= :canonical-p520-v2 (:budget-contract actual))
                       (= :bounded-prefix-only (:date-proof-scope actual))
                       (false? (:month-weaving-computed? actual))
                       (false? (:full-frame-buffer-allocated? actual))
                       (true? (:production-date-selection-invoked? actual))
                       (within? t))
                  :p520-differential-failed @evidence)
        (swap! evidence assoc :result :PASS_CANONICAL_P520_V2_ONLY)
        (save!) (println "P520_V2_NATIVE" (:result @evidence)))
      (catch Throwable e
        (swap! evidence assoc :error-code (:code (ex-data e)) :error-message (.getMessage e))
        (save!) (throw e)))))
