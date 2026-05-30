from pathlib import Path
import copy
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_and_analyze_digital_submodules as b  # noqa: E402


class BuildAndAnalyzeDigitalSubmoduleTests(unittest.TestCase):
    def setUp(self):
        self.params = b.load_params()

    def test_generate_waveform_normalizes_by_absolute_peak(self):
        times, values = b.generate_waveform(self.params)
        self.assertEqual(len(times), len(values))
        self.assertAlmostEqual(max(abs(v) for v in values), 1.0)

    def test_crossing_duration_counts_threshold_intervals(self):
        times = [0.0, 1.0, 2.0, 3.0]
        values = [0.0, 2.0, 2.0, 0.0]
        self.assertEqual(b.crossing_duration(times, values, 1.0, True), 2.0)

    def test_board_history_uses_configured_submodule_size(self):
        params = copy.deepcopy(self.params)
        params["emc_geometry"]["submodule_length_mm"] = 40.0
        params["emc_geometry"]["submodule_width_mm"] = 20.0
        history = b.board_history(params, b.MODULES[0])
        self.assertIn('.Xrange "-20.0", "20.0"', history)
        self.assertIn('.Yrange "-10.0", "10.0"', history)

    def test_solver_history_uses_configured_tet_order(self):
        params = copy.deepcopy(self.params)
        params["simulation"]["tet_order"] = "Second"
        self.assertIn('FDSolver.OrderTet "Second"', b.solver_history(params))

    def test_port_history_can_emit_discrete_face_ports(self):
        params = copy.deepcopy(self.params)
        params["emc_geometry"]["port_type"] = "face_with_pec_landing_pad"
        history = b.port_history(params, b.MODULES[0])
        self.assertIn("DiscreteFacePort", history)
        self.assertIn("Pick.AddEdge", history)

    def test_result_rows_use_configured_source_labels(self):
        params = copy.deepcopy(self.params)
        params["digital_analysis"]["source_cases"]["front_vent"]["label"] = "TEST_SOURCE_LABEL"
        times = [0.0, 1.0e-6, 2.0e-6]
        norm = [0.0, 1.0, 0.0]
        rows = b.simulate_module(params, b.MODULES[0], times, norm)
        front_rows = [r for r in rows if r["source_case"] == "front_vent"]
        self.assertTrue(front_rows)
        self.assertTrue(all(r["source_label"] == "TEST_SOURCE_LABEL" for r in front_rows))

    def test_spi_scaling_is_configurable(self):
        params = copy.deepcopy(self.params)
        params["digital_analysis"]["scaling"]["spi_sck_from_cs"] = 0.0
        times = [0.0, 1.0e-6, 2.0e-6]
        norm = [0.0, 1.0, 0.0]
        rows = b.simulate_module(params, next(s for s in b.MODULES if s.key == "spi_bus"), times, norm)
        sck = next(r for r in rows if "SCK" in str(r["node"]))
        self.assertEqual(float(sck["peak_noise_v"]), 0.0)


if __name__ == "__main__":
    unittest.main()
