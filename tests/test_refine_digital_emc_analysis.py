from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import refine_digital_emc_analysis as r  # noqa: E402
from digital_emc_utils import crossing_duration  # noqa: E402


class RefinedDigitalEmcAnalysisTests(unittest.TestCase):
    def test_crossing_duration_all_above(self):
        times = [0.0, 1.0, 2.0, 3.0]
        values = [2.0, 2.0, 2.0, 2.0]
        self.assertEqual(r.crossing_duration(times, values, 1.0, True), 3.0)
        self.assertIs(r.crossing_duration, crossing_duration)

    def test_crossing_duration_all_below(self):
        times = [0.0, 1.0, 2.0]
        values = [0.0, 0.0, 0.0]
        self.assertEqual(r.crossing_duration(times, values, 1.0, True), 0.0)

    def test_crossing_duration_interpolates_boundary(self):
        times = [0.0, 1.0]
        values = [0.0, 2.0]
        self.assertAlmostEqual(r.crossing_duration(times, values, 1.0, True), 0.5)

    def test_low_pass_moves_toward_input(self):
        out = r.low_pass([0.0, 1.0, 1.0], dt=1.0, tau=1.0, initial=0.0)
        self.assertEqual(out[0], 0.0)
        self.assertGreater(out[1], 0.0)
        self.assertLess(out[1], 1.0)
        self.assertGreater(out[2], out[1])
        self.assertLess(out[2], 1.0)

    def test_generate_waveform_is_normalized(self):
        cfg = {
            "peak_current_a": 30000.0,
            "alpha_decay": 50000.0,
            "beta_rise": 1000000.0,
            "front_factor": 1.04,
            "dt_us": 0.1,
            "duration_us": 20.0,
        }
        times, values = r.generate_waveform(cfg)
        self.assertEqual(len(times), len(values))
        self.assertAlmostEqual(max(values), 1.0)
        self.assertGreaterEqual(min(values), 0.0)

    def test_apply_transfer_uses_conjugate_for_negative_frequencies(self):
        # A +90 degree transfer on a cosine should produce a real sine-shaped
        # response. Without H(-f)=conj(H(f)), the real part collapses toward 0.
        signal = [1.0, 0.0, -1.0, 0.0]
        out = r.apply_transfer(signal, dt=0.25, transfer=[(1.0, 1j)])
        self.assertAlmostEqual(out[0], 0.0, places=9)
        self.assertAlmostEqual(out[1], -1.0, places=9)
        self.assertAlmostEqual(out[2], 0.0, places=9)
        self.assertAlmostEqual(out[3], 1.0, places=9)

    def test_absolute_risk_ratio_for_high_input(self):
        thresholds = {"vdd": 3.3, "reset_assert_threshold": 0.99, "ttl_vih": 2.0, "cmos_vih_ratio": 0.7}
        self.assertAlmostEqual(r.risk_ratio("CMOS input node", 0.0, 2.31, thresholds), 1.0)
        self.assertAlmostEqual(r.risk_ratio("TTL input node", 0.0, 2.0, thresholds), 1.0)


if __name__ == "__main__":
    unittest.main()
