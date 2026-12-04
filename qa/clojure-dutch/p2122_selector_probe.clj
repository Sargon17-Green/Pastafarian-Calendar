(ns p2122-selector-probe
  (:require [pastafari.alternatieve-datumprojectie :as adapter]
            [pastafari.alternatieve-prefix :as prefix]
            [pastafari.call-watchdog :as watchdog]
            [pastafari.keuzestroom :as keuzes]
            [pastafari.koteletverdeling :as verdelingen]
            [pastafari.maandlengtes :as lengtes]
            [pastafari.maandweving :as weving]
            [pastafari.poortposities :as poorten]
            [pastafari.p2122-admission :as gate])
  (:import [java.nio.charset StandardCharsets]
           [java.security MessageDigest]))

;; QA only: production selector and exact root count, NOT prefix DP or full weaving.
(defn require! [ok label]
  (when-not ok (throw (ex-info "P2122 selector QA failed" {:label label}))))
(defn sha [s]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes ^String s StandardCharsets/US_ASCII)))))
(defn lookup! [ns sym]
  (or (ns-resolve ns sym) (throw (ex-info "Missing source target" {:ns ns :symbol sym}))))
(defn refusal-code [f]
  (try (f) :unexpected-success
       (catch clojure.lang.ExceptionInfo e (:code (ex-data e)))))
(def caps {:scalar 4877235271424N :bit 39403835375643813315968N :payload 344031454N})

(defn watchdog-controls! []
  (let [c (prefix/begin-call-context :legacy)
        expired (assoc-in c [:watchdog :deadline-nanos] (dec (System/nanoTime)))
        heap-over (assoc-in c [:watchdog :baseline-heap-bytes] (- (* 512 1024 1024)))]
    (require! (= :alternative-c-time-watchdog (refusal-code #(prefix/check-call! expired))) :deadline-control)
    (require! (= :alternative-c-heap-watchdog (refusal-code #(prefix/check-call! heap-over))) :heap-control)
    (println "WATCHDOG_NEGATIVE_CONTROLS=PASS")))

(defn selector! [archive]
  (let [context (prefix/begin-call-context :legacy)
        ticks (atom 0)
        calls (atom 0)
        no-prefix (fn [& _] (throw (ex-info "Prefix execution forbidden" {:code :unexpected-prefix})))
        result
        (binding [watchdog/*check!* #(do (swap! calls inc) (prefix/check-call! context))
                  watchdog/*ticks!* ticks]
          (with-redefs [prefix/prefix-kern-stream-in-context no-prefix
                        prefix/prefix-kern no-prefix
                        weving/weving-op-rang no-prefix]
            (watchdog/check!)
            (let [line (poorten/bouw-poortlijn 128N)
                  {:keys [year month-count month-lengths]}
                  (lengtes/kies-maandlengtes line -15055671N -15055581N 128N)
                  position (-' -15055581N (:open-gate-day year))]
              (watchdog/check!)
              (require! (= [5000N -15057703N -15053459N 45N 4244N 2122N]
                           [(:number year) (:open-gate-day year) (:close-gate-day year)
                            month-count (reduce +' 0N month-lengths) position]) :date-identity)
              (require! (= gate/canonical-profile month-lengths) :profile-identity)
              (let [total (weving/aantal-wevingen-groot month-lengths)
                    _ (watchdog/check!)
                    root-text (str total)
                    sauce (verdelingen/structuur-saus -15055671N year)
                    rank (keuzes/kies-rang (keuzes/vraag-kom sauce 4N 32N) total)
                    _ (watchdog/check!)
                    rank-text (str rank)
                    segments ((lookup! 'pastafari.alternatieve-datumprojectie 'frame-segments)
                              month-lengths position rank)
                    {:keys [chunks frame-bytes]}
                    ((lookup! 'pastafari.alternatieve-datumprojectie 'bounded-byte-chunks) segments context)
                    _ (watchdog/check!)
                    admitted (gate/pre-admit chunks month-lengths position 13056276N caps)
                    _ (watchdog/check!)
                    archived ((lookup! 'p2122-admission-probe 'fixture) archive)]
                (require! (= 22470 (.bitLength (biginteger total))) :root-width)
                (require! (= "c0c08ac89c8faaaf589d1b3e076fe1e96405f2ad7172a15efa9d028fb43fb6f8"
                             (sha root-text)) :independent-root-hash)
                (require! (<= 1N rank total) :rank-bound)
                (require! (= 6764 (count rank-text)) :rank-length)
                (require! (= rank-text (:rank-text admitted) archived) :immutable-archived-rank-equality)
                (require! (= gate/canonical-rank-sha (sha rank-text)) :rank-sha)
                (require! (= [6955 [4096 2859]] [frame-bytes (mapv alength chunks)]) :transport)
                (require! (= false (:rank-decoded? admitted)) :no-gate-rank-decode)
                (doseq [dimension [:scalar :bit :payload]]
                  (require! (= :p2122-resource-bound
                               (refusal-code #(gate/pre-admit chunks month-lengths position
                                                             13056276N (update caps dimension dec))))
                            [:certificate-negative dimension]))
                (watchdog/check!)
                {:root-sha (sha root-text) :rank-sha (sha rank-text)
                 :frame-bytes frame-bytes :chunk-sizes (mapv alength chunks)
                 :certificate (:certificate admitted)}))))
        telemetry (prefix/call-telemetry context)]
    (require! (and (pos? @ticks) (pos? @calls)) :active-watchdog)
    (require! (= 0N (:dp-cell-writes telemetry)) :zero-prefix-dp-writes)
    (require! (<= (:elapsed-nanos telemetry) 90000000000) :elapsed)
    (require! (<= (:heap-delta-bytes telemetry) 268435456) :heap)
    (println (pr-str (assoc result :telemetry telemetry :watchdog-ticks @ticks
                            :watchdog-checks @calls)))
    (println "PASS_SELECTOR_ROOT_TRANSPORT_ONLY; PREFIX_DP=NOT_RUN; DATE_NATIVE=NOT_RUN")))

(defn -main [& args]
  (require! (= 1 (count args)) :arguments)
  (watchdog-controls!)
  (selector! (first args)))
