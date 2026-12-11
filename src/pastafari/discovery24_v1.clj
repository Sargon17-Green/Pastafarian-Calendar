(ns pastafari.discovery24-v1
  "Afzonderlijke expliciete ingang voor uitsluitend de zeven canonieke gevallen."
  (:require [pastafari.poortposities :as poorten]
            [pastafari.datumprojectie :as datum]
            [pastafari.alternatieve-datumprojectie :as alternatief]))

(def ^:private gevallen
  {[-15055671N -15057702N] {:id :base-first :jaar 5000N :positie 1N :route :eerste}
   [-15055671N -15055581N] {:id :base-middle :jaar 5000N :positie 2122N :route :p2122 :cap 13056276N}
   [-15055671N -15053459N] {:id :base-last :jaar 5000N :positie 4244N :route :laatste}
   [-15055671N -15057703N] {:id :previous-last :jaar 4999N :positie 4126N :route :laatste}
   [-15055671N -15053458N] {:id :next-first :jaar 5001N :positie 1N :route :p1 :cap 5000000N}
   [-15055654N -15055654N] {:id :shifted-plus-17 :jaar 5000N :positie 520N :route :p520 :cap 5218257N}
   [-15055694N -15055694N] {:id :shifted-minus-23 :jaar 5000N :positie 3332N :route :p3332 :cap 8579804N}})

(defn- weiger [code]
  (throw (ex-info "Datum buiten het bewijscontract DISCOVERY24-v1." {:code code})))

(defn kies-datum-discovery24-v1
  "Vijf numerieke velden met bewijsmetadata; geen algemene dispatcher, fallback of vrij budget."
  [berekening doel]
  (when-not (and (integer? berekening) (integer? doel))
    (weiger :discovery24-v1-invalid-day))
  (let [{:keys [id jaar positie route cap] :as contract} (get gevallen [berekening doel])]
    (when-not contract
      (weiger :discovery24-v1-case-not-supported))
    (let [lijn (poorten/bouw-poortlijn 128N)
          resultaat
          (case route
            :eerste (datum/kies-eerste-dag-zonder-weving lijn berekening doel 128N)
            :laatste (datum/kies-laatste-dag-zonder-weving lijn berekening doel 128N)
            :p1 (datum/kies-prefixdag-zonder-volledige-weving lijn berekening doel 128N cap)
            :p520 (alternatief/kies-prefixdatum-p520-v2-opt-in lijn berekening doel 128N cap)
            :p2122 (alternatief/kies-prefixdatum-p2122-v1-opt-in lijn berekening doel 128N cap)
            :p3332 (alternatief/kies-prefixdatum-p3332-v1-opt-in lijn berekening doel 128N cap))
          velden (:date-components resultaat)
          j (:year resultaat)
          contractnaam (case route :p520 :canonical-p520-v2 :p2122 :canonical-p2122-v1
                         :p3332 :canonical-p3332-v1 nil)
          bereik (case route :eerste :first-day-only :laatste :last-day-only :bounded-prefix-only)]
      (when-not (and (vector? velden) (= 5 (count velden)) (every? integer? velden)
                     (= jaar (first velden) (:number j))
                     (= positie (-' doel (:open-gate-day j)))
                     (<= doel (:close-gate-day j))
                     (= bereik (:date-proof-scope resultaat))
                     (false? (:month-weaving-computed? resultaat))
                     (not (contains? resultaat :month-weaving))
                     (if cap
                       (and (= positie (:prefix-position resultaat))
                            (= positie (count (:month-prefix resultaat)))
                            (integer? (:month-prefix-cell-upper-bound resultaat))
                            (<= 0N (:month-prefix-cell-upper-bound resultaat) cap))
                       true)
                     (if contractnaam
                       (and (= contractnaam (:budget-contract resultaat))
                            (= cap (:month-prefix-cell-upper-bound resultaat))
                            (true? (:production-date-selection-invoked? resultaat)))
                       true))
        (weiger :discovery24-v1-proof-mismatch))
      (assoc resultaat
             :discovery24-version :discovery24-v1
             :discovery24-case id
             :discovery24-route route
             :discovery24-search-budget 128N
             :discovery24-prefix-cap cap))))
