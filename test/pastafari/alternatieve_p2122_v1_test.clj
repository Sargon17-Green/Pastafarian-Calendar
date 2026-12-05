(ns pastafari.alternatieve-p2122-v1-test
  (:require [clojure.edn :as edn]
            [clojure.string :as string]
            [clojure.test :refer [deftest is]]
            [pastafari.alternatieve-datumprojectie :as adapter]
            [pastafari.alternatieve-prefix :as prefix]
            [pastafari.maandnamen :as namen]
            [pastafari.normative-oracle :as oracle]
            [pastafari.p2122-admission :as admission]
            [pastafari.poortposities :as poorten])
  (:import [java.nio.charset StandardCharsets]
           [java.security MessageDigest]
           [java.util Arrays]))

(def ^:private calculation-day -15055671N)
(def ^:private target-day -15055581N)
(def ^:private search-budget 128N)
(def ^:private prefix-cap 13056276N)
(def ^:private root-total-path "qa/clojure-dutch/p2122_v1_root_total.txt")
(def ^:private input-edn-path "qa/clojure-dutch/p2122_v1_normative_input.edn")
(def ^:private input-json-path "qa/clojure-dutch/p2122_v1_normative_input.json")
(def ^:private oracle-path "qa/clojure-dutch/p2122_v1_five_field_oracle.edn")
(def ^:private output-path "qa/clojure-dutch/discovery24_p2122_v1_native.edn")
(def ^:private expected-root-sha
  "c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8")
(def ^:private expected-profile-sha
  "6d64022344c04935e6423aa6f96b285098d35b9b5ecb4b8c57a4c7149773a134")

(defn- require! [ok code details]
  (when-not ok
    (let [details (if (map? details) details {})]
      (throw (ex-info "p2122 v1 gate"
                      (cond-> (assoc details :code code)
                        (:code details) (assoc :observed-code (:code details))))))))

(defn- sha [s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes s StandardCharsets/US_ASCII)))))

(defn- profile-sha [profile]
  (sha (string/join "," (map str profile))))

(defn- private-var [symbol]
  (or (ns-resolve 'pastafari.alternatieve-prefix symbol)
      (throw (ex-info "Private test target missing" {:symbol symbol}))))

(defn- contract-limits []
  ((deref (private-var 'limits-for-contract)) :canonical-p2122-v1))

(defn- exception-data [f]
  (try (f) nil
       (catch clojure.lang.ExceptionInfo e (ex-data e))))

(defn- frame-chunks [profile rank]
  (let [frame (str "{\"profile\":[" (string/join "," (map str profile))
                   "],\"p\":2122,\"rank\":\"" rank "\"}")
        ^bytes bytes (.getBytes frame StandardCharsets/US_ASCII)]
    (require! (= 6955 (alength bytes)) :canonical-frame-length
              {:frame-bytes (alength bytes)})
    [(Arrays/copyOfRange bytes 0 4096)
     (Arrays/copyOfRange bytes 4096 6955)]))

(defn write-normative-input! []
  (let [source (System/getenv "GITHUB_SHA")
        root-total (bigint (java.math.BigInteger. (string/trim (slurp root-total-path))))
        state (oracle/new-gate-state)
        year (oracle/find-target-year state calculation-day target-day)
        sauce (oracle/sauce calculation-day (inc (:open-gate-day year)))
        cutlet-count (oracle/choose-cutlet-count sauce year)
        partition (oracle/choose-cutlet-partition state calculation-day sauce year cutlet-count)
        cutlet-names (oracle/choose-cutlet-names sauce cutlet-count)
        cutlets (oracle/materialize-cutlets state year partition cutlet-names)
        cutlet (some #(when (<= (:first-day %) target-day (:last-day %)) %) cutlets)
        month-count (oracle/choose-month-count sauce year)
        profile (oracle/choose-month-lengths sauce year month-count)
        month-name-indices (oracle/choose-month-names sauce month-count)
        rank (oracle/choose-rank
              (oracle/ask-bowl sauce 4N oracle/seal-month-weaving)
              root-total)
        open (:open-gate-day year)
        close (:close-gate-day year)
        position (-' target-day open)
        days (reduce +' 0N profile)
        day-in-cutlet (when cutlet (inc (-' target-day (:first-day cutlet))))
        profile-digest (profile-sha profile)
        rank-digest (sha (str rank))
        root-digest (sha (str root-total))
        input {:project-id "PC-BRANCH-CLOJURE-DUTCH"
               :source-sha source
               :calculation-day calculation-day
               :target-day target-day
               :year (:number year)
               :open-gate-day open
               :close-gate-day close
               :search-budget search-budget
               :month-count month-count
               :year-days days
               :position position
               :profile profile
               :weaving-total root-total
               :weaving-rank rank
               :profile-sha256 profile-digest
               :rank-sha256 rank-digest
               :root-sha256 root-digest
               :cutlet-name-index (:name-index cutlet)
               :day-in-cutlet day-in-cutlet
               :month-name-indices month-name-indices}]
    (require! (re-matches #"[0-9a-f]{40}" (or source "")) :source-sha-missing {})
    (require! (and cutlet
                   (= root-digest expected-root-sha)
                   (= 6765 (count (str root-total)))
                   (= 22470 (.bitLength (biginteger root-total)))
                   (= 5000N (:number year))
                   (= -15057703N open) (= -15053459N close)
                   (= 45 month-count) (= 45 (count profile))
                   (= 4244N days) (= 2122N position)
                   (= admission/canonical-profile profile)
                   (= expected-profile-sha profile-digest)
                   (= admission/canonical-rank-sha rank-digest)
                   (= 45 (count month-name-indices)))
              :normative-canonical-identity
              {:year (:number year) :open open :close close :months month-count
               :days days :position position :profile-sha256 profile-digest
               :rank-sha256 rank-digest :root-sha256 root-digest})
    (spit input-edn-path (str (pr-str input) "\n"))
    (spit input-json-path
          (str "{\"project_id\":\"PC-BRANCH-CLOJURE-DUTCH\""
               ",\"source_sha\":\"" source "\""
               ",\"calculation_day\":" calculation-day
               ",\"target_day\":" target-day
               ",\"year\":" (:number year)
               ",\"open_gate_day\":" open
               ",\"close_gate_day\":" close
               ",\"search_budget\":" search-budget
               ",\"month_count\":" month-count
               ",\"year_days\":" days
               ",\"position\":" position
               ",\"profile\":[" (string/join "," (map str profile)) "]"
               ",\"weaving_total\":\"" root-total "\""
               ",\"weaving_rank\":\"" rank "\""
               ",\"profile_sha256\":\"" profile-digest "\""
               ",\"rank_sha256\":\"" rank-digest "\""
               ",\"root_sha256\":\"" root-digest "\""
               ",\"cutlet_name_index\":" (:name-index cutlet)
               ",\"day_in_cutlet\":" day-in-cutlet
               ",\"month_name_indices\":[" (string/join "," (map str month-name-indices)) "]"
               "}\n"))
    (println "P2122_V1_NORMATIVE_INPUT_READY" source profile-digest rank-digest)
    input))

(deftest p2122-canonical-pre-admission-and-explicit-limits
  (let [input (edn/read-string (slurp input-edn-path))
        profile (:profile input)
        rank (:weaving-rank input)
        chunks (frame-chunks profile rank)
        limits (contract-limits)
        admitted (admission/pre-admit chunks profile admission/canonical-position
                                      prefix-cap limits)
        admitted-minus-one (admission/pre-admit chunks profile admission/canonical-position
                                                (dec prefix-cap) limits)
        context (prefix/begin-call-context :canonical-p2122-v1)
        telemetry (prefix/call-telemetry context)
        legacy-context (prefix/begin-call-context :legacy)]
    (is (= :canonical-p2122-v1 (:contract admitted)))
    (is (= admission/canonical-rank-sha (:rank-sha256 admitted)))
    (is (= (str rank) (:rank-text admitted)))
    (is (false? (:rank-decoded? admitted)))
    (is (= 6955 (:frame-bytes admitted)))
    (is (= [4096 2859] (:chunk-sizes admitted)))
    (is (= 6764 (:rank-digits admitted)))
    (is (= 6765 (get-in admitted [:certificate :B])))
    (is (= :canonical-p2122-v1 (:contract admitted-minus-one)))
    (is (= prefix-cap (prefix/group-budget-limit context)))
    (is (= 5000000N (prefix/group-budget-limit legacy-context)))
    (is (= 300000000000 (:wall-limit-nanos telemetry)))
    (is (= 268435456 (:heap-delta-limit-bytes telemetry)))
    (is (= 11000000N (:dp-cell-write-limit telemetry)))
    (is (= 4877235271424N (:scalar-limit telemetry)))
    (is (= 39403835375643813315968N (:bit-limit telemetry)))
    (is (= 344031454N (:payload-limit telemetry)))
    (is (= :p2122-budget
           (:code (exception-data
                   #(admission/pre-admit chunks profile admission/canonical-position
                                         (inc prefix-cap) limits))))
    (is (= :p2122-resource-bound
           (:code (exception-data
                   #(admission/pre-admit chunks profile admission/canonical-position
                                         prefix-cap (assoc limits :scalar (dec (:scalar limits)))))))))))

(deftest p2122-raw-admission-precedes-parser-rank-decoder-and-dp
  (let [input (edn/read-string (slurp input-edn-path))
        profile (:profile input)
        rank (:weaving-rank input)
        chunks (frame-chunks profile rank)
        limits (contract-limits)
        context (assoc (prefix/begin-call-context :canonical-p2122-v1)
                       :resource-limits (assoc limits :scalar (dec (:scalar limits))))
        calls (atom [])
        parser (private-var 'parse-streamed-frame)
        decoder (private-var 'parse-rank-after-admission)
        core (private-var 'prefix-kern-in-context)
        result (with-redefs-fn
                 {parser (fn [& _] (swap! calls conj :parser) (throw (ex-info "parser called" {})))
                  decoder (fn [& _] (swap! calls conj :decoder) (throw (ex-info "decoder called" {})))
                  core (fn [& _] (swap! calls conj :dp) (throw (ex-info "DP called" {})))}
                 #(exception-data
                   (fn []
                     (prefix/prefix-kern-stream-in-context
                      context chunks profile rank admission/canonical-position prefix-cap))))]
    (is (= :p2122-resource-bound (:code result)))
    (is (= :scalar (:dimension result)))
    (is (empty? @calls))))

(defn- within-p2122? [telemetry]
  (and telemetry
       (<= 0 (:elapsed-nanos telemetry) 300000000000)
       (<= 0 (:heap-delta-bytes telemetry) 268435456)
       (<= (:dp-cell-writes telemetry) 11000000N)
       (<= (:scalar-primitives telemetry) 4877235271424N)
       (<= (:bit-work telemetry) 39403835375643813315968N)
       (<= (:live-payload-upper-bound-bits telemetry) 344031454N)
       (<= (:max-word-bits telemetry) 22470N)
       (= 300000000000 (:wall-limit-nanos telemetry))
       (= 268435456 (:heap-delta-limit-bytes telemetry))
       (= 11000000N (:dp-cell-write-limit telemetry))
       (= 4877235271424N (:scalar-limit telemetry))
       (= 39403835375643813315968N (:bit-limit telemetry))
       (= 344031454N (:payload-limit telemetry))
       (= 22470N (:word-bits telemetry))))

(defn- refusal [f]
  (let [name-selection (atom false)
        data (with-redefs [namen/maandnamen-op-rang
                           (fn [& _]
                             (reset! name-selection true)
                             (throw (ex-info "Unexpected month-name selection"
                                             {:code :unexpected-month-name-selection})))]
               (try (f) nil
                    (catch clojure.lang.ExceptionInfo e (ex-data e))))]
    (require! (and data (not @name-selection) (not (contains? data :date-components)))
              :refusal-not-closed {:data data :month-name-selection @name-selection})
    data))

(defn run-native! []
  (let [source (System/getenv "GITHUB_SHA")
        input (edn/read-string (slurp input-edn-path))
        proof (edn/read-string (slurp oracle-path))
        evidence (atom {:project-id "PC-BRANCH-CLOJURE-DUTCH"
                        :source-sha source
                        :github-run-id (System/getenv "GITHUB_RUN_ID")
                        :stage2 :OPEN :stage2-accepted? false
                        :result :NOT_ACCEPTED})
        evidence-path (System/getenv "P2122_NATIVE_EVIDENCE_PATH")
        save! (fn []
                (let [content (str (pr-str @evidence) "\n")]
                  (spit output-path content)
                  (when (and evidence-path (not= evidence-path output-path))
                    (spit evidence-path content))))]
    (save!)
    (try
      (require! (and (re-matches #"[0-9a-f]{40}" (or source ""))
                     (= source (:source-sha input))
                     (= source (:source-sha proof))
                     (= "PC-BRANCH-CLOJURE-DUTCH" (:project-id input))
                     (= "PC-BRANCH-CLOJURE-DUTCH" (:project-id proof))
                     (true? (:five-field-oracle? proof))
                     (= 45 (count (:profile input)))
                     (= admission/canonical-profile (:profile input))
                     (= admission/canonical-rank-sha (:rank-sha256 input))
                     (= admission/canonical-rank-sha (:rank-sha256 proof))
                     (= expected-root-sha (:root-sha256 input))
                     (= expected-root-sha (:root-sha256 proof))
                     (= expected-profile-sha (:profile-sha256 input))
                     (= expected-profile-sha (:profile-sha256 proof)))
                :source-oracle-mismatch {})
      (let [month-id (:month-id proof)
            expected-fields [(:year input)
                             (:cutlet-name-index input)
                             (:day-in-cutlet input)
                             (nth (:month-name-indices input) (dec (int month-id)))
                             (:day-in-month proof)]
            _ (require! (= expected-fields (:normative-fields proof))
                        :five-field-oracle-composition
                        {:expected expected-fields :oracle (:normative-fields proof)})
            line (poorten/bouw-poortlijn search-budget)
            wrong-date (refusal
                        #(adapter/kies-prefixdatum-p2122-v1-opt-in
                          line calculation-day (inc target-day) search-budget prefix-cap))
            _ (require! (= :alternative-p2122-v1-date-mismatch (:code wrong-date))
                        :wrong-date-not-refused wrong-date)
            over-cap (refusal
                      #(adapter/kies-prefixdatum-p2122-v1-opt-in
                        line calculation-day target-day search-budget (inc prefix-cap)))
            _ (require! (= :invalid-weaving-budget (:code over-cap))
                        :p2122-cap-plus-one-not-refused over-cap)
            five-million (refusal
                          #(adapter/kies-prefixdatum-p2122-v1-opt-in
                            line calculation-day target-day search-budget 5000000N))
            five-million-telemetry (:alternative-c-telemetry five-million)
            expected-legacy (:legacy-refusal proof)
            _ (require! (and (= :bounded-prefix-budget-unproven (:code five-million))
                             (= (:required-next expected-legacy) (:required-next five-million))
                             (= (:prefix-length expected-legacy) (:prefix-length five-million))
                             (= (:refusal-position expected-legacy)
                                (inc (:prefix-length five-million)))
                             (= (name (:group expected-legacy)) (name (:group five-million)))
                             (within-p2122? five-million-telemetry))
                        :legacy-five-million-refusal-drift five-million)
            _ (swap! evidence assoc :wrong-date-refusal wrong-date
                     :p2122-cap-plus-one-refusal over-cap
                     :legacy-five-million-refusal five-million)
            _ (save!)
            _ (System/gc)
            under (refusal
                   #(adapter/kies-prefixdatum-p2122-v1-opt-in
                     line calculation-day target-day search-budget (dec prefix-cap)))
            under-telemetry (:alternative-c-telemetry under)
            expected-under (:minus-one-refusal proof)
            _ (require! (and (= :bounded-prefix-budget-unproven (:code under))
                             (= (:required-next expected-under) (:required-next under))
                             (= (:prefix-length expected-under) (:prefix-length under))
                             (= (:refusal-position expected-under)
                                (inc (:prefix-length under)))
                             (= (name (:group expected-under)) (name (:group under)))
                             (within-p2122? under-telemetry))
                        :p2122-minus-one-refusal-drift under)
            _ (swap! evidence assoc :minus-one-refusal under)
            _ (save!)
            _ (System/gc)
            actual (adapter/kies-prefixdatum-p2122-v1-opt-in
                    line calculation-day target-day search-budget prefix-cap)
            telemetry (:whole-call-telemetry actual)
            transport (:streaming-transport actual)
            digest (sha (string/join "," (map str (:month-prefix actual))))]
        (swap! evidence assoc
               :actual-fields (:date-components actual)
               :normative-fields expected-fields
               :prefix-sha256 digest
               :month-id (peek (:month-prefix actual))
               :day-in-month (last (:date-components actual))
               :billed (:month-prefix-cell-upper-bound actual)
               :telemetry telemetry
               :streaming-transport transport
               :independent-prefix-proof
               (select-keys proof [:prefix-sha256 :month-id :day-in-month :billed
                                   :dp-cell-writes :inplace :convolution]))
        (save!)
        (require! (and (= expected-fields (:date-components actual))
                       (= 2122N (:prefix-position actual))
                       (= prefix-cap (:month-prefix-cell-upper-bound actual))
                       (= (:prefix-sha256 proof) digest)
                       (= (:month-id proof) (peek (:month-prefix actual)))
                       (= (:day-in-month proof) (last (:date-components actual)))
                       (= :canonical-p2122-v1 (:budget-contract actual))
                       (= :bounded-prefix-only (:date-proof-scope actual))
                       (false? (:month-weaving-computed? actual))
                       (false? (:full-frame-buffer-allocated? actual))
                       (true? (:production-date-selection-invoked? actual))
                       (= 6955 (:streaming-frame-bytes actual))
                       (= 6955 (:frame-bytes transport))
                       (= 2 (:chunk-count transport))
                       (= [4096 2859] (:chunk-sizes transport))
                       (= 6764 (:rank-digits transport))
                       (= 6765 (:rank-capacity transport))
                       (false? (:rank-decoded-after-admission? transport))
                       (true? (:rank-matched-production? transport))
                       (= 2122 (count (:month-prefix actual)))
                       (within-p2122? telemetry))
                  :p2122-native-differential-failed @evidence)
        (swap! evidence assoc :result :PASS_CANONICAL_P2122_V1_ONLY
               :stage2 :OPEN :stage2-accepted? false)
        (save!)
        (println "P2122_V1_NATIVE PASS_CANONICAL_P2122_V1_ONLY")
        @evidence)
      (catch Throwable e
        (let [data (ex-data e)]
          (swap! evidence assoc :error-code (:code data)
                 :error-message (.getMessage e)
                 :error-data data)
          (save!)
          (println "P2122_V1_NATIVE_FAILURE"
                   (pr-str (select-keys @evidence
                                        [:error-code :error-message :error-data])))
          (throw e))))))
