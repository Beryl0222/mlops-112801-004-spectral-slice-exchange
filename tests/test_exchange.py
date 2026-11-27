import json
from pathlib import Path
import unittest

import numpy as np


class ExchangeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source = Path(__file__).resolve().parents[1] / "fixtures" / "spectral_exchange.json"
        cls.data = json.loads(source.read_text(encoding="utf-8"))

    def test_nyquist_axis_and_odd_mirror_are_different(self):
        for name, window in self.data["windows"].items():
            last = window["n"] // 2
            spectra = self.data["captures"][name]
            value = complex(*spectra["A"][str(last)])
            if window["n"] % 2 == 0:
                self.assertEqual(value.imag, 0)
            else:
                self.assertNotEqual(value.imag, 0)
                self.assertNotEqual(last, (-last) % window["n"])

    def test_event_gap_has_a_nonzero_consumer_and_independent_channel(self):
        b_first = self.data["arrivals"][1]
        self.assertNotIn(2, b_first["bins"])
        self.assertIn(2, self.data["arrivals"][-1]["bins"])
        self.assertNotEqual(self.data["matrix"]["real"]["by_bin"]["2"][1], [0, 0])
        self.assertNotIn("B", self.data["matrix"]["phase"]["sources"])
        self.assertNotEqual(self.data["edits"][1]["bins"]["4"][1], 0)

    def test_numpy_complex_fft_preserves_nonreal_path(self):
        c = self.data["captures"]["even"]["I"]
        bins = np.asarray([complex(*c[str(k)]) for k in range(8)])
        recovered = np.fft.ifft(bins)
        self.assertGreater(np.abs(recovered.imag).max(), 0.1)
        np.testing.assert_allclose(np.fft.fft(recovered), bins, atol=1e-12)
