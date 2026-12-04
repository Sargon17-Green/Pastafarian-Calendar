(ns pastafari.test-runner
  (:require [clojure.test :as test]
            [pastafari.stage01-test]
            [pastafari.stage02-test]
            [pastafari.stage02-stones-test]
            [pastafari.stage02-hidden-drops-test]
            [pastafari.stage02-visible-drops-test]
            [pastafari.stage02-sauce-test]
            [pastafari.stage02-gate-test]
            [pastafari.stage02-gate-positions-test]
            [pastafari.stage02-gate-windows-test]
            [pastafari.stage02-year-boundaries-test]
            [pastafari.stage02-target-year-test]
            [pastafari.stage02-cutlet-count-test]
            [pastafari.stage02-cutlet-partition-test]
            [pastafari.stage02-cutlet-names-test]
            [pastafari.stage02-cutlet-bounds-test]
            [pastafari.stage02-month-count-test]
            [pastafari.stage02-month-length-test]
            [pastafari.stage02-month-weaving-test]
            [pastafari.stage02-month-weaving-large-test]
            [pastafari.stage02-month-unrank-large-test]
            [pastafari.stage02-month-profile-test]
            [pastafari.stage02-month-selection-test]
            [pastafari.stage02-month-names-test]
            [pastafari.stage02-date-projection-test]
            [pastafari.stage02-end-to-end-test]
            [pastafari.discovery24-inplace-insertion-test]
            [pastafari.alternatieve-prefix-test]
            [pastafari.alternatieve-p2122-v1-test]))

(defn -main [& _]
  (let [inplace-test (ns-resolve 'pastafari.discovery24-inplace-insertion-test
                                 'discovery24-inplace-insertion-cross-check)]
    (when-not (and inplace-test (fn? (:test (meta inplace-test))))
      (throw (ex-info "DISCOVERY24 in-place differential test Var is not registered"
                      {:namespace 'pastafari.discovery24-inplace-insertion-test
                       :test 'discovery24-inplace-insertion-cross-check}))))
  (let [result (test/run-tests 'pastafari.stage01-test
                               'pastafari.stage02-test
                               'pastafari.stage02-stones-test
                               'pastafari.stage02-hidden-drops-test
                               'pastafari.stage02-visible-drops-test
                               'pastafari.stage02-sauce-test
                               'pastafari.stage02-gate-test
                               'pastafari.stage02-gate-positions-test
                               'pastafari.stage02-gate-windows-test
                               'pastafari.stage02-year-boundaries-test
                               'pastafari.stage02-target-year-test
                               'pastafari.stage02-cutlet-count-test
                               'pastafari.stage02-cutlet-partition-test
                               'pastafari.stage02-cutlet-names-test
                               'pastafari.stage02-cutlet-bounds-test
                               'pastafari.stage02-month-count-test
                               'pastafari.stage02-month-length-test
                               'pastafari.stage02-month-weaving-test
                               'pastafari.stage02-month-weaving-large-test
                               'pastafari.stage02-month-unrank-large-test
                               'pastafari.stage02-month-profile-test
                               'pastafari.stage02-month-selection-test
                               'pastafari.stage02-month-names-test
                               'pastafari.stage02-date-projection-test
                               'pastafari.stage02-end-to-end-test
                               'pastafari.discovery24-inplace-insertion-test
                               'pastafari.alternatieve-prefix-test
                               'pastafari.alternatieve-p2122-v1-test)
        failures (+ (:fail result) (:error result))]
    (println (if (zero? failures)
               "Alle Stage-1- en Stage-2-discoverytests zijn geslaagd."
               "Er zijn mislukte tests."))
    (System/exit (if (zero? failures) 0 1))))
