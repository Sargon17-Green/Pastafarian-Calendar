(ns pastafari.restledger-v3-prefix
  "Interne opt-in rekenkern; geen datumroute of publieke dispatcher."
  (:require [pastafari.maandweving :as weving]
            [pastafari.p2122-admission :as p2122])
  (:import [java.util LinkedHashMap HashMap ArrayList Collections Arrays]
           [java.nio.charset StandardCharsets]
           [java.security MessageDigest]
           [java.io ByteArrayInputStream SequenceInputStream PushbackInputStream]))

(def ^:private cache-limit 2048)
(def ^:private alternative-write-limit 5000000N)
(def ^:private alternative-scalar-limit 550000000000N)
(def ^:private alternative-bit-limit 65000000000000000000000N)
(def ^:private alternative-payload-limit 1000000000N)
(def ^:private alternative-admission-limits
  {:scalar alternative-scalar-limit :bit alternative-bit-limit :payload alternative-payload-limit})
(defn- admission-failure [certificate limits]
  (some (fn [key] (when (> (get certificate key) (get limits key)) key))
        [:scalar :bit :payload]))
(def ^:private alternative-wall-limit-nanos 90000000000)
(def ^:private alternative-heap-delta-limit-bytes (* 256 1024 1024))
(defn- used-heap-bytes []
  (let [runtime (Runtime/getRuntime)] (- (.totalMemory runtime) (.freeMemory runtime))))
(defn- integer-bit-length [value]
  ;; BigInteger.bitLength semantics for signed longs, without allocating a BigInteger.
  (if (instance? Long value)
    (max 1 (- 64 (Long/numberOfLeadingZeros
                  (if (neg? (long value)) (bit-not (long value)) (long value)))))
    (max 1 (.bitLength (biginteger value)))))
(defn- request-heap-collection! [] (System/gc))
(defn- watchdog-observe! [context watchdog]
  (let [now (System/nanoTime) used (used-heap-bytes)
        delta (- used (:baseline-heap-bytes watchdog))]
    (vswap! (:peak-heap-bytes context) max used)
    (when (.isInterrupted (Thread/currentThread))
      (throw (ex-info "Alternative C execution interrupted" {:code :alternative-c-interrupted})))
    (when (> now (:deadline-nanos watchdog))
      (throw (ex-info "Alternative C wall-clock watchdog exceeded"
                      {:code :alternative-c-time-watchdog :elapsed-nanos (- now (:start-nanos watchdog))
                       :heap-delta-bytes delta :heap-peak-used-bytes @(:peak-heap-bytes context)
                       :collection-requests @(:collection-requests context)
                       :dp-cell-writes @(:writes context)})))
    (when (> delta (:heap-delta-limit-bytes watchdog))
      (throw (ex-info "Alternative C heap-delta watchdog exceeded"
                      {:code :alternative-c-heap-watchdog :heap-delta-bytes delta
                       :heap-delta-limit-bytes (:heap-delta-limit-bytes watchdog)
                       :collection-requests @(:collection-requests context)
                       :heap-baseline-bytes (:baseline-heap-bytes watchdog)
                       :heap-peak-used-bytes @(:peak-heap-bytes context)
                       :dp-cell-writes @(:writes context)})))
    delta))
(defn- watchdog-check! [context]
  (when-let [watchdog (:watchdog context)]
    ;; Check and retain the raw sample before any collection. The hard cap,
    ;; baseline, and deadline are unchanged; collection time is not excluded.
    (let [delta (watchdog-observe! context watchdog)
          limit (:heap-delta-limit-bytes watchdog)
          high (quot (* 3 limit) 4)
          low (quot limit 2)
          armed? (:collection-armed? context)]
      (when (<= delta low) (vreset! armed? true))
      (when (and @armed? (>= delta high))
        (vreset! armed? false)
        (vswap! (:collection-requests context) inc)
        (request-heap-collection!)
        (when (<= (watchdog-observe! context watchdog) low)
          (vreset! armed? true)))))
  nil)
(defn- ledger-op! [context operation a b result]
  (when-let [ledger (:ledger context)]
    (let [a-bits (integer-bit-length a) b-bits (integer-bit-length b)
          cost (if (#{:mul :div :mod} operation) (*' a-bits b-bits) (+' (max a-bits b-bits) 1))
          arithmetic-count (vswap! (:primitive-count ledger) +' 1)
          bit-work (vswap! (:bit-work ledger) +' cost)
          controls @(:control-count ledger)
          total-primitives (+' arithmetic-count controls)
          total-bit-work (+' bit-work (*' 64 controls))
          result-bits (when (some? result) (integer-bit-length result))]
      (when (or (> a-bits (:word-bits ledger)) (> b-bits (:word-bits ledger)))
        (throw (ex-info "Alternative C operand exceeded W"
                        {:code :alternative-c-word-width :a-bits a-bits :b-bits b-bits
                         :limit (:word-bits ledger)})))
      (vswap! (:ops ledger) update operation +' 1)
      (vswap! (:max-word-bits ledger) max a-bits b-bits (or result-bits 1))
      (when (> total-primitives (:scalar-limit ledger))
        (throw (ex-info "Alternative C scalar primitive limit exceeded"
                        {:code :alternative-c-scalar-limit :observed total-primitives :limit (:scalar-limit ledger)})))
      (when (> total-bit-work (:bit-limit ledger))
        (throw (ex-info "Alternative C bit-work limit exceeded"
                        {:code :alternative-c-bit-limit :observed total-bit-work :limit (:bit-limit ledger)})))
      (when (and result-bits (> result-bits (:word-bits ledger)))
        (throw (ex-info "Alternative C result exceeded W"
                        {:code :alternative-c-word-width :observed result-bits :limit (:word-bits ledger)})))
      (when (zero? (mod total-primitives 256)) (watchdog-check! context))))
  result)
(defn- control-op! [context]
  (when-let [ledger (:ledger context)]
    (let [controls (vswap! (:control-count ledger) inc)]
      (when (zero? (mod controls 256))
        (let [total-primitives (+' @(:primitive-count ledger) controls)
              total-bit-work (+' @(:bit-work ledger) (*' 64 controls))]
          (when (> total-primitives (:scalar-limit ledger))
            (throw (ex-info "Alternative C scalar primitive limit exceeded"
                            {:code :alternative-c-scalar-limit :observed total-primitives :limit (:scalar-limit ledger)})))
          (when (> total-bit-work (:bit-limit ledger))
            (throw (ex-info "Alternative C bit-work limit exceeded"
                            {:code :alternative-c-bit-limit :observed total-bit-work :limit (:bit-limit ledger)})))
          (watchdog-check! context)))))
  nil)
(defn- alt-add [context a b] (ledger-op! context :add a b (+' a b)))
(defn- alt-sub [context a b]
  (when (< a b) (throw (ex-info "Alternative C negative subtraction"
                                {:code :alternative-c-negative-subtraction :a a :b b})))
  (ledger-op! context :sub a b (-' a b)))
(defn- alt-mul [context a b] (ledger-op! context :mul a b (*' a b)))
(defn- alt-div-exact [context a b]
  (when (zero? b) (throw (ex-info "Alternative C division by zero" {:code :alternative-c-division-by-zero})))
  (let [^objects qr (.divideAndRemainder (biginteger a) (biginteger b))
        remainder (bigint (aget qr 1))]
    ;; Both logical operations remain charged, even though the JVM shares division work.
    (ledger-op! context :mod a b remainder)
    (when-not (zero? remainder)
      (throw (ex-info "Alternative C expected exact integer division"
                      {:code :alternative-c-inexact-division :a a :b b :remainder remainder})))
    (ledger-op! context :div a b (bigint (aget qr 0)))))
(defn- alt-gt? [context a b] (ledger-op! context :compare a b nil) (> a b))
(defn- new-arithmetic-ledger
  ;; Preserve the original one-argument private test seam with historical
  ;; default limits; versioned callers pass their explicit contract limits.
  ([certificate]
   (new-arithmetic-ledger certificate alternative-admission-limits))
  ([certificate limits]
   ;; Exact promoting arithmetic (+' and *') avoids mandatory BigInt allocation
   ;; for counters that still fit in a long; overflow promotes rather than wraps.
   {:ops (volatile! {:add 0 :sub 0 :mul 0 :div 0 :mod 0 :compare 0})
    :primitive-count (volatile! 0) :control-count (volatile! 0)
    :bit-work (volatile! 0) :max-word-bits (volatile! 1)
    :word-bits (:W certificate) :scalar-limit (:scalar limits)
    :bit-limit (:bit limits) :payload-limit (:payload limits)
    :live-payload-upper-bound-bits (:payload certificate)}))
(defn- ceil-log2 [value]
  (loop [power 1N bits 0N] (if (>= power value) bits (recur (*' power 2N) (inc bits)))))
(defn- alternative-admission-certificate [profile position]
  (let [m (bigint (count profile)) n (reduce +' 0N profile) p (bigint position)
        B (+' (*' 2N n (ceil-log2 (inc m))) (*' 2N (ceil-log2 (inc n))) 8N)
        W (+' (*' 2N B) 2N) Q (+' 1N (*' (dec p) m))
        scalar (*' 256N (+' (*' Q (+' (*' (inc m) (inc n)) n m 1N))
                            (*' p (*' (inc m) (inc m))) n p 1N))
        chars (+' (*' 4N B) (*' 8N m) (*' 8N p) 256N)
        bit (+' (*' 16N (*' (inc W) (inc W)) scalar)
                (*' 32N chars (*' (inc W) (inc W))))
        payload (+' (*' W (+' (*' 3N (inc n)) (*' 4N m) p 128N))
                    (*' 8N chars) (*' 16N (inc W)))]
    {:m m :n n :p p :B B :W W :Q Q :scalar scalar :chars chars :bit bit :payload payload}))
(defn- new-lru-cache []
  (LinkedHashMap. 16 (float 0.75) true))

(defn- cache-put! [^LinkedHashMap cache key value]
  (.put cache key value)
  (when (> (.size cache) cache-limit)
    (let [iterator (.iterator (.keySet cache))]
      (.next iterator)
      (.remove iterator)))
  value)

(defn- new-context
  ([] (new-context {}))
  ([{:keys [ledger watchdog]}]
   {:suffix-cache (new-lru-cache) :tail-cache (new-lru-cache)
    :p2122-binomial-weight-cache (HashMap.)
    :writes (volatile! 0) :ledger ledger :ledger-holder (volatile! ledger) :watchdog watchdog
    :collection-armed? (volatile! true) :collection-requests (volatile! 0)
    :peak-heap-bytes (volatile! (or (:baseline-heap-bytes watchdog) (used-heap-bytes)))}))

(defn- binomial
  ([n k] (binomial nil n k))
  ([context n k]
   (if (zero? k)
     1N
     (let [offset (alt-sub context n k)]
       (loop [i 1 acc 1N]
         (if (> i k) acc
             (recur (inc i) (alt-div-exact context
                                          (alt-mul context acc (alt-add context offset i)) i))))))))

(defn- binomial-product-exact [context n k]
  ;; p3332 only: C(n,k) = product(n-k+i)/product(i), i=1..k.
  ;; n <= 3700, k <= 122 in the admitted canonical profile, so each
  ;; product has at most 1464 bits, far below W=88866. No new cache.
  ;; Charge every actual add/multiply and both logical division operations.
  (if (zero? k)
    1N
    (let [offset (alt-sub context n k)]
      (loop [i 1 numerator 1N denominator 1N]
        (if (> i k)
          (alt-div-exact context numerator denominator)
          (recur (inc i)
                 (alt-mul context numerator (alt-add context offset i))
                 (alt-mul context denominator i)))))))

(defn- binomial-product-cached-exact [context n k]
  ;; Canonical P3332 and P2122 contracts use this exact product form.
  ;; P2122 has n<=4243 and k<=121; its numerator product is <1456 bits,
  ;; well below W=22470. P3332 remains within its separately admitted W.
  ;; Reuse the bounded suffix LRU for contract-tagged k! values; no new
  ;; cache capacity. All arithmetic is ledgered, including each cache lookup.
  (if (zero? k)
    1N
    (let [^LinkedHashMap cache (:suffix-cache context)
          key [(:budget-contract context) :binomial-factorial k]
          _ (control-op! context)
          cached (.get cache key)
          denominator (if (some? cached)
                        cached
                        (cache-put! cache key
                                    (loop [i 1 acc 1N]
                                      (if (> i k) acc
                                          (recur (inc i) (alt-mul context acc i))))))
          offset (alt-sub context n k)
          numerator (loop [i 1 acc 1N]
                      (if (> i k) acc
                          (recur (inc i)
                                 (alt-mul context acc (alt-add context offset i)))))]
      (alt-div-exact context numerator denominator))))


(defn- p2122-binomial-weights [context k max-t]
  ;; Cache C(t+k-2,k-2) for each unopened-month length. The sequence is
  ;; extended lazily per call context; each exact arithmetic step is ledgered
  ;; once, rather than recomputed for every suffix state.
  (let [max-t (int max-t)
        ^HashMap cache (:p2122-binomial-weight-cache context)
        ^objects cached (.get cache k)
        current-max (if (some? cached) (dec (alength cached)) -1)]
    (if (>= current-max max-t)
      cached
      (let [^objects values (object-array (inc max-t))
            _ (when cached
                (System/arraycopy cached 0 values 0 (alength cached)))
            start (if cached (alength cached) 1)]
        (when-not cached (aset values 0 1N))
        (loop [t start]
          (when (<= t max-t)
            (aset values t
                  (alt-div-exact context
                                 (alt-mul context (aget values (dec t))
                                          (+ t k -2))
                                 t))
            (recur (inc t))))
        (.put cache k values)
        values))))

(defn- tail-factor-inplace [active-days unopened-counts first-constrained? context]
  (watchdog-check! context)
  (let [^LinkedHashMap cache (:tail-cache context)
        key [(int active-days) (vec unopened-counts) (boolean first-constrained?)]]
    (if (.containsKey cache key)
      (.get cache key)
      (let [answer
            (if (empty? unopened-counts)
              1N
              (loop [n (int active-days)
                     future (seq unopened-counts)
                     dp nil
                     total 1N
                     step 0]
                (if (nil? future)
                  total
                  (let [k (int (first future))
                        constrained? (or first-constrained? (pos? step))
                        old-length (if (nil? dp) 0 (alength ^objects dp))
                        new-length (+ n k 1)
                        next-dp
                        (if (nil? dp)
                          (object-array (repeat new-length 0N))
                          (let [array (object-array new-length)]
                            (System/arraycopy dp 0 array 0 old-length)
                            (doseq [index (range old-length new-length)]
                              (aset array index 0N))
                            array))
                        new-total
                        (loop [a n weight 1N prefix total subtotal 0N]
                          (if (neg? a)
                            subtotal
                            (let [t (- n a)
                                  next-weight
                                  (if (and (>= k 2) (pos? t))
                                    (alt-div-exact context (alt-mul context weight (+ t k -2)) t)
                                    weight)
                                  ways (if (>= k 2)
                                         next-weight
                                         (if (zero? t) 1N 0N))
                                  old (when-not (nil? dp)
                                        (aget ^objects next-dp a))
                                  factor
                                  (if (nil? dp)
                                    (if constrained?
                                      (if (pos? a) 1N 0N)
                                      total)
                                    (if constrained? prefix total))
                                  value (alt-mul context factor ways)
                                  _ (aset ^objects next-dp (inc a) value)
                                  cell-control (control-op! context)
                                  next-prefix
                                  (if (and (some? dp) constrained?)
                                    (alt-sub context prefix old)
                                    prefix)]
                              (recur (dec a) next-weight next-prefix
                                     (alt-add context subtotal value)))))]
                    (when-not (nil? dp)
                      (aset ^objects next-dp 0 0N))
                    (let [next-writes (+ @(:writes context) (inc n))]
                      (let [write-limit (get-in context [:resource-limits :write] alternative-write-limit)]
                        (when (> next-writes write-limit)
                          (throw (ex-info "alternative DP cell-write budget exceeded"
                                          {:code :alternative-dp-cell-write-budget-exceeded
                                           :writes next-writes :limit write-limit}))))
                      (vreset! (:writes context) next-writes)
                      (when (zero? (mod next-writes 256N)) (watchdog-check! context)))
                    (recur (+ n k) (next future) next-dp new-total (inc step))))))]
        (cache-put! cache key answer)))))


(defn- tail-factor-p2122-inplace [active-days unopened-counts first-constrained? context]
  ;; P2122-only suffix DP. The DP array is updated in descending a order:
  ;; each old cell is read before the next iteration overwrites that index.
  ;; One bounded array is reused across the future-month stages, avoiding
  ;; repeated full-array copies while preserving the exact recurrence.
  (watchdog-check! context)
  (let [^LinkedHashMap cache (:tail-cache context)
        future-counts (vec unopened-counts)
        key [(int active-days) future-counts (boolean first-constrained?)]]
    (if (.containsKey cache key)
      (.get cache key)
      (let [answer
            (if (empty? future-counts)
              1N
              (let [max-n (+ (int active-days) (reduce + 0 (map int future-counts)))
                    ^objects dp (object-array (inc max-n))
                    _ (Arrays/fill dp 0N)]
                (loop [n (int active-days)
                       future (seq future-counts)
                       total 1N
                       step 0]
                  (if (nil? future)
                    total
                    (let [k (int (first future))
                          constrained? (or first-constrained? (pos? step))
                          ^objects weights (when (>= k 2)
                                             (p2122-binomial-weights context k max-n))
                          new-total
                          (loop [a n prefix total subtotal 0N]
                            (if (neg? a)
                              subtotal
                              (let [t (- n a)
                                    ways (if (>= k 2)
                                           (aget weights t)
                                           (if (zero? t) 1N 0N))
                                    old (when (pos? step) (aget dp a))
                                    factor (if (zero? step)
                                             (if constrained?
                                               (if (pos? a) 1N 0N)
                                               total)
                                             (if constrained? prefix total))
                                    value (alt-mul context factor ways)
                                    _ (aset dp (inc a) value)
                                    _ (control-op! context)
                                    next-prefix (if (and (pos? step) constrained?)
                                                  (alt-sub context prefix old)
                                                  prefix)]
                                (recur (dec a) next-prefix
                                       (alt-add context subtotal value)))))]
                      (aset dp 0 0N)
                      (let [next-writes (+ @(:writes context) (inc n))
                            write-limit (get-in context [:resource-limits :write]
                                                alternative-write-limit)]
                        (when (> next-writes write-limit)
                          (throw (ex-info "alternative DP cell-write budget exceeded"
                                          {:code :alternative-dp-cell-write-budget-exceeded
                                           :writes next-writes :limit write-limit})))
                        (vreset! (:writes context) next-writes)
                        (when (zero? (mod next-writes 256N))
                          (watchdog-check! context)))
                      (recur (+ n k) (next future) new-total (inc step)))))))]
        (cache-put! cache key answer)))))

(defn- suffix-count-inplace [state context]
  (watchdog-check! context)
  (let [^LinkedHashMap cache (:suffix-cache context)]
    (if (.containsKey cache state)
      (.get cache state)
      (let [[counts opened closed] state
            month-count (count counts)]
        (when-not (and (integer? closed)
                       (integer? opened)
                       (<= 0 closed opened month-count))
          (throw (ex-info "invalid insertion-state grammar indices"
                          {:state state})))
        (when (some #(not (zero? %)) (subvec counts 0 closed))
          (throw (ex-info "closed month still has remaining days" {:state state})))
        (when (some #(not (pos? %)) (subvec counts closed))
          (throw (ex-info "live month has no remaining days" {:state state})))
        (let [contract (:budget-contract context)
              answer
              (cond
                (= closed month-count)
                1N

                (= opened closed)
                (if (= :canonical-p2122-v1 contract)
                  (tail-factor-p2122-inplace (nth counts closed)
                                             (subvec counts (inc closed))
                                             true
                                             context)
                  (tail-factor-inplace (nth counts closed)
                                       (subvec counts (inc closed))
                                       true
                                       context))

                :else
                (let [[active-days base]
                      (loop [index (inc closed)
                             active-days (nth counts closed)
                             base 1N]
                        (if (>= index opened)
                          [active-days base]
                          (let [amount (nth counts index)
                                next-active (alt-add context active-days amount)
                                next-base (alt-mul context base
                                              (case contract
                                                :canonical-p3332-v1
                                                (binomial-product-cached-exact context (dec next-active)
                                                                               (dec amount))
                                                :canonical-p2122-v1
                                                (binomial-product-cached-exact context (dec next-active)
                                                                               (dec amount))
                                                (binomial context (dec next-active)
                                                          (dec amount))))]
                            (recur (inc index) next-active next-base))))]
                  (alt-mul context base
                           (if (= :canonical-p2122-v1 contract)
                             (tail-factor-p2122-inplace active-days (subvec counts opened) false context)
                             (tail-factor-inplace active-days (subvec counts opened) false context)))))]
          (cache-put! cache state answer))))))

(defn- legal-moves [state]
  (let [[counts opened closed] state
        month-count (count counts)]
    (vec
     (for [index (range (min month-count (inc opened)))
           :let [before (nth counts index)]
           :when (and (pos? before)
                      (or (not= before 1) (= index closed)))]
       [(inc index)
        [(assoc counts index (dec before))
         (max opened (inc index))
         (+ closed (if (= before 1) 1 0))]]))))


(defn- weigering [code details]
  (throw (ex-info "Alternatieve prefix geweigerd." (assoc details :code code))))

(def ^:private p520-v2-profile
  [103 119 108 107 112 95 116 113 117 70 85 120 111 122 110 75 116 107 121 122 100 93 119 106 80 114 123 117 113 114 117 102 122])
(def ^:private p520-v2-rank-sha
  "a5ee76ac92a58289a3c518c7939ff0e50846db4260718778552b34e7f942fcd4")
(def ^:private p3332-v1-profile
  [120 35 26 28 117 97 81 20 120 90 123 100 122 57 87 82 123 122 75 59 119
   110 104 103 82 121 87 83 94 104 48 116 28 107 112 90 111 66 119 91 121])
(def ^:private p3332-v1-rank-sha
  "cbae80b00460b3032e1ecb803ed6310750fded100208a6440977cd802c51c819")
(def ^:private p3332-v1-admission-limits
  {:scalar 5600000000000N
   :bit 820000000000000000000000N
   :payload 1550000000N
   :write 11000000N
   :wall-limit-nanos 180000000000
   :heap-delta-limit-bytes (* 256 1024 1024)})
;; P2122 v1: independent numeric certificate; 11M writes is 10.9% above
;; the independently measured 9,918,997. The 300s wall cap is 30.5% above
;; the 229.8s planning estimate; heap delta remains capped at 256 MiB.
(def ^:private p2122-v1-admission-limits
  {:scalar 4877235271424N
   :bit 39403835375643813315968N
   :payload 344031454N
   :write 11000000N
   :wall-limit-nanos 300000000000
   :heap-delta-limit-bytes (* 256 1024 1024)})
(defn- limits-for-contract [contract]
  (case contract
    :canonical-p3332-v1 p3332-v1-admission-limits
    :canonical-p2122-v1 p2122-v1-admission-limits
    (assoc alternative-admission-limits
           :write alternative-write-limit
           :wall-limit-nanos alternative-wall-limit-nanos
           :heap-delta-limit-bytes alternative-heap-delta-limit-bytes)))
(defn ^:no-doc group-budget-limit [context]
  (case (:budget-contract context)
    :canonical-p520-restledger-v3 5000000N
    :canonical-p520-v2 5218257N
    :canonical-p3332-v1 8579804N
    :canonical-p2122-v1 13056276N
    5000000N))
(defn- rank-sha256 [ordinal]
  (apply str (map #(format "%02x" (bit-and 255 (int %)))
                  (.digest (MessageDigest/getInstance "SHA-256")
                           (.getBytes (str ordinal) StandardCharsets/US_ASCII)))))
(defn- check-versioned-input! [context profile ordinal position]
  (case (:budget-contract context)
    :canonical-p520-restledger-v3
    (when-not (and (= position 520N) (= profile p520-v2-profile)
                   (integer? ordinal) (pos? ordinal)
                   (<= (.bitLength (biginteger ordinal)) 17568)
                   (= p520-v2-rank-sha (rank-sha256 ordinal)))
      (weigering :restledger-v3-input-mismatch {}))
    :canonical-p520-v2
    (when-not (and (= position 520N) (= profile p520-v2-profile)
                   (integer? ordinal) (pos? ordinal)
                   (<= (.bitLength (biginteger ordinal)) 17568)
                   (= p520-v2-rank-sha (rank-sha256 ordinal)))
      (weigering :alternative-p520-v2-input-mismatch {}))
    :canonical-p3332-v1
    (when-not (and (= position 3332N) (= profile p3332-v1-profile)
                   (integer? ordinal) (pos? ordinal)
                   (<= (.bitLength (biginteger ordinal)) 18946)
                   (= p3332-v1-rank-sha (rank-sha256 ordinal)))
      (weigering :alternative-p3332-v1-input-mismatch {}))
    :canonical-p2122-v1
    (when-not (and (= position p2122/canonical-position)
                   (= profile p2122/canonical-profile)
                   (integer? ordinal) (pos? ordinal)
                   (<= (.bitLength (biginteger ordinal)) 22470)
                   (= p2122/canonical-rank-sha (rank-sha256 ordinal)))
      (weigering :alternative-p2122-v1-input-mismatch {}))
    nil))

(defn- betaal-groep! [context counts opened group budget billed position]
  (watchdog-check! context)
  (let [unopened (- (count counts) opened (if (= group :NEW) 1 0))
        remaining (reduce (fn [a b] (alt-add context a b)) 0N counts)
        charge (alt-add context 1N (alt-mul context unopened remaining))
        proposed (alt-add context billed charge)]
    (when (alt-gt? context proposed budget)
      (weigering :bounded-prefix-budget-unproven
                 {:group group :prefix-length position
                  :billed-before billed :required-next proposed :next-charge charge
                  :budget budget}))
    proposed))

(defn- selecteer-blok [context candidates ordinal]
  (loop [remaining (seq candidates) rank ordinal]
    (if-not remaining
      {:rank rank}
      (let [[month state] (first remaining)
            block (suffix-count-inplace state context)]
        (control-op! context)
        (if (alt-gt? context rank block)
          (recur (next remaining) (alt-sub context rank block))
          {:month month :state state :rank rank})))))

(defn- interne-prefix [profile ordinal position budget context]
  (let [root [profile 0 0]
        [first-month first-state] (first (legal-moves root))]
    (when-not (= 1 first-month)
      (weigering :bounded-prefix-invalid-count {}))
    (loop [state first-state rank ordinal prefix [1N] billed 0N]
      (watchdog-check! context)
      (if (= (count prefix) position)
        {:month-prefix prefix :month-id (peek prefix)
         :day-in-month (bigint (count (filter #(= (peek prefix) %) prefix)))
         :prefix-position (bigint position) :prefix-cell-upper-bound billed
         :date-proof-scope :bounded-prefix-only :month-weaving-computed? false}
        (let [[counts opened _] state
              moves (legal-moves state)
              active (filterv #(<= (first %) opened) moves)
              new (filterv #(= (first %) (inc opened)) moves)
              active-bill (if (seq active)
                            (betaal-groep! context counts opened :ACTIVE budget billed (count prefix))
                            billed)
              active-result (selecteer-blok context active rank)
              [choice final-bill]
              (if (:month active-result)
                [active-result active-bill]
                (if (seq new)
                  (let [new-bill (betaal-groep! context counts opened :NEW budget active-bill (count prefix))]
                    [(selecteer-blok context new (:rank active-result)) new-bill])
                  (weigering :bounded-prefix-invalid-count {})))]
          (when-not (:month choice)
            (weigering :bounded-prefix-invalid-count {}))
          (recur (:state choice) (:rank choice)
                 (conj prefix (bigint (:month choice))) final-bill))))))

;; Besluit A: alleen een aparte versie, zonder wijziging van de oude boeking.
(defn- betaal-restblok! [context budget billed position]
  (watchdog-check! context)
  (let [proposed (alt-add context billed 1N)]
    (when (alt-gt? context proposed budget)
      (weigering :bounded-prefix-budget-unproven
                 {:group :NEW :prefix-length position :billed-before billed
                  :required-next proposed :next-charge 1N :budget budget}))
    proposed))

(defn- selecteer-actieve-rest [context candidates ordinal parent-total]
  (loop [remaining (seq candidates) rank ordinal residual parent-total]
    (if-not remaining
      {:rank rank :residual residual}
      (let [[month state] (first remaining)
            block (suffix-count-inplace state context)]
        (control-op! context)
        (when (or (not (pos? block)) (alt-gt? context block residual))
          (weigering :restledger-v3-invalid-block {}))
        (if (alt-gt? context rank block)
          (recur (next remaining) (alt-sub context rank block)
                 (alt-sub context residual block))
          {:month month :state state :rank rank :total block})))))

(defn- leid-restblok-af [context new rank residual]
  (watchdog-check! context)
  (control-op! context)
  (when-not (and (= 1 (count new)) (pos? residual) (pos? rank)
                 (not (alt-gt? context rank residual)))
    (weigering :restledger-v3-invalid-remainder {}))
  (let [[month state] (first new)]
    {:month month :state state :rank rank :total residual}))

(defn- interne-restprefix [profile ordinal position budget context root-total]
  (let [root [profile 0 0]
        first-moves (legal-moves root)
        [first-month first-state] (first first-moves)]
    (when-not (and (= 1 (count first-moves)) (= 1 first-month)
                   (pos? root-total) (<= 1N ordinal root-total))
      (weigering :bounded-prefix-invalid-count {}))
    (loop [state first-state rank ordinal parent-total root-total
           prefix [1N] billed 0N active-groups 0 new-groups 0]
      (watchdog-check! context)
      (when (or (not (pos? rank)) (alt-gt? context rank parent-total))
        (weigering :restledger-v3-invalid-remainder {}))
      (if (= (count prefix) position)
        {:month-prefix prefix :month-id (peek prefix)
         :day-in-month (bigint (count (filter #(= (peek prefix) %) prefix)))
         :prefix-position (bigint position) :prefix-cell-upper-bound billed
         :date-proof-scope :bounded-prefix-only :month-weaving-computed? false
         :restledger {:active-groups active-groups :new-groups new-groups
                      :root-total root-total :block-total parent-total :rest-rank rank}}
        (let [[counts opened _] state
              moves (legal-moves state)
              active (filterv #(<= (first %) opened) moves)
              new (filterv #(= (first %) (inc opened)) moves)
              _ (when-not (= (count moves) (+ (count active) (count new)))
                  (weigering :restledger-v3-invalid-moves {}))
              active-bill (if (seq active)
                            (betaal-groep! context counts opened :ACTIVE budget billed (count prefix))
                            billed)
              active-result (selecteer-actieve-rest context active rank parent-total)
              new? (nil? (:month active-result))
              [choice final-bill]
              (if-not new?
                [active-result active-bill]
                (let [new-bill (betaal-restblok! context budget active-bill (count prefix))]
                  [(leid-restblok-af context new (:rank active-result)
                                     (:residual active-result)) new-bill]))]
          (recur (:state choice) (:rank choice) (:total choice)
                 (conj prefix (bigint (:month choice))) final-bill
                 (+ active-groups (if (seq active) 1 0))
                 (+ new-groups (if new? 1 0))))))))

(defn- alternative-scope? [context profile days position]
  (case (:budget-contract context)
    :canonical-p3332-v1
    (and (= 41 (count profile)) (= 3700N days) (= 3332N position))
    :canonical-p2122-v1
    (and (= 45 (count profile)) (= 4244N days) (= 2122N position))
    (and (<= (count profile) 33) (<= days 3569N) (<= position 520N))))

;; Keep this helper at namespace top level: both public prefix routes call its Var directly.
(defn- prefix-kern-in-context
  "Interne, getypeerde opt-in kern. Transport en echte datumadapter volgen apart.
   Geen automatische terugval. Legacy validatie en groepskosten blijven behouden."
  [profile ordinal position budget preliminary]
  (let [start (get-in preliminary [:watchdog :start-nanos])
        baseline (get-in preliminary [:watchdog :baseline-heap-bytes])
        limits (or (:resource-limits preliminary)
                   (limits-for-contract (:budget-contract preliminary)))]
    (when-not (and (vector? profile) (<= 2 (count profile) 47)
                   (every? #(and (integer? %) (<= 4N % 123N)) profile))
      (weigering :invalid-prefix-profile {}))
    (let [days (reduce +' 0N profile)]
      (when-not (and (integer? position) (<= 1N position) (< position days))
        (weigering :invalid-prefix-position {}))
      (when-not (and (integer? budget) (<= 1N budget (group-budget-limit preliminary)))
        (weigering :invalid-weaving-budget {}))
      (check-versioned-input! preliminary profile ordinal position)
      (watchdog-check! preliminary)
      (let [total (weving/aantal-wevingen-groot profile)]
        (watchdog-check! preliminary)
        (when-not (and (integer? ordinal) (<= 1N ordinal total))
          (weigering :invalid-weaving-rank {}))
        (when-not (alternative-scope? preliminary profile days position)
          (weigering :alternative-c-scope {}))
        (let [certificate (if (= :canonical-p2122-v1 (:budget-contract preliminary))
                            (or (get-in preliminary [:p2122-admission :certificate])
                                (weigering :p2122-pre-admission-missing {}))
                            (alternative-admission-certificate profile position))]
          (when-let [dimension (admission-failure certificate limits)]
            (weigering :alternative-c-resource-bound
                       {:certificate certificate :dimension dimension
                        :limit (get limits dimension)}))
          (when (> (integer-bit-length ordinal) (:W certificate))
            (weigering :alternative-c-word-width {}))
          (let [ledger (or (:ledger preliminary) (new-arithmetic-ledger certificate limits))
                _ (when-let [holder (:ledger-holder preliminary)] (vreset! holder ledger))
                context (assoc preliminary :ledger ledger :resource-limits limits)
                result (if (= :canonical-p520-restledger-v3 (:budget-contract context))
                         (interne-restprefix (mapv int profile) ordinal position budget context total)
                         (interne-prefix (mapv int profile) ordinal position budget context))
                scalar (+' @(:primitive-count ledger) @(:control-count ledger))
                bit-work (+' @(:bit-work ledger) (*' 64 @(:control-count ledger)))]
            (when (> scalar (:scalar limits))
              (weigering :alternative-c-scalar-limit {:observed scalar :limit (:scalar limits)}))
            (when (> bit-work (:bit limits))
              (weigering :alternative-c-bit-limit {:observed bit-work :limit (:bit limits)}))
            (watchdog-check! context)
            (assoc result :alternative-c
                   {:certificate certificate :scalar-primitives scalar :bit-work bit-work
                    :dp-cell-writes @(:writes context)
                    :dp-cell-write-limit (:write limits)
                    :scalar-limit (:scalar limits) :bit-limit (:bit limits)
                    :payload-limit (:payload limits)
                    :wall-limit-nanos (:wall-limit-nanos limits)
                    :heap-delta-limit-bytes (:heap-delta-limit-bytes limits)
                    :max-word-bits @(:max-word-bits ledger)
                    :heap-baseline-bytes baseline
                    :heap-peak-used-bytes @(:peak-heap-bytes context)
                    :heap-delta-bytes (- @(:peak-heap-bytes context) baseline)
                    :collection-requests @(:collection-requests context)
                    :elapsed-nanos (- (System/nanoTime) start)})))))))
(defn- whole-call-context
  ([] (whole-call-context nil))
  ([contract]
   (let [start (System/nanoTime)
         baseline (used-heap-bytes)
         limits (limits-for-contract contract)]
     (assoc
      (new-context {:watchdog {:start-nanos start
                               :deadline-nanos (+ start (:wall-limit-nanos limits))
                               :baseline-heap-bytes baseline
                               :heap-delta-limit-bytes (:heap-delta-limit-bytes limits)}})
      :budget-contract contract))))

(defn ^:no-doc begin-call-context
  ([] (whole-call-context))
  ([contract] (whole-call-context contract)))
(defn ^:no-doc check-call! [context] (watchdog-check! context))
(defn ^:no-doc call-telemetry [context]
  (let [watchdog (:watchdog context)
        limits (or (:resource-limits context) (limits-for-contract (:budget-contract context)))
        ledger (or (:ledger context) (when-let [holder (:ledger-holder context)] @holder))
        baseline (:baseline-heap-bytes watchdog)
        peak @(:peak-heap-bytes context)
        controls (if ledger @(:control-count ledger) 0N)
        primitives (if ledger @(:primitive-count ledger) 0N)
        bit-work (if ledger @(:bit-work ledger) 0N)]
    {:elapsed-nanos (- (System/nanoTime) (:start-nanos watchdog))
     :wall-limit-nanos (:wall-limit-nanos limits)
     :heap-baseline-bytes baseline :heap-peak-used-bytes peak
     :heap-delta-bytes (- peak baseline)
     :heap-delta-limit-bytes (:heap-delta-limit-bytes limits)
     :collection-requests @(:collection-requests context)
     :dp-cell-writes @(:writes context) :dp-cell-write-limit (:write limits)
     :scalar-primitives (+' primitives controls) :scalar-limit (:scalar limits)
     :bit-work (+' bit-work (*' 64N controls)) :bit-limit (:bit limits)
     :payload-limit (:payload limits)
     :word-bits (if ledger (:word-bits ledger) 0N)
     :max-word-bits (if ledger @(:max-word-bits ledger) 0N)
     :arithmetic-ops (if ledger @(:ops ledger) {})
     :live-payload-upper-bound-bits (when ledger (:live-payload-upper-bound-bits ledger))}))

(defn prefix-kern
  "Behoud de getypeerde interne opt-in route en haar validatie."
  [profile ordinal position budget]
  (prefix-kern-in-context profile ordinal position budget (whole-call-context)))

(def ^:private alternative-frame-limit-bytes 176120)
(def ^:private alternative-chunk-limit-bytes 4096)
(defn- parser-fail! [code details]
  (throw (ex-info (str "Alternative C streaming parser refused: " (name code))
                  (assoc details :code code))))
(defn- expect-literal! [^PushbackInputStream input literal]
  (doseq [expected-byte (.getBytes literal StandardCharsets/US_ASCII)]
    (let [actual (.read input) expected (bit-and (int expected-byte) 255)]
      (when-not (= actual expected)
        (parser-fail! (if (= actual -1) :truncated :grammar)
                      {:expected expected :actual actual :literal literal}))))
  nil)
(defn- read-number-until! [^PushbackInputStream input delimiters max-digits]
  (loop [digits 0 value 0]
    (let [byte-value (.read input)]
      (cond
        (= byte-value -1) (parser-fail! :truncated {:field :number})
        (<= 48 byte-value 57)
        (do (when (and (zero? digits) (= byte-value 48))
              (parser-fail! :leading-zero {:field :number}))
            (when (>= digits max-digits)
              (parser-fail! :number-width {:field :number :max-digits max-digits}))
            (recur (inc digits) (+ (* value 10) (- byte-value 48))))
        (contains? delimiters byte-value)
        (if (zero? digits) (parser-fail! :empty-number {:field :number})
            {:value value :delimiter byte-value})
        :else (parser-fail! :grammar {:field :number :byte byte-value})))))
(defn- frame-scope-limits [context]
  (case (:budget-contract context)
    :canonical-p3332-v1
    {:max-months 41 :max-days 3700 :max-position 3332 :position-digits 4}
    :canonical-p2122-v1
    {:max-months 45 :max-days 4244 :max-position 2122 :position-digits 4}
    {:max-months 33 :max-days 3569 :max-position 520 :position-digits 3}))

(defn- parse-streamed-frame [chunks context]
  ;; Internal caller supplies a finite vector; no unbounded seq realization.
  (when-not (and (vector? chunks) (<= 1 (count chunks) alternative-frame-limit-bytes))
    (parser-fail! :chunk-size {}))
  (let [chunk-count (count chunks)
        {:keys [max-months max-days max-position position-digits]} (frame-scope-limits context)]
    (when (or (empty? chunks)
              (some (fn [chunk]
                      (or (not (instance? (Class/forName "[B") chunk))
                          (zero? (alength ^bytes chunk))
                          (> (alength ^bytes chunk) alternative-chunk-limit-bytes))) chunks))
      (parser-fail! :chunk-size {:chunk-count chunk-count}))
    (let [frame-bytes (reduce (fn [total chunk]
                                 (let [n (+ total (alength ^bytes chunk))]
                                   (when (> n alternative-frame-limit-bytes)
                                     (parser-fail! :frame-size {:frame-bytes n}))
                                   (watchdog-check! context)
                                   n)) 0 chunks)]
      (when (> frame-bytes alternative-frame-limit-bytes)
        (parser-fail! :frame-size {:frame-bytes frame-bytes}))
      (let [streams (ArrayList.)]
        (doseq [chunk chunks] (watchdog-check! context) (.add streams (ByteArrayInputStream. ^bytes chunk)))
        (with-open [input (PushbackInputStream. (SequenceInputStream. (Collections/enumeration streams)) 1)]
          (expect-literal! input "{\"profile\":[")
          (let [profile
                (loop [values [] total 0]
                  (let [{value :value delimiter :delimiter} (read-number-until! input #{44 93} 3)]
                    (when (or (< value 4) (> value 123) (>= (count values) max-months) (> (+ total value) max-days))
                      (parser-fail! :profile-scope {:value value :count (count values) :total (+ total value)}))
                    (let [next-values (conj values (bigint value)) next-total (+ total value)]
                      (if (= delimiter 93)
                        (if (< (count next-values) 2)
                          (parser-fail! :profile-scope {:count (count next-values)})
                          next-values)
                        (recur next-values next-total)))))]
            (expect-literal! input ",\"p\":")
            (let [{position :value delimiter :delimiter} (read-number-until! input #{44} position-digits)
                  total-days (reduce + 0 profile)]
              (when (or (not= delimiter 44) (< position 1) (>= position total-days) (> position max-position))
                (parser-fail! :position-scope {:position position :total-days total-days}))
              (let [certificate (alternative-admission-certificate profile position)
                    rank-buffer (byte-array (int (:B certificate)))]
                (expect-literal! input "\"rank\":\"")
                (let [rank-length
                      (loop [index 0]
                        (when (zero? (mod index 256)) (watchdog-check! context))
                        (let [byte-value (.read input)]
                          (cond
                            (= byte-value -1) (parser-fail! :truncated {:field :rank})
                            (= byte-value 34) (if (zero? index) (parser-fail! :empty-rank {}) index)
                            (<= 48 byte-value 57)
                            (do (when (and (zero? index) (= byte-value 48))
                                  (parser-fail! :leading-zero {:field :rank}))
                                (when (>= index (alength rank-buffer))
                                  (parser-fail! :rank-width {:capacity (alength rank-buffer)}))
                                (aset-byte rank-buffer index (unchecked-byte byte-value))
                                (recur (inc index)))
                            :else (parser-fail! :rank-encoding {:byte byte-value}))))]
                  (expect-literal! input "}")
                  (when-not (= -1 (.read input)) (parser-fail! :trailing-bytes {}))
                  {:profile profile :p position :rank-bytes (Arrays/copyOf rank-buffer rank-length)
                   :rank-capacity (:B certificate) :frame-bytes frame-bytes :chunk-count chunk-count})))))))))
(defn- parse-rank-after-admission [parsed certificate context]
  (let [^bytes bytes (:rank-bytes parsed) length (alength bytes)]
    (loop [index 0 value 0N]
      (if (= index length) value
          (let [digit (- (bit-and (int (aget bytes index)) 255) 48)
                next-value (alt-add context (alt-mul context value 10N) (bigint digit))
                bits (.bitLength (biginteger next-value))]
            (when (> bits (:W certificate))
              (parser-fail! :word-width {:bits bits :limit (:W certificate)}))
            (recur (inc index) next-value))))))

(defn ^:no-doc prefix-kern-stream-in-context
  "Internal bounded transport. P2122 validates exact raw bytes before any rank decode."
  [context chunks expected-profile expected-ordinal expected-position budget]
  (watchdog-check! context)
  (let [limits (or (:resource-limits context) (limits-for-contract (:budget-contract context)))
        context (assoc context :resource-limits limits)]
    (if (= :canonical-p2122-v1 (:budget-contract context))
      (let [admission (p2122/pre-admit chunks expected-profile expected-position budget limits)]
        (when-not (and (integer? expected-ordinal) (pos? expected-ordinal)
                       (= (:rank-text admission) (str expected-ordinal)))
          (weigering :alternative-p2122-v1-frame-mismatch {:field :production-rank}))
        ;; The frame rank is never parsed: raw digests are checked first, then
        ;; compared with the already-selected production BigInt rank.
        (let [context (assoc context :p2122-admission admission)
              result (prefix-kern-in-context expected-profile expected-ordinal
                                             expected-position budget context)]
          (assoc result
                 :streaming-transport
                 {:frame-bytes (:frame-bytes admission)
                  :chunk-count (count chunks)
                  :chunk-sizes (:chunk-sizes admission)
                  :rank-digits (:rank-digits admission)
                  :rank-capacity (get-in admission [:certificate :B])
                  :rank-decoded-after-admission? false
                  :rank-matched-production? true})))
      (let [parsed (parse-streamed-frame chunks context)
            profile (:profile parsed)
            position (:p parsed)]
        (when-not (and (= profile expected-profile) (= position expected-position))
          (weigering :alternative-c-frame-mismatch {:field :profile-or-position}))
        (when-not (and (integer? budget) (<= 1N budget (group-budget-limit context)))
          (weigering :invalid-weaving-budget {}))
        (check-versioned-input! context profile expected-ordinal position)
        (let [certificate (alternative-admission-certificate profile position)]
          (when-let [dimension (admission-failure certificate limits)]
            (weigering :alternative-c-resource-bound
                       {:certificate certificate :dimension dimension :limit (get limits dimension)}))
          (watchdog-check! context)
          (let [ledger (new-arithmetic-ledger certificate limits)
                _ (when-let [holder (:ledger-holder context)] (vreset! holder ledger))
                context (assoc context :ledger ledger :resource-limits limits)
                ordinal (parse-rank-after-admission parsed certificate context)]
            (when-not (= ordinal expected-ordinal)
              (weigering :alternative-c-frame-mismatch {:field :rank}))
            (watchdog-check! context)
            (assoc (prefix-kern-in-context profile ordinal position budget context)
                   :streaming-transport {:frame-bytes (:frame-bytes parsed)
                                         :chunk-count (:chunk-count parsed)
                                         :rank-digits (alength ^bytes (:rank-bytes parsed))
                                         :rank-capacity (:rank-capacity parsed)
                                         :rank-decoded-after-admission? true})))))))

(defn prefix-kern-stream
  "Interne transportgrens. De framewaarden moeten gelijk zijn aan de echte
   geselecteerde waarden; geen extern rankargument voor de datumroute."
  [chunks expected-profile expected-ordinal expected-position budget]
  (prefix-kern-stream-in-context (whole-call-context)
                                 chunks expected-profile expected-ordinal
                                 expected-position budget))
