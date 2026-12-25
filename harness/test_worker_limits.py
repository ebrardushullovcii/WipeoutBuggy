"""Worker defaults on shared machines and CI runners."""
import os
import unittest
from unittest.mock import patch

from worker_limits import default_workers


class WorkerLimitsTest(unittest.TestCase):
    def test_local(self):
        for cpus, expected in [(None, 1), (1, 1), (4, 2), (7, 3), (16, 4)]:
            with self.subTest(cpus=cpus), patch.dict(os.environ, {}, clear=True), patch("os.cpu_count", return_value=cpus):
                self.assertEqual(default_workers(), expected)

    def test_ci(self):
        for ci, cpus, expected in [("true", 4, 4), ("1", 12, 12), ("TRUE", None, 4), ("false", 4, 2), ("0", 4, 2)]:
            with self.subTest(ci=ci), patch.dict(os.environ, {"CI": ci}, clear=True), patch("os.cpu_count", return_value=cpus):
                self.assertEqual(default_workers(), expected)

    def test_overrides(self):
        with patch.dict(os.environ, CI="true", WORKERS="2", HARNESS_BUILD_JOBS="3"), patch("os.cpu_count", return_value=8):
            self.assertEqual(default_workers(), 2)
            self.assertEqual(default_workers("HARNESS_BUILD_JOBS"), 3)
            for invalid in ("bad", "0", "-1"):
                os.environ["WORKERS"] = invalid
                self.assertEqual(default_workers(), 8)
