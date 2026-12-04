(ns p2122-admission-probe
  (:require [pastafari.p2122-admission :as gate]
            [clojure.string :as str])
  (:import [java.nio.charset StandardCharsets]
           [java.nio.file Files Paths]
           [java.security MessageDigest]
           [java.util Arrays]
           [java.util.zip ZipFile]))

;; Explicit standalone QA. Run only with the exact archived input ZIP.
;; clojure -M -i qa/clojure-dutch/p2122_admission_probe.clj -m p2122-admission-probe PATH_TO_ZIP
(defn- require! [condition label]
  (when-not condition (throw (ex-info "Probe failed" {:label label}))))
(defn- digest [^bytes data]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256") data))))
(defn- fixture [path]
  (let [p (Paths/get path (make-array String 0))]
    (require! (= 34016 (Files/size p)) :zip-size)
    (require! (= "d02e29e5b61286d76b946da75bdb19c7b1af5532978e934b5a6400304f0f0a47"
                 (digest (Files/readAllBytes p))) :zip-sha)
    (with-open [z (ZipFile. path)]
      (let [entry (.getEntry z "discovery24_generic_feasibility.edn")]
        (require! (and entry (= 98812 (.getSize entry))) :member-size)
        (with-open [input (.getInputStream z entry)]
          (let [s (String. (.readAllBytes input) StandardCharsets/US_ASCII)
                marker ":id :base-middle,"
                start (.indexOf s marker)]
            (require! (>= start 0) :marker)
            (let [tail (subs s start)
                  rank (second (re-find #":weaving-rank-1-based ([0-9]+)N" tail))
                  profile (second (re-find #":month-lengths \[([^\]]+)\]" tail))]
              (require! (= (str/join " " gate/canonical-profile) profile) :profile)
              (require! (= 6764 (count rank)) :rank-length)
              (require! (= gate/canonical-rank-sha
                           (digest (.getBytes rank StandardCharsets/US_ASCII))) :rank-sha)
              rank)))))))
(defn- refusal [f code dimension]
  (let [data (try (f) nil (catch clojure.lang.ExceptionInfo e (ex-data e)))]
    (require! (= code (:code data)) [:refusal code data])
    (when dimension (require! (= dimension (:dimension data)) [:dimension data]))))
(defn -main [& args]
  (require! (= 1 (count args)) :arguments)
  (let [rank (fixture (first args))
        frame (.getBytes (str "{\"profile\":[" (str/join "," gate/canonical-profile)
                             "],\"p\":2122,\"rank\":\"" rank "\"}") StandardCharsets/US_ASCII)
        ^bytes a (Arrays/copyOfRange frame 0 4096)
        ^bytes b (Arrays/copyOfRange frame 4096 6955)
        chunks [a b]
        caps {:scalar 4877235271424N :bit 39403835375643813315968N :payload 344031454N}
        invoke (fn [c p pos budget limits] (gate/pre-admit c p pos budget limits))
        run (fn [c limits] (invoke c gate/canonical-profile 2122N 13056276N limits))
        result (run chunks caps)]
    (require! (= 6955 (alength frame)) :frame-length)
    (require! (= rank (:rank-text result)) :rank-return)
    (require! (= false (:rank-decoded? result)) :no-rank-arithmetic)
    (require! (= (assoc caps :m 45N :n 4244N :p 2122N :B 6765N :W 22470N
                       :Q 95446N :chars 44652N) (:certificate result)) :certificate)
    (doseq [dimension [:scalar :bit :payload]]
      (refusal #(run chunks (update caps dimension dec)) :p2122-resource-bound dimension)
      (refusal #(run chunks (dissoc caps dimension)) :p2122-invalid-ceiling dimension))
    (refusal #(run chunks nil) :p2122-missing-ceilings nil)
    (doseq [c [[] [frame] [b a] [a b b]
               [(Arrays/copyOf a 4095) b] [a (Arrays/copyOf b 2860)]]]
      (refusal #(run c caps) :p2122-chunk-shape nil))
    (refusal #(invoke chunks (assoc gate/canonical-profile 0 116) 2122N 13056276N caps)
             :p2122-input-mismatch nil)
    (refusal #(invoke chunks gate/canonical-profile 2121N 13056276N caps)
             :p2122-input-mismatch nil)
    (refusal #(invoke chunks gate/canonical-profile 2122N 13056277N caps)
             :p2122-budget nil)
    ;; One-under is valid input here; billing refusal belongs to later prefix execution.
    (require! (= rank (:rank-text (invoke chunks gate/canonical-profile 2122N 13056275N caps)))
              :one-under-pre-admission)
    (doseq [j (range 2) i (range (alength ^bytes (nth chunks j)))]
      (let [^bytes copy (aclone ^bytes (nth chunks j))]
        (aset-byte copy i (unchecked-byte (bit-xor 1 (aget copy i))))
        (refusal #(run (assoc chunks j copy) caps) :p2122-frame-sha nil)))
    (println "PASS_RAW_PRE_ADMISSION_ONLY; byte mutations=6955; Native date/DP NOT RUN")))
