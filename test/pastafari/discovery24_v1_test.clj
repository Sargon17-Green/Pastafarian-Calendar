(ns pastafari.discovery24-v1-test
  (:require [clojure.edn :as edn]
            [clojure.string :as string]
            [pastafari.discovery24-v1 :as v1]
            [pastafari.normative-oracle :as oracle])
  (:import [java.security MessageDigest]
           [java.nio.charset StandardCharsets]))

;; Onafhankelijke, expliciete inventaris uit de zevengevallenclassificatie.
(def ^:private gevallen
  {:base-first [-15055671N -15057702N 5000N 1N :eerste nil]
   :base-middle [-15055671N -15055581N 5000N 2122N :p2122 13056276N]
   :base-last [-15055671N -15053459N 5000N 4244N :laatste nil]
   :previous-last [-15055671N -15057703N 4999N 4126N :laatste nil]
   :next-first [-15055671N -15053458N 5001N 1N :p1 5000000N]
   :shifted-plus-17 [-15055654N -15055654N 5000N 520N :p520 5218257N]
   :shifted-minus-23 [-15055694N -15055694N 5000N 3332N :p3332 8579804N]})
(defn- eis! [ok code gegevens]
  (when-not ok (throw (ex-info "Onafhankelijke DISCOVERY24-v1-poort mislukt."
                               (assoc gegevens :code code)))))
(defn- sha [s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes (str s) StandardCharsets/US_ASCII)))))
(defn- sha-bytes [raw]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256") raw))))
(defn- lees-orakel [id normprofiel saus]
  (let [pins (edn/read-string (slurp "qa/clojure-dutch/discovery24_v1_oracle_pins.edn"))
        pin (get pins id)
        bewijs (edn/read-string (slurp "discovery24-v1-evidence/oracle-input.edn"))
        raw (java.nio.file.Files/readAllBytes
              (.toPath (java.io.File. "discovery24-v1-evidence/oracle.edn")))
        historisch (edn/read-string (String. raw StandardCharsets/UTF_8))
        success (if (= id :base-middle) historisch (:success historisch))
        totaal (bigint (java.math.BigInteger. (:total bewijs)))
        rang (oracle/choose-rank (oracle/ask-bowl saus 4N oracle/seal-month-weaving) totaal)]
    (eis! (and pin
               (= (:proof-sha256 pin) (sha-bytes raw))
               (= (:profile historisch) normprofiel (:profile bewijs))
               (= (:profile-sha256 pin) (sha (string/join "," normprofiel)))
               (= (:root-sha256 pin) (sha totaal))
               (= (:rank-sha256 pin) (sha rang) (:rank-sha256 historisch))
               (= (str rang) (:rank bewijs))
               (= (:prefix-sha256 pin) (:prefix-sha256 success))
               (= (:month-id pin) (:month-id success))
               (= (:day-in-month pin) (:day-in-month success))
               (if (= id :base-middle)
                 (and (true? (:five-field-oracle? historisch))
                      (true? (:independent-decompositions-match? historisch)))
                 (= "PREFIX_CERTIFIED" (:status success)))
               (if (= id :shifted-minus-23)
                 (= (:prefix-sha256 success) (get-in historisch [:inplace-success :prefix-sha256]))
                 true))
          :historische-orakelidentiteit {:id id})
    pin))
(defn- normatief [id berekening doel jaar positie route]
  (let [staat (oracle/new-gate-state)
        j (oracle/find-target-year staat berekening doel)
        begin (inc (:open-gate-day j))
        einde (:close-gate-day j)
        saus (oracle/sauce berekening begin)
        k (oracle/choose-cutlet-count saus j)
        verdeling (oracle/choose-cutlet-partition staat berekening saus j k)
        delen (oracle/materialize-cutlets staat j verdeling (oracle/choose-cutlet-names saus k))
        deel (some #(when (<= (:first-day %) doel (:last-day %)) %) delen)
        m (oracle/choose-month-count saus j)
        profiel (oracle/choose-month-lengths saus j m)
        namen (oracle/choose-month-names saus m)
        pin (when (#{:p520 :p2122 :p3332} route) (lees-orakel id profiel saus))
        maand-id (cond pin (:month-id pin) (= route :laatste) m :else 1N)
        dag (cond pin (:day-in-month pin) (= route :laatste) (peek profiel) :else 1N)
        velden [(:number j) (:name-index deel) (inc (-' doel (:first-day deel)))
                (nth namen (dec (int maand-id))) dag]]
    (eis! (and deel (= jaar (:number j)) (= positie (-' doel (:open-gate-day j)))
               (= (-' einde (:open-gate-day j)) (reduce +' 0N profiel))
               (if (= route :laatste) (= doel einde) true)
               (if (#{:eerste :p1} route) (= doel begin) true)
               (if pin (= velden (:fields pin)) true))
          :normatieve-identiteit {:id id :velden velden})
    {:velden velden :jaar j :profiel profiel :pin pin :maand-id maand-id :dag dag}))
(defn- weigering [berekening doel code]
  (eis! (= code (try (v1/kies-datum-discovery24-v1 berekening doel)
                     nil (catch clojure.lang.ExceptionInfo e (:code (ex-data e)))))
        :onverwachte-weigering {:berekening berekening :doel doel}))
(defn- binnen? [route t]
  (let [[wand writes scalar bit payload] (case route
         :p520 [90000000000N 5000000N 550000000000N 65000000000000000000000N 1000000000N]
         :p3332 [180000000000N 11000000N 5600000000000N 820000000000000000000000N 1550000000N]
         :p2122 [300000000000N 11000000N 4877235271424N 39403835375643813315968N 344031454N])]
    (and t (= wand (:wall-limit-nanos t)) (= 268435456 (:heap-delta-limit-bytes t))
         (= writes (:dp-cell-write-limit t))
         (<= 0 (:elapsed-nanos t) wand) (<= 0 (:heap-delta-bytes t) 268435456)
         (<= 0 (:dp-cell-writes t) writes) (<= 0 (:scalar-primitives t) scalar)
         (<= 0 (:bit-work t) bit) (<= 0 (:live-payload-upper-bound-bits t) payload)
         (<= 0 (:max-word-bits t) (:word-bits t)))))
(defn -main [naam]
  (let [id (keyword naam)
        [berekening doel jaar positie route cap] (get gevallen id)
        source (System/getenv "GITHUB_SHA")
        path "discovery24-v1-evidence/resultaat.edn"
        basis {:project-id "PC-BRANCH-CLOJURE-DUTCH" :source-sha source
               :run-id (System/getenv "GITHUB_RUN_ID") :attempt (System/getenv "GITHUB_RUN_ATTEMPT")
               :case id :version :discovery24-v1 :stage2-accepted? false :status :NOT_ACCEPTED}]
    (spit path (pr-str basis))
    (try
      (eis! (and (contains? gevallen id) (re-matches #"[0-9a-f]{40}" source)
                 (= "1" (:attempt basis))) :identiteit {})
      (weigering -15055671N -15057701N :discovery24-v1-case-not-supported)
      (weigering -15055671N -15055580N :discovery24-v1-case-not-supported)
      (weigering -15055671.0 doel :discovery24-v1-invalid-day)
      (let [{:keys [velden profiel pin] :as verwacht} (normatief id berekening doel jaar positie route)
            actueel (v1/kies-datum-discovery24-v1 berekening doel)
            prefix (:month-prefix actueel)
            digest (when prefix (sha (string/join "," prefix)))
            t (:whole-call-telemetry actueel)
            result (assoc basis :expected velden :actual (:date-components actueel)
                          :route route :position positie :cap cap :billed (:month-prefix-cell-upper-bound actueel)
                          :profile-sha256 (sha (string/join "," profiel)) :prefix-sha256 digest
                          :proof-pin pin :telemetry t
                          :month-weaving-computed? (:month-weaving-computed? actueel))]
        (spit path (pr-str result))
        (eis! (and (= velden (:date-components actueel))
                   (= id (:discovery24-case actueel))
                   (= :discovery24-v1 (:discovery24-version actueel))
                   (= route (:discovery24-route actueel))
                   (= cap (:discovery24-prefix-cap actueel))
                   (= 128N (:discovery24-search-budget actueel))
                   (= profiel (:month-lengths actueel))
                   (= (select-keys (:jaar verwacht) [:number :open-gate-day :close-gate-day])
                      (select-keys (:year actueel) [:number :open-gate-day :close-gate-day]))
                   (false? (:month-weaving-computed? actueel))
                   (not (contains? actueel :month-weaving))
                   (if (= route :p1)
                     (and (= [1N] prefix) (= 1N (:prefix-position actueel))
                          (= 0N (:month-prefix-cell-upper-bound actueel)))
                     true)
                   (if pin
                     (and (= (:prefix-sha256 pin) digest)
                          (= positie (count prefix) (:prefix-position actueel))
                          (= (:month-id pin) (peek prefix))
                          (= (:day-in-month pin) (count (filter #(= (:month-id pin) %) prefix)))
                          (= cap (:month-prefix-cell-upper-bound actueel))
                          (binnen? route t))
                     true))
              :differentiaal-of-budget result)
        (spit path (str (pr-str (assoc result :status :PASS_DISCOVERY24_V1_CASE_ONLY)) "\n"))
        (println "PASS_DISCOVERY24_V1_CASE_ONLY" naam))
      (catch Throwable e
        (spit "discovery24-v1-evidence/fout.edn"
              (pr-str {:message (.getMessage e) :data (ex-data e)}))
        (throw e)))))
