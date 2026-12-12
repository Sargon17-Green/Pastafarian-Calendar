(ns pastafari.restledger-poorten
  "Negatieve regressies op de geïsoleerde v3-kandidaat. Geen dispatcherwijziging."
  (:require [clojure.edn :as edn]
            [clojure.string :as tekst]
            [pastafari.keuzestroom :as keuzes]
            [pastafari.maandlengtes :as lengtes]
            [pastafari.maandnamen :as namen]
            [pastafari.maandweving :as weving]
            [pastafari.poortposities :as poorten]
            [pastafari.restledger-v3-datum :as datum]
            [pastafari.restledger-v3-prefix :as kern])
  (:import [java.nio.charset StandardCharsets]
           [java.security MessageDigest]))

(def ^:private dag -15055654N)
(def ^:private budget 100000N)
(def ^:private contract :canonical-p520-restledger-v3)
(def ^:private invoer-sha "e37f83700c897f12bc9c9cca9dab714e386b87fc2e72083d9b8ed8370ae30f50")
(def ^:private rang-sha "a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4")
(def ^:private grenzen
  {:scalar 550000000000N :bit 65000000000000000000000N :payload 1000000000N
   :write 5000000N :wall-limit-nanos 90000000000N :heap-delta-limit-bytes 268435456N})
(def ^:private certificaat
  {:scalar 548176392704N :bit 64451838941170797954816N :payload 987726308N})

(defn- eis [ok code gegevens]
  (when-not ok
    (throw (ex-info "De negatieve regressiepoort faalde." (assoc gegevens :code code)))))

(defn- sha [^String s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes s StandardCharsets/UTF_8)))))

(defn- meetplaats [sym]
  (or (ns-resolve 'pastafari.restledger-v3-prefix sym)
      (throw (ex-info "Ontbrekende meetplaats." {:symbool sym}))))

(defn- weiger [id verwacht uitvoer]
  (let [d (try (uitvoer) nil (catch clojure.lang.ExceptionInfo e (ex-data e)))]
    (eis (and (= verwacht (:code d))
              (not-any? #(contains? d %) [:date-components :month-prefix :month-weaving
                                           :month-id :day-in-month :restledger :date-proof-scope]))
         :onjuiste-weigering {:proef id :verwacht verwacht :waarneming d})
    d))

(defn- dagproeven []
  ;; Foute invoer moet stoppen vóór enige structuurberekening.
  (with-redefs [lengtes/kies-maandlengtes
                (fn [& _] (throw (ex-info "Onverwachte datumselectie." {:code :datumselectie})))]
    (mapv (fn [[id a b z]]
            (let [d (weiger id :restledger-v3-date-mismatch
                            #(datum/kies-prefixdatum-restledger-v3-opt-in nil a b z budget))]
              (eis (= 0 (get-in d [:alternative-c-telemetry :dp-cell-writes]))
                   :voortijdig-werk {:proef id})
              {:proef id :invoer [a b z] :code (:code d)}))
          [[:berekeningsdag (dec dag) dag 128N] [:doeldag dag (inc dag) 128N]
           [:breuk dag 0.5 128N] [:zoekbudget dag dag 127N]])))

(defn- kader [[profiel positie rang]]
  ;; Afzonderlijke segmenten van maximaal 2048 bytes, ook over de ranggrens.
  (mapv (fn [^String s] (.getBytes s StandardCharsets/US_ASCII))
        (concat [(str "{\"profile\":[" (tekst/join "," profiel) "],\"p\":" positie ",\"rank\":\"")]
                (map #(apply str %) (partition-all 2048 rang)) ["\"}"])))

(defn- kaderproef [[id invoer verwachting limiet code veld dimensie]]
  (let [[profiel positie rang] verwachting
        context (cond-> (kern/begin-call-context contract)
                  dimensie (assoc :resource-limits (assoc grenzen dimensie
                                                         (dec (certificaat dimensie)))))
        lees (meetplaats 'parse-rank-after-admission)
        origineel @lees
        gelezen (atom 0)
        d (with-redefs-fn
            {lees (fn [& args] (swap! gelezen inc) (apply origineel args))
             #'weving/aantal-wevingen-groot
             (fn [& _] (throw (ex-info "Onverwachte worteltelling." {:code :worteltelling})))}
            (fn [] (weiger id code
                           #(kern/prefix-kern-stream-in-context
                             context (kader invoer) profiel (bigint rang) positie limiet))))
        t (kern/call-telemetry context)]
    (eis (and (= (if (= id :kader-rang) 1 0) @gelezen)
              (= veld (:field d)) (= dimensie (:dimension d))
              (zero? (:dp-cell-writes t))
              (if (zero? @gelezen) (zero? (:scalar-primitives t)) (pos? (:scalar-primitives t)))
              (or (nil? dimensie)
                  (and (= certificaat (select-keys (:certificate d) (keys certificaat)))
                       (= (dec (certificaat dimensie)) (:limit d)))))
         :kadercontrole {:proef id :weigering d :telemetrie t :rangdecoderingen @gelezen})
    {:proef id :budget limiet :weigering d :rangdecoderingen @gelezen
     :dp-schrijfacties (:dp-cell-writes t) :bewerkingen (:scalar-primitives t)}))

(defn- kaderproeven [profiel rang]
  (let [juist [profiel 520N rang]
        ander-profiel [(-> profiel (update 0 inc) (update 1 dec)) 520N rang]
        andere-positie [profiel 519N rang]
        andere-rang [profiel 520N (str (subs rang 0 (dec (count rang)))
                                       (if (= \0 (last rang)) "1" "0"))]
        onjuist :restledger-v3-input-mismatch
        verschil :alternative-c-frame-mismatch]
    (mapv kaderproef
          (concat
           [[:profiel ander-profiel ander-profiel budget onjuist]
            [:positie andere-positie andere-positie budget onjuist]
            [:rang andere-rang andere-rang budget onjuist]
            [:kader-profiel ander-profiel juist budget verschil :profile-or-position]
            [:kader-positie andere-positie juist budget verschil :profile-or-position]
            [:kader-rang andere-rang juist budget verschil :rank]
            [:voorloopnul [profiel 520N (str "0" rang)] juist budget :leading-zero :rank]]
           (for [[id b] [[:nul 0N] [:negatief -1N] [:boven-grens 5000001N]
                         [:niet-geheel 1.5] [:ontbreekt nil]]]
             [id juist juist b :invalid-weaving-budget])
           (for [d [:scalar :bit :payload]]
             [d juist juist budget :alternative-c-resource-bound nil d])))))

(defn- telemetrie! [t]
  (eis (and (= (:wall-limit-nanos grenzen) (:wall-limit-nanos t))
            (= (:heap-delta-limit-bytes grenzen) (:heap-delta-limit-bytes t))
            (= (:write grenzen) (:dp-cell-write-limit t))
            (= (:scalar grenzen) (:scalar-limit t))
            (= (:bit grenzen) (:bit-limit t))
            (= (:payload grenzen) (:payload-limit t))
            (<= 1 (:elapsed-nanos t) (:wall-limit-nanos t))
            (<= 0 (:heap-delta-bytes t) (:heap-delta-limit-bytes t))
            (= 0 (:dp-cell-writes t))
            (<= 1 (:scalar-primitives t) (:scalar-limit t))
            (<= 1 (:bit-work t) (:bit-limit t))
            (= (:payload certificaat) (:live-payload-upper-bound-bits t))
            (= 85722N (:word-bits t))
            (<= 1 (:max-word-bits t) (:word-bits t)))
       :meetgrens {:telemetrie t}))

(defn- datumproef [profiel rang totaal]
  (let [lijn (poorten/bouw-poortlijn 128N)
        verwacht (inc (*' (dec (count profiel)) (dec (reduce +' 0N profiel))))
        werk (atom {:actieve-selectie 0 :suffixtelling 0 :restafleiding 0
                    :naamfamilie 0 :naamkom 0 :naamselectie 0})
        stop (fn [soort] (fn [& _] (swap! werk update soort inc)
                           (throw (ex-info "Werk na budgetweigering." {:code soort}))))
        vraag keuzes/vraag-kom
        stroom kern/prefix-kern-stream-in-context
        wortel weving/aantal-wevingen-groot
        kaders (atom 0)
        totalen (atom 0)
        d (with-redefs-fn
            {(meetplaats 'selecteer-actieve-rest) (stop :actieve-selectie)
             (meetplaats 'suffix-count-inplace) (stop :suffixtelling)
             (meetplaats 'leid-restblok-af) (stop :restafleiding)
             #'namen/aantal-maandnaamreeksen (stop :naamfamilie)
             #'namen/maandnamen-op-rang (stop :naamselectie)
             #'keuzes/vraag-kom (fn [saus kom zegel]
                                  (if (= [kom zegel] [5N 33N])
                                    ((stop :naamkom)) (vraag saus kom zegel)))
             #'weving/aantal-wevingen-groot
             (fn [p] (let [t (wortel p)]
                       (eis (and (= profiel p) (= totaal (str t))) :wortelverschil {})
                       (swap! totalen inc) t))
             #'kern/prefix-kern-stream-in-context
             (fn [c delen p r k b]
               (eis (and (= contract (:budget-contract c)) (= 5000000N (kern/group-budget-limit c))
                         (= profiel p) (= rang (str r)) (= 520N k) (= budget b))
                    :routeverschil {})
               (swap! kaders inc)
               (stroom c delen p r k b))}
            (fn [] (weiger :datum :bounded-prefix-budget-unproven
                           #(datum/kies-prefixdatum-restledger-v3-opt-in
                             lijn dag dag 128N budget))))]
    (eis (and (= 1 @kaders) (= 2 @totalen) (every? zero? (vals @werk))
              (= 114177N verwacht (:required-next d) (:next-charge d))
              (= :ACTIVE (:group d)) (= 1 (:prefix-length d))
              (= 0N (:billed-before d)) (= budget (:budget d))
              (false? (:full-frame-buffer-allocated? d)))
         :boekingsverschil {:weigering d :geblokkeerd-werk @werk :kaders @kaders :totalen @totalen})
    (telemetrie! (:alternative-c-telemetry d))
    {:invoer [dag dag 128N budget] :contract contract :profiel profiel :positie 520
     :rang-sha256 (sha rang) :totaal-sha256 (sha totaal) :vereist verwacht
     :gecontroleerde-kaders @kaders :gecontroleerde-worteltellingen @totalen
     :geblokkeerd-werk @werk :weigering d}))

(defn -main [mapnaam]
  (let [pad (str mapnaam "/resultaat.edn")
        stand (atom {:project-id "PC-BRANCH-CLOJURE-DUTCH"
                     :head (System/getenv "GITHUB_SHA") :run (System/getenv "GITHUB_RUN_ID")
                     :attempt (System/getenv "GITHUB_RUN_ATTEMPT") :mode "poorten"
                     :kandidaat "39783ed59f396bb77b370bfea537a7b314b34bd1"
                     :stage2-accepted? false :integrated? false :result :NOT_ACCEPTED})
        bewaar #(spit pad (str (pr-str @stand) "\n") :encoding "UTF-8")]
    (bewaar)
    (try
      (let [bron (slurp (str mapnaam "/oracle-input.edn") :encoding "UTF-8")]
        (eis (and (= "1.11.1" (clojure-version))
                  (re-matches #"[0-9a-f]{40}" (or (:head @stand) ""))
                  (re-matches #"[1-9][0-9]*" (or (:run @stand) ""))
                  (= "1" (:attempt @stand)) (= invoer-sha (sha bron))) :bronidentiteit {})
        (let [{:keys [profile rank total]} (edn/read-string bron)]
          (eis (and (= rang-sha (sha rank)) (= 33 (count profile)) (= 3569 (reduce + profile))
                    (<= 1N (bigint rank) (bigint total))) :orakel {})
          (swap! stand assoc :invoer-sha256 invoer-sha :clojure (clojure-version)
                 :dagproeven (dagproeven) :kaderproeven (kaderproeven profile rank))
          (bewaar)
          (eis (= [4 15] (mapv #(count (get @stand %)) [:dagproeven :kaderproeven]))
               :aantal-proeven {})
          (swap! stand assoc :datumproef (datumproef profile rank total)
                 :result :PASS_RESTLEDGER_POORTEN_QA_ONLY)
          (bewaar)
          (println "PASS_RESTLEDGER_POORTEN_QA_ONLY")))
      (catch Throwable e
        (swap! stand assoc :result :NOT_ACCEPTED :fout (.getMessage e) :gegevens (ex-data e))
        (bewaar)
        (throw e)))))
