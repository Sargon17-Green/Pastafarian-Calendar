(ns p2122-timed-test-runner
  (:require [clojure.test :as test]
            [pastafari.test-runner :as existing]))

(defn -main [& args]
  (let [original-test-var test/test-var]
    (with-redefs [test/test-var
                  (fn [v]
                    (let [started (System/nanoTime)
                          metadata (meta v)]
                      (try
                        (original-test-var v)
                        (finally
                          (let [elapsed (- (System/nanoTime) started)]
                            (println (str "TEST_TIMING "
                                          (ns-name (:ns metadata)) "/"
                                          (:name metadata)
                                          " elapsed_ms="
                                          (quot elapsed 1000000)))
                            (flush))))))]
      (apply existing/-main args))))
