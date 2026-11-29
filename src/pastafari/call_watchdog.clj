(ns pastafari.call-watchdog
  "Dynamically bound, periodic checkpoints for whole-call watchdogs.")

(def ^:dynamic *check!* nil)
(def ^:dynamic *ticks!* nil)
(def ^:private check-mask 63)

(defn check!
  "Run the bound whole-call check immediately, when one is active."
  []
  (when-let [check *check!*]
    (check))
  nil)

(defn tick!
  "Run the bound check every 64 instrumented work units."
  []
  (when (and *check!* *ticks!*)
    (let [ticks (swap! *ticks!* inc)]
      (when (zero? (bit-and ticks check-mask))
        (*check!*))))
  nil)
