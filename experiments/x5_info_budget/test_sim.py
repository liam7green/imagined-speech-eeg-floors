"""Sanity tests for sim.py (synthetic tables; runs locally in ~1 min).

    cd experiments/x5_info_budget && ../../.venv/bin/python -m unittest -v test_sim
"""

import math
import unittest

import numpy as np

import sim as S


class InfoTheory(unittest.TestCase):
    def test_wolpaw_matches_report_table(self):
        # research/report.md section 4 table
        self.assertAlmostEqual(S.symmetric_bits(2, 0.70), 0.1187, places=4)
        self.assertAlmostEqual(S.symmetric_bits(4, 0.35), 0.0357, places=4)
        self.assertAlmostEqual(S.symmetric_bits(4, 0.50), 0.2075, places=4)
        self.assertEqual(S.symmetric_bits(4, 0.25), 0.0)

    def test_blahut_arimoto_symmetric(self):
        ch = S.Symmetric(4, 0.6, 2.0)
        cap, r = S.blahut_arimoto(ch._L)
        self.assertAlmostEqual(cap, S.symmetric_bits(4, 0.6), places=6)
        np.testing.assert_allclose(r, 0.25, atol=1e-6)

    def test_switch_capacity_below_one_bit(self):
        sw = S.Switch(0.8, 0.05, 2.0)
        self.assertTrue(0.4 < sw.capacity < 1.0)
        self.assertTrue(0.3 < sw.r[1] < 0.7)

    def test_posterior_channel_log_score(self):
        rng = np.random.default_rng(0)
        y = rng.integers(0, 4, 4000)
        P = np.full((4000, 4), 0.2)
        P[np.arange(4000), y] = 0.4  # calibrated-ish: accuracy 40% if the max is the label
        ch = S.Posterior(P, y, 3.0)
        self.assertGreater(ch.log_score_bits, 0.0)
        obs = ch.sample(np.array([0, 1, 2, 3]), rng)
        self.assertEqual(ch.lik(obs).shape, (4, 4))


class Policies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tab = S.synthetic_table(P=240, N=50, seed=1)
        cls.cfg = S.Config(list_n=50, max_rounds=6)

    def test_perfect_binary_search(self):
        s, per = S.policy_search_words(self.tab, S.Symmetric(2, 1.0, 1.0), self.cfg)
        self.assertEqual(s["word_acc"], 1.0)
        # perfect binary search needs about -log2 p(item) uses for listed words
        self.assertLess(s["sec_per_word"], s["prior_bits_per_word"] + 4)
        self.assertGreater(s["brain_bits_per_word"], 0.8 * s["prior_bits_per_word"])

    def test_null_channel_gives_no_brain_bits(self):
        cfg = S.Config(**{**self.cfg.__dict__, "control": "null", "max_uses_word": 20, "max_uses_char": 20, "max_rounds": 3})
        s, _ = S.policy_search_words(self.tab, S.Symmetric(2, 0.9, 1.0), cfg)
        self.assertLess(abs(s["brain_bits_per_min"]), 1e-6 + 0.05 * abs(s["text_bits_per_min"]) + 1e-3)
        self.assertLess(s["word_acc"], 0.6)
        # per word (correct or not, listed or out-of-list): zero evidence -> zero bits from the brain
        self.assertLess(abs(s["brain_bits_per_word"]), 1e-6)
        for pol in (lambda c: S.policy_decode(self.tab, 2000, 0.5, 1.0, c, max_attempts=2),
                    lambda c: S.policy_features(self.tab, 0.8, 1.0, c, max_attempts=2)):
            s2, _ = pol(cfg)
            self.assertLess(abs(s2["brain_bits_per_word"]), 1e-6)

    def test_real_beats_shuffled(self):
        ch = S.Symmetric(4, 0.8, 1.0)
        real, _ = S.policy_search_words(self.tab, ch, self.cfg)
        shuf, _ = S.policy_search_words(self.tab, ch, S.Config(**{**self.cfg.__dict__, "control": "shuffled", "max_rounds": 4}))
        self.assertGreater(real["wpm"], 2 * shuf["wpm"])

    def test_efficiency_below_capacity(self):
        ch = S.Symmetric(2, 0.8, 1.0)
        s, per = S.policy_search_words(self.tab, ch, self.cfg)
        used_per_use = s["neural_bits_used_per_min"] / 60.0 * ch.T  # per second * T
        self.assertLess(used_per_use, ch.capacity * 1.15)

    def test_letters_perfect(self):
        s, _ = S.policy_letters(self.tab, S.Symmetric(2, 1.0, 1.0), self.cfg)
        self.assertEqual(s["word_acc"], 1.0)

    def test_decoder_perfect_single_shot(self):
        s, _ = S.policy_decode(self.tab, 20000, 1.0 - 1e-9, 2.0, self.cfg)
        self.assertGreater(s["word_acc"], 0.99)

    def test_decoder_null(self):
        s, _ = S.policy_decode(self.tab, 20000, 0.5, 2.0, S.Config(**{**self.cfg.__dict__, "control": "null", "max_rounds": 3}))
        self.assertLess(s["word_acc"], 0.6)

    def test_features_improve_with_accuracy(self):
        lo, _ = S.policy_features(self.tab, 0.6, 2.0, self.cfg)
        hi, _ = S.policy_features(self.tab, 0.95, 2.0, self.cfg)
        self.assertGreater(hi["wpm"], lo["wpm"])

    def test_plug_in_confusion(self):
        C = np.array([[0.7, 0.1, 0.1, 0.1], [0.1, 0.7, 0.1, 0.1], [0.1, 0.1, 0.7, 0.1], [0.1, 0.1, 0.1, 0.7]])
        rows = S.simulate_from_confusion(C, 2.0, self.tab, self.cfg, controls=("real",), policies=("words",))
        self.assertEqual(len(rows), 1)
        self.assertAlmostEqual(rows[0]["bits_per_use"], S.symmetric_bits(4, 0.7), places=4)


if __name__ == "__main__":
    unittest.main()
