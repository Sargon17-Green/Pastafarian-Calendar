(ns pastafari.p2122-admission
  "Isolated canonical P2122 byte gate. Not connected to any date route."
  (:import [java.nio.charset StandardCharsets]
           [java.security MessageDigest]))

(def canonical-profile
  [115 108 119 109 106 81 115 114 117 120 98 52 81 97 121 97 115 96 107
   61 106 115 119 39 84 103 115 107 55 119 97 50 122 110 81 54 101 83
   88 40 25 77 98 122 105])
(def canonical-position 2122N)
(def canonical-group-cap 13056276N)
(def canonical-rank-sha
  "160ca5c4a8ee5d0ec29c583a0d7ab91a71d8be4b7dc4c139ebaae066596dcff3")
(def ^:private chunk-shas
  ["6002ae8480978ccab4e3299efc1e7c4a892c2f025624a019e3eef3b3f81639cd"
   "88c0eccd63688f35853718c13d4fbc90261db2033e1286379ed813e9deb25537"])
(def ^:private byte-array-class (Class/forName "[B"))

(defn- refuse! [code details]
  (throw (ex-info "Canonical P2122 pre-admission refused" (assoc details :code code))))

(defn- hex-digest [^MessageDigest digest]
  (apply str (map #(format "%02x" (bit-and 255 (int %))) (.digest digest))))

(defn- chunk-sha [^bytes chunk]
  (let [digest (MessageDigest/getInstance "SHA-256")]
    (.update digest chunk)
    (hex-digest digest)))

(defn- certificate []
  (let [m 45N n 4244N p canonical-position B 6765N W 22470N
        Q (+' 1N (*' (dec p) m))
        scalar (*' 256N (+' (*' Q (+' (*' (inc m) (inc n)) n m 1N))
                            (*' p (*' (inc m) (inc m))) n p 1N))
        chars (+' (*' 4N B) (*' 8N m) (*' 8N p) 256N)
        bit (+' (*' 16N (*' (inc W) (inc W)) scalar)
                (*' 32N chars (*' (inc W) (inc W))))
        payload (+' (*' W (+' (*' 3N (inc n)) (*' 4N m) p 128N))
                    (*' 8N chars) (*' 16N (inc W))
                    (*' 2N 2049N (+' m 3N) 13N))]
    {:m m :n n :p p :B B :W W :Q Q :scalar scalar :chars chars
     :bit bit :payload payload}))

(defn- check-ceilings! [cert ceilings]
  ;; No default, inherited or activated pilot limits.
  (when-not (map? ceilings) (refuse! :p2122-missing-ceilings {}))
  (doseq [dimension [:scalar :bit :payload]]
    (let [limit (get ceilings dimension)]
      (when-not (and (integer? limit) (pos? limit))
        (refuse! :p2122-invalid-ceiling {:dimension dimension}))
      (when (> (get cert dimension) limit)
        (refuse! :p2122-resource-bound
                 {:dimension dimension :limit limit :required (get cert dimension)})))))

(defn pre-admit
  "Checks exact canonical raw transport and mathematical ceilings only.
   No BigInt rank decoding, weaving, selector, date, or DP invocation.
   The immutable rank text is not a substitute for real production rank equality.
   Caller must separately prove whole-call resources before integration."
  [chunks profile position budget ceilings]
  (when-not (and (vector? profile) (= 45 (count profile))
                 (every? integer? profile) (= canonical-profile profile)
                 (integer? position) (= canonical-position position))
    (refuse! :p2122-input-mismatch {}))
  (when-not (and (integer? budget) (<= 1N budget canonical-group-cap))
    (refuse! :p2122-budget {}))
  (when-not (and (vector? chunks) (= 2 (count chunks))
                 (instance? byte-array-class (nth chunks 0))
                 (instance? byte-array-class (nth chunks 1))
                 (= 4096 (alength ^bytes (nth chunks 0)))
                 (= 2859 (alength ^bytes (nth chunks 1))))
    (refuse! :p2122-chunk-shape {}))
  ;; Private snapshots close the mutation window between digest and returned text.
  ;; The snapshots and rank buffer are separate bounded arrays, not a full frame.
  (let [^bytes a (aclone ^bytes (nth chunks 0))
        ^bytes b (aclone ^bytes (nth chunks 1))]
    (when-not (= chunk-shas [(chunk-sha a) (chunk-sha b)])
      (refuse! :p2122-frame-sha {}))
    ;; Header is exactly 189 bytes; rank occupies 3907+2857 bytes.
    ;; Exact chunk identities also bind the profile, punctuation and final quote/brace.
    (let [digest (MessageDigest/getInstance "SHA-256")]
      (.update digest a 189 3907)
      (.update digest b 0 2857)
      (when-not (= canonical-rank-sha (hex-digest digest))
        (refuse! :p2122-rank-sha {})))
    (let [cert (certificate)]
      (check-ceilings! cert ceilings)
      (let [rank-bytes (byte-array 6764)]
        (System/arraycopy a 189 rank-bytes 0 3907)
        (System/arraycopy b 0 rank-bytes 3907 2857)
        {:contract :canonical-p2122-v1
         :scope :raw-pre-admission-only
         :certificate cert
         :frame-bytes 6955 :chunk-sizes [4096 2859] :rank-digits 6764
         :rank-sha256 canonical-rank-sha
         :rank-text (String. rank-bytes StandardCharsets/US_ASCII)
         :rank-decoded? false}))))

