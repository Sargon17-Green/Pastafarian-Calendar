"""Regression checks for the QA31CZ symbolic proof and its frozen result."""
import json
import unittest

from qa31cm_kernel_equations import check_references, execute
from qa31cz_join_output_ownership import Affine, END, Interval, Suffix
from qa31cz_replay_artifacts import ROOT


class JoinOutputTests(unittest.TestCase):
    def test_non_affine_or_nonuniform_operations_are_rejected(self):
        q, interval = Affine(0, 1), Interval(0, END)
        with self.assertRaisesRegex(ValueError, "non-affine"):
            _ = q * Affine(END, -1)  # Matches zero at both recorded endpoints.
        with self.assertRaisesRegex(ValueError, "zero test"):
            Affine(-1, 1).logical_not(interval)  # Only q=1 has a zero.
        with self.assertRaisesRegex(ValueError, "threshold"):
            q.greater(Affine(END - 1), interval)
        with self.assertRaisesRegex(ValueError, "residue"):
            q.divide(Affine(2))
        with self.assertRaisesRegex(ValueError, "divisor"):
            Affine(17).divide(q)

    def test_address_and_instruction_ownership(self):
        m = Suffix({}, {(4, 2)}, (9, 9), Affine(0, 1), Interval(None, None))
        with self.assertRaisesRegex(ValueError, "before overwrite"):
            m.read((4, 2))
        with self.assertRaisesRegex(ValueError, "g address"):
            m.vector("g address")
        m.position = (0, 0)
        m.memory[1, 0] = Affine(32, 1)
        with self.assertRaisesRegex(ValueError, "scanned instruction"):
            m.next_instruction()

    def test_integer_rounding_and_predicates(self):
        for den in (-3, -2, 2, 3):
            for base in range(-5, 6):
                value = Affine(base, 2 * den)
                quotient = value.divide(Affine(den))
                for q in (-10**40, -1, 0, 1, 10**40):
                    self.assertEqual(quotient.at(q), value.at(q) // den)
        self.assertEqual(Affine(1, 2).logical_not(Interval(None, None)), Affine(0))
        self.assertEqual(Affine(0, -1).greater(Affine(0), Interval(None, -1)), Affine(1))
        self.assertEqual(Affine(0, -1).greater(Affine(0), Interval(0, None)), Affine(0))
        self.assertEqual(Affine(0, 1).greater(Affine(0), Interval(None, 0)), Affine(0))
        self.assertEqual(Affine(0, 1).greater(Affine(0), Interval(1, None)), Affine(1))

    def test_frozen_certificate_against_befunge_references(self):
        report = json.loads((ROOT / "qa/evidence/qa31cz/join_output_ownership.json").read_bytes())
        counts = (ROOT / "reference/work_counts.b98").read_bytes().splitlines()
        save = (ROOT / "reference/save.b98").read_bytes().splitlines()
        check_references(counts, save)

        def evaluate(program, values):
            fields = [item for value in values for item in (int(value < 0), abs(value))]
            return execute(program, (0, 0), (1, 0), {}, inputs=fields, scope="reference", end=None)[0]

        tested = 0
        for label, pair in report["pairs"].items():
            c, t = (909909, 808808) if label == "positive" else (-909909, -808808)
            saves = evaluate(save, [c]) + evaluate(save, [t])
            for parity in (0, 1):
                classes = [v for v in pair["integer_domain"] if v["accumulator_parity"] == parity]
                self.assertEqual(len(classes), 3)
                edges = [v["q_inclusive"] for v in classes]
                self.assertIsNone(edges[0][0])
                self.assertIsNone(edges[-1][1])
                self.assertEqual([a[1] + 1 for a in edges[:-1]], [b[0] for b in edges[1:]])
                samples = {-10**80, 0, 10**80, (edges[1][0] + edges[1][1]) // 2}
                for low, high in edges:
                    for end in (low, high):
                        if end is not None:
                            samples.update((end - 1, end, end + 1))
                for q in samples:
                    (part,) = [v for v in classes if Interval(*v["q_inclusive"]).contains(q)]
                    actual = [b + m * q for b, m in part["output_base_slope"]]
                    s = 2 * q + parity
                    days = [(s + c - t) // 2, (s - c + t) // 2]
                    self.assertEqual(actual, evaluate(counts, days) + saves)
                    tested += 1
        print(f"QA31CZ independent concrete seven-field reference comparisons: {tested}")


if __name__ == "__main__":
    unittest.main()
