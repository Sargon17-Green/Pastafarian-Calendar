(ns pastafari.alternatieve-datumprojectie-test
  (:require [clojure.edn :as edn]
            [clojure.java.io :as io]
            [clojure.string :as string]
            [clojure.test :as test :refer [deftest is]]
            [pastafari.alternatieve-datumprojectie :as adapter]
            [pastafari.call-watchdog :as watchdog]
            [pastafari.jaargrenzen :as jaren]
            [pastafari.keuzestroom :as keuzes]
            [pastafari.koteletverdeling :as verdelingen]
            [pastafari.maandlengtes :as lengtes]
            [pastafari.maandnamen :as namen]
            [pastafari.maandweving :as weving]
            [pastafari.poortposities :as poorten])
  (:import [java.nio.charset StandardCharsets]
           [java.security MessageDigest]))

(def ^:private project-id "PC-BRANCH-CLOJURE-DUTCH")
(def ^:private calculation-day -15055654N)
(def ^:private oracle-path "qa/clojure-dutch/discovery24_alternative_date_p81_oracle.edn")
(def ^:private native-artifact-path "qa/clojure-dutch/discovery24_alternative_date_p81_native.edn")
(defonce ^:private native-evidence (atom {}))

(defn- read-oracle []
  (edn/read-string (slurp oracle-path)))

(defn- sha256-prefix [prefix]
  (let [text (string/join "," (map str prefix))
        bytes (.getBytes text StandardCharsets/US_ASCII)
        digest (.digest (MessageDigest/getInstance "SHA-256") bytes)]
    (apply str (map #(format "%02x" (bit-and 255 (int %))) digest))))

(defn- selected-date-context [position]
  (let [line (poorten/bouw-poortlijn 128N)
        year5000 (jaren/jaar5000 line calculation-day)
        target-day (+' (:open-gate-day year5000) position)
        basis (lengtes/kies-maandlengtes line calculation-day target-day 128N)
        year (:year basis)
        profile (:month-lengths basis)
        total (weving/aantal-wevingen-groot profile)
        sauce (verdelingen/structuur-saus calculation-day year)
        weaving-rank (keuzes/kies-rang (keuzes/vraag-kom sauce 4N 32N) total)
        name-total (namen/aantal-maandnaamreeksen 47N (:month-count basis))
        name-rank (keuzes/kies-rang (keuzes/vraag-kom sauce 5N 33N) name-total)
        month-name-indices (namen/maandnamen-op-rang 47N (:month-count basis) name-rank)
        cutlet (some #(when (<= (:first-day %) target-day (:last-day %)) %)
                     (:cutlets basis))]
    {:line line :target-day target-day :basis basis :profile profile :total total
     :weaving-rank weaving-rank :month-name-indices month-name-indices :cutlet cutlet}))

(defn- independent-five-fields [selected oracle-prefix]
  (let [basis (:basis selected)
        month-id (:month-id oracle-prefix)
        day-in-month (:day-in-month oracle-prefix)]
    [(:number (:year basis))
     (:name-index (:cutlet selected))
     (inc (-' (:target-day selected) (:first-day (:cutlet selected))))
     (nth (:month-name-indices selected) (dec (int month-id)))
     day-in-month]))

(defn- telemetry-within-limits? [telemetry]
  (and (map? telemetry)
       (integer? (:elapsed-nanos telemetry))
       (<= (:elapsed-nanos telemetry) 90000000000N)
       (<= (:heap-delta-bytes telemetry) 268435456)
       (<= (:dp-cell-writes telemetry) 5000000N)
       (<= (:scalar-primitives telemetry) 550000000000N)
       (<= (:bit-work telemetry) 65000000000000000000000N)
       (some? (:live-payload-upper-bound-bits telemetry))
       (<= (:live-payload-upper-bound-bits telemetry) 1000000000N)
       (<= (:max-word-bits telemetry) (:word-bits telemetry))
       (= 90000000000 (:wall-limit-nanos telemetry))
       (= 268435456 (:heap-delta-limit-bytes telemetry))
       (= 5000000N (:dp-cell-write-limit telemetry))
       (= 550000000000N (:scalar-limit telemetry))
       (= 65000000000000000000000N (:bit-limit telemetry))
       (= 1000000000N (:payload-limit telemetry))))

(defn- capture-refusal [line target budget]
  (try
    (adapter/kies-prefixdatum-opt-in line calculation-day target 128N budget)
    nil
    (catch clojure.lang.ExceptionInfo error
      (ex-data error))))

(defn- check-refusal-case! [line target budget expected]
  (let [name-selection-called (atom false)
        failure
        (with-redefs [namen/maandnamen-op-rang
                      (fn [& _]
                        (reset! name-selection-called true)
                        (throw (ex-info "Month names must not be selected after refusal."
                                        {:code :unexpected-name-selection})))]
          (capture-refusal line target budget))
        telemetry (:alternative-c-telemetry failure)]
    (is (= :bounded-prefix-budget-unproven (:code failure)))
    (is (false? @name-selection-called))
    (is (= (:group expected) (some-> (:group failure) name)))
    (is (= (:prefix-length expected) (:prefix-length failure)))
    (is (= (:billed-before expected) (:billed-before failure)))
    (is (= (:required-next expected) (:required-next failure)))
    (is (= (:next-charge expected) (:next-charge failure)))
    (is (= (:refusal-position expected) (inc (:prefix-length failure))))
    (is (= budget (:budget failure)))
    (is (not (contains? failure :date-components)))
    (is (false? (:full-frame-buffer-allocated? failure)))
    (is (telemetry-within-limits? telemetry))
    {:code (:code failure) :group (:group failure)
     :prefix-length (:prefix-length failure) :billed-before (:billed-before failure)
     :required-next (:required-next failure) :next-charge (:next-charge failure)
     :budget (:budget failure) :alternative-c-telemetry telemetry
     :month-name-selection-called? @name-selection-called
     :date-components-produced? (contains? failure :date-components)}))

(deftest call-watchdog-check-hook-cadence
  (let [checks (atom 0)]
    (binding [watchdog/*check!* #(swap! checks inc)
              watchdog/*ticks!* (atom 0)]
      (dotimes [_ 63] (watchdog/tick!))
      (is (zero? @checks))
      (watchdog/tick!)
      (is (= 1 @checks))
      (watchdog/check!)
      (is (= 2 @checks)))))

(deftest real-production-date-p81-exact-budget
  (let [oracle (read-oracle)
        p81 (:p81 oracle)
        selected (selected-date-context 81N)
        source-sha (System/getenv "GITHUB_SHA")
        result (adapter/kies-prefixdatum-opt-in
                (:line selected) calculation-day (:target-day selected) 128N 4995675N)
        expected (independent-five-fields selected p81)
        telemetry (:whole-call-telemetry result)
        alternative (:alternative-c result)
        certificate (:certificate alternative)
        transport (:streaming-transport result)
        prefix-digest (sha256-prefix (:month-prefix result))]
    (is (= project-id (:project-id oracle)))
    (is (= source-sha (:source-sha oracle)))
    (is (string? source-sha))
    (is (= (:profile oracle) (:profile selected)))
    (is (= (:weaving-rank oracle) (str (:weaving-rank selected))))
    (is (= (:weaving-total-digits oracle) (count (str (:total selected)))))
    (is (= "independent-gap-convolution" (:oracle-method oracle)))
    (is (= 5000N (:number (:year (:basis selected)))))
    (is (= expected (:date-components result)))
    (is (= 5 (count (:date-components result))))
    (is (every? integer? (:date-components result)))
    (is (= (:prefix-sha256 p81) prefix-digest))
    (is (= (:month-id p81) (peek (:month-prefix result))))
    (is (= (:day-in-month p81)
           (count (filter #(= (:month-id p81) %) (:month-prefix result)))))
    (is (= 4995675N (:production-shared-cost p81)))
    (is (= 4995675N (:month-prefix-cell-upper-bound result)))
    (is (= 81N (:prefix-position result)))
    (is (= :bounded-prefix-only (:date-proof-scope result)))
    (is (false? (:month-weaving-computed? result)))
    (is (true? (:production-date-selection-invoked? result)))
    (is (false? (:full-frame-buffer-allocated? result)))
    (is (<= (:frame-bytes transport) 176120))
    (is (<= (:chunk-count transport) 44))
    (is (<= (:rank-digits transport) (:rank-capacity transport)))
    (is (true? (:rank-decoded-after-admission? transport)))
    (is (<= (:dp-cell-writes alternative) 5000000N))
    (is (<= (:scalar-primitives alternative) 550000000000N))
    (is (<= (:bit-work alternative) 65000000000000000000000N))
    (is (<= (:payload certificate) 1000000000N))
    (is (<= (:max-word-bits alternative) (:W certificate)))
    (is (telemetry-within-limits? telemetry))
    (swap! native-evidence assoc
           :p81-success
           {:target-day (:target-day selected) :position 81N
            :profile (:profile selected)
            :weaving-rank-digits (count (str (:weaving-rank selected)))
            :date-components (:date-components result)
            :independent-date-components expected
            :prefix-sha256 prefix-digest
            :month-id (:month-id p81) :day-in-month (:day-in-month p81)
            :production-shared-cost (:month-prefix-cell-upper-bound result)
            :streaming-transport transport
            :alternative-c alternative
            :whole-call-telemetry telemetry})))

(deftest p81-one-under-and-p82-p520-budget-refusals
  (let [oracle (read-oracle)
        selected (selected-date-context 81N)
        line (:line selected)
        open (:open-gate-day (:year (:basis selected)))
        p81-target (+ open 81N)
        p82-target (+ open 82N)
        p520-target (+ open 520N)
        p81-minus-one (check-refusal-case! line p81-target 4995674N (:p81-minus-one oracle))
        p82-cap (check-refusal-case! line p82-target 5000000N (:p82-cap oracle))
        p520-cap (check-refusal-case! line p520-target 5000000N (:p520-cap oracle))]
    (is (= (:source-sha oracle) (System/getenv "GITHUB_SHA")))
    (is (= 4995675N (:required-next p81-minus-one)))
    (is (= 5002652N (:required-next p82-cap)))
    (is (= (:required-next p82-cap) (:required-next p520-cap)))
    (is (= (:group p82-cap) (:group p520-cap)))
    (swap! native-evidence assoc
           :p81-minus-one-refusal p81-minus-one
           :p82-cap-refusal p82-cap
           :p520-cap-refusal p520-cap)))

(defn run-native! []
  (let [summary (test/run-tests 'pastafari.alternatieve-datumprojectie-test)
        failures (+ (:fail summary) (:error summary))
        artifact {:project-id project-id
                  :source-sha (System/getenv "GITHUB_SHA")
                  :github-run-id (System/getenv "GITHUB_RUN_ID")
                  :github-run-attempt (System/getenv "GITHUB_RUN_ATTEMPT")
                  :result (if (zero? failures)
                            :PASS_REAL_DATE_P81_AND_BUDGET_REFUSALS
                            :FAIL_REAL_DATE_P81_AND_BUDGET_REFUSALS)
                  :test-summary (select-keys summary [:test :pass :fail :error])
                  :independent-oracle-method :gap-convolution
                  :stage2 :OPEN :stage2-accepted? false
                  :evidence @native-evidence}
        output (io/file native-artifact-path)]
    (io/make-parents output)
    (spit output (str (pr-str artifact) "\n"))
    (println (str "ALTERNATIVE_DATE_NATIVE_ARTIFACT=" native-artifact-path))
    (println (str "ALTERNATIVE_DATE_NATIVE_RESULT=" (:result artifact)))
    (when (pos? failures)
      (System/exit 1))
    artifact))
