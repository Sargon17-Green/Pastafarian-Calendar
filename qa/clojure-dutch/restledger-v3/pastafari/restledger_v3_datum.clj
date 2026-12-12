(ns pastafari.restledger-v3-datum
  "Interne opt-in datumadapter voor de begrensde Alternative C-prefixkern.
   Geen koppeling aan de publieke datumdispatcher en geen fallback."
  (:require [pastafari.restledger-v3-prefix :as prefix]
            [pastafari.call-watchdog :as watchdog]
            [pastafari.keuzestroom :as keuzes]
            [pastafari.koteletverdeling :as verdelingen]
            [pastafari.maandlengtes :as lengtes]
            [pastafari.maandnamen :as namen]
            [pastafari.maandweving :as weving])
  (:import [java.util Arrays]))

(def ^:private maximum-frame-bytes 176120)
(def ^:private maximum-chunk-bytes 4096)

(defn- weigering [code details]
  (throw (ex-info "De opt-in datumprojectie is niet bewezen binnen de vastgelegde grenzen."
                  (assoc details :code code))))

(defn- geldige-delen? [delen begin einde]
  (and (vector? delen)
       (<= 6 (count delen) 17)
       (every? (fn [deel]
                 (and (map? deel)
                      (integer? (:name-index deel))
                      (<= 1N (:name-index deel) 17N)
                      (integer? (:first-day deel))
                      (integer? (:last-day deel))
                      (<= (:first-day deel) (:last-day deel))))
               delen)
       (= (count delen) (count (set (map :name-index delen))))
       (= begin (:first-day (first delen)))
       (= einde (:last-day (peek delen)))
       (every? (fn [[links rechts]]
                 (= (inc (:last-day links)) (:first-day rechts)))
               (partition 2 1 delen))))

(defn- geldige-maandnamen? [indices month-count]
  (and (vector? indices)
       (= month-count (count indices))
       (every? #(and (integer? %) (<= 1N % 47N)) indices)
       (= month-count (count (set indices)))))

(defn- frame-segments [profile position rank]
  (let [profile-segments
        (mapcat (fn [[index value]]
                  (if (zero? index) [(str value)] ["," (str value)]))
                (map-indexed vector profile))]
    (vec (concat ["{\"profile\":["]
                 profile-segments
                 ["],\"p\":" (str position) ",\"rank\":\"" (str rank) "\"}"]))))

(defn- bounded-byte-chunks
  "Encode ASCII segments directly into <=4096-byte chunks; never assemble a full frame."
  [segments context]
  (loop [remaining (seq segments) offset 0
         buffer (byte-array maximum-chunk-bytes) used 0 total 0 chunks []]
    (when (zero? (mod total 1024))
      (prefix/check-call! context))
    (if (nil? remaining)
      {:chunks (if (pos? used) (conj chunks (Arrays/copyOf buffer used)) chunks)
       :frame-bytes total}
      (let [^String segment (first remaining)]
        (if (= offset (.length segment))
          (recur (next remaining) 0 buffer used total chunks)
          (let [code (int (.charAt segment offset))]
            (when (> code 127)
              (weigering :alternative-c-frame-encoding {:character-code code}))
            (when (>= total maximum-frame-bytes)
              (weigering :alternative-c-frame-size
                         {:frame-bytes (inc total) :limit maximum-frame-bytes}))
            (aset-byte buffer used (unchecked-byte code))
            (let [next-used (inc used) next-total (inc total) next-offset (inc offset)]
              (if (= next-used maximum-chunk-bytes)
                (recur remaining next-offset (byte-array maximum-chunk-bytes)
                       0 next-total (conj chunks buffer))
                (recur remaining next-offset buffer next-used next-total chunks)))))))))

(defn- kies-prefixdatum-met-contract
  "Select a real target year/profile/rank, then stream its internal bounded prefix.
   The contract-specific whole-call watchdog starts before date selection and
   remains active through frame encoding, prefix execution and month-name selection.
   The existing public dispatcher and legacy date APIs are untouched."
  [lijn berekeningsdag doeldag zoekbudget prefixbudget contract]
   (let [context (prefix/begin-call-context contract)]
     (binding [watchdog/*check!* #(prefix/check-call! context)
               watchdog/*ticks!* (atom 0)]
       (try
         (watchdog/check!)
       (when (and (= contract :canonical-p520-restledger-v3)
                  (not= [berekeningsdag doeldag zoekbudget]
                        [-15055654N -15055654N 128N]))
         (weigering :restledger-v3-date-mismatch {}))
       (when (and (= contract :canonical-p520-v2)
                  (not= [berekeningsdag doeldag zoekbudget]
                        [-15055654N -15055654N 128N]))
         (weigering :alternative-p520-v2-date-mismatch {}))
       (when (and (= contract :canonical-p3332-v1)
                  (not= [berekeningsdag doeldag zoekbudget]
                        [-15055694N -15055694N 128N]))
         (weigering :alternative-p3332-v1-date-mismatch {}))
       (when (and (= contract :canonical-p2122-v1)
                  (not= [berekeningsdag doeldag zoekbudget]
                        [-15055671N -15055581N 128N]))
         (weigering :alternative-p2122-v1-date-mismatch {}))
       (when-not (integer? doeldag)
         (weigering :target-not-interior-prefix-day {:target-day doeldag}))
       (let [{:keys [year cutlets month-count month-lengths] :as basis}
             (lengtes/kies-maandlengtes lijn berekeningsdag doeldag zoekbudget)
             open (:open-gate-day year)
             close (:close-gate-day year)
             positie (-' doeldag open)
             dagen (reduce +' 0N month-lengths)]
         (prefix/check-call! context)
         (when-not (and (map? year)
                        (integer? (:number year))
                        (integer? open)
                        (integer? close)
                        (< open doeldag close))
           (weigering :target-not-interior-prefix-day
                      {:open-gate-day open :close-gate-day close :target-day doeldag}))
         (when-not (and (integer? month-count)
                        (<= 3N month-count 47N)
                        (vector? month-lengths)
                        (= month-count (count month-lengths))
                        (every? #(and (integer? %) (<= 4N % 123N)) month-lengths)
                        (<= 252N dagen (case contract
                                         :canonical-p3332-v1 3700N
                                         :canonical-p2122-v1 4244N
                                         3569N))
                        (= (-' close open) dagen)
                        (geldige-delen? cutlets (inc open) close))
           (weigering :invalid-date-projection-structure {}))
         (when-not (and (integer? positie) (<= 1N positie) (< positie dagen))
           (weigering :invalid-prefix-position {:position positie :days dagen}))
         (when-not (and (integer? prefixbudget) (<= 1N prefixbudget (prefix/group-budget-limit context)))
           (weigering :invalid-weaving-budget {:budget prefixbudget}))
         (prefix/check-call! context)
         (let [totaal (weving/aantal-wevingen-groot month-lengths)
               after-total-check (prefix/check-call! context)
               saus (verdelingen/structuur-saus berekeningsdag year)
               weefrang (keuzes/kies-rang (keuzes/vraag-kom saus 4N 32N) totaal)]
           (when-not (and (integer? weefrang) (<= 1N weefrang totaal))
             (weigering :invalid-weaving-rank {}))
           (when (and (= contract :canonical-p3332-v1)
                    (not= [(:number year) open close month-count dagen positie]
                          [5000N -15059026N -15055326N 41N 3700N 3332N]))
           (weigering :alternative-p3332-v1-date-mismatch
                      {:year (:number year) :open-gate-day open :close-gate-day close
                       :months month-count :days dagen :position positie}))
         (when (and (= contract :canonical-p2122-v1)
                    (not= [(:number year) open close month-count dagen positie]
                          [5000N -15057703N -15053459N 45N 4244N 2122N]))
           (weigering :alternative-p2122-v1-date-mismatch
                      {:year (:number year) :open-gate-day open :close-gate-day close
                       :months month-count :days dagen :position positie}))
         (when-not (case contract
                     :canonical-p3332-v1
                     (and (= (count month-lengths) 41) (= month-count 41N)
                          (= dagen 3700N) (= positie 3332N))
                     :canonical-p2122-v1
                     (and (= (count month-lengths) 45) (= month-count 45N)
                          (= dagen 4244N) (= positie 2122N))
                     (and (<= (count month-lengths) 33)
                          (<= dagen 3569N) (<= positie 520N)))
           (weigering :alternative-c-scope
                      {:months (count month-lengths) :days dagen :position positie}))
           (prefix/check-call! context)
           (let [{:keys [chunks frame-bytes]}
                 (bounded-byte-chunks (frame-segments month-lengths positie weefrang) context)
                 after-frame-check (prefix/check-call! context)
                 prefix-result (prefix/prefix-kern-stream-in-context
                                context chunks month-lengths weefrang positie prefixbudget)
                 after-prefix-check (prefix/check-call! context)
                 maand-id (:month-id prefix-result)
                 maandprefix (:month-prefix prefix-result)
                 dag-in-maand (:day-in-month prefix-result)
                 maanddagen (if (vector? maandprefix)
                              (count (filter #(= maand-id %) maandprefix))
                              0)]
             (when-not (and (integer? maand-id)
                            (<= 1N maand-id month-count)
                            (vector? maandprefix)
                            (= positie (count maandprefix))
                            (= positie (:prefix-position prefix-result))
                            (= maand-id (peek maandprefix))
                            (integer? dag-in-maand)
                            (<= 1N dag-in-maand (nth month-lengths (dec (int maand-id))))
                            (= dag-in-maand maanddagen)
                            (<= (:prefix-cell-upper-bound prefix-result) prefixbudget))
               (weigering :invalid-date-projection-structure
                          {:month-id maand-id :day-in-month dag-in-maand
                           :prefix-position (:prefix-position prefix-result)}))
             (let [before-name-selection (watchdog/check!)
                   naam-totaal (namen/aantal-maandnaamreeksen 47N month-count)
                   naamrang (keuzes/kies-rang (keuzes/vraag-kom saus 5N 33N) naam-totaal)
                   maandnamen (namen/maandnamen-op-rang 47N month-count naamrang)
                   after-name-selection (watchdog/check!)
                   kotelet (some #(when (<= (:first-day %) doeldag (:last-day %)) %) cutlets)]
               (when-not (geldige-maandnamen? maandnamen month-count)
                 (weigering :invalid-date-projection-structure
                            {:month-name-indices-count (count maandnamen)}))
               (when-not kotelet
                 (weigering :date-cutlet-not-found {:target-day doeldag}))
               (let [dag-in-kotelet (inc (-' doeldag (:first-day kotelet)))
                     datumvelden [(:number year) (:name-index kotelet)
                                  dag-in-kotelet
                                  (nth maandnamen (dec (int maand-id)))
                                  dag-in-maand]]
                 (when-not (and (integer? dag-in-kotelet)
                                (<= 1N dag-in-kotelet
                                    (inc (-' (:last-day kotelet) (:first-day kotelet))))
                                (= 5 (count datumvelden))
                                (every? integer? datumvelden))
                   (weigering :invalid-date-projection-structure
                              {:date-components datumvelden}))
                 (let [after-date-fields-check (prefix/check-call! context)
                       telemetry (prefix/call-telemetry context)]
                   (assoc basis
                          :date-components datumvelden
                          :month-prefix maandprefix
                          :month-prefix-cell-upper-bound (:prefix-cell-upper-bound prefix-result)
                          :prefix-position (:prefix-position prefix-result)
                          :date-proof-scope :bounded-prefix-only
                          :month-weaving-computed? false
                          :alternative-c (assoc (:alternative-c prefix-result)
                                                :whole-call-telemetry telemetry
                                                :full-frame-buffer-allocated? false)
                          :whole-call-telemetry telemetry
                          :streaming-transport (:streaming-transport prefix-result)
                          :streaming-frame-bytes frame-bytes
                          :full-frame-buffer-allocated? false
                          :budget-contract contract
                          :restledger (:restledger prefix-result)
                          :production-date-selection-invoked? true)))))))
       (catch clojure.lang.ExceptionInfo error
         (throw (ex-info (.getMessage error)
                         (assoc (ex-data error)
                                :alternative-c-telemetry (prefix/call-telemetry context)
                                :full-frame-buffer-allocated? false)
                         error)))))))
  
(defn kies-prefixdatum-opt-in
  "Legacy bounded route; unchanged default and group ceiling."
  ([lijn berekeningsdag doeldag]
   (kies-prefixdatum-opt-in lijn berekeningsdag doeldag 128N 5000000N))
  ([lijn berekeningsdag doeldag zoekbudget prefixbudget]
   (kies-prefixdatum-met-contract lijn berekeningsdag doeldag zoekbudget prefixbudget :legacy)))

(defn kies-prefixdatum-p520-v2-opt-in
  "Explicit canonical p520-only budget contract. No dispatcher or fallback."
  [lijn berekeningsdag doeldag zoekbudget prefixbudget]
  (kies-prefixdatum-met-contract lijn berekeningsdag doeldag zoekbudget prefixbudget :canonical-p520-v2))

(defn kies-prefixdatum-p3332-v1-opt-in
  "Explicit canonical p3332-only budget contract. No dispatcher or fallback."
  [lijn berekeningsdag doeldag zoekbudget prefixbudget]
  (kies-prefixdatum-met-contract lijn berekeningsdag doeldag zoekbudget prefixbudget :canonical-p3332-v1))

(defn kies-prefixdatum-p2122-v1-opt-in
  "Explicit canonical p2122-only budget contract. No dispatcher or fallback."
  [lijn berekeningsdag doeldag zoekbudget prefixbudget]
  (kies-prefixdatum-met-contract lijn berekeningsdag doeldag zoekbudget prefixbudget
                                 :canonical-p2122-v1))

(defn kies-prefixdatum-restledger-v3-opt-in
  "Afzonderlijke QA-kandidaat, uitsluitend het vastgelegde P520-geval."
  [lijn berekeningsdag doeldag zoekbudget prefixbudget]
  (kies-prefixdatum-met-contract lijn berekeningsdag doeldag zoekbudget prefixbudget
                                 :canonical-p520-restledger-v3))
