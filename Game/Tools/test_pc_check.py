import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pc_check


class PcCheck(unittest.TestCase):
    def test_isolated_launches(self):
        for case in pc_check.CHECKS:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                options = dict(arg.split("=", 1) for arg in pc_check.prepare(root, case) if "=" in arg)
                for flag in ("-ProfileDir", "-UserDir", "-ReportTo", "-GameUserSettingsINI"):
                    self.assertIn(root, Path(options[flag]).parents)
                profile = Path(options["-ProfileDir"])
                self.assertFalse(str(profile.name).isascii())
                if case == "blocked":
                    self.assertTrue(profile.is_file())
                elif case in ("input", "audio"):
                    data = json.loads((profile / "Profile.json").read_text(encoding="utf-8"))
                    self.assertIn("Redwater", data["unlocked"]["maps"])
                else:
                    self.assertEqual(list(profile.iterdir()), [])

    @patch("pc_check.subprocess.run")
    def test_confirmation_reuses_the_same_profile(self, launch):
        def play(argv, cwd):
            options = dict(arg.split("=", 1) for arg in argv if "=" in arg)
            (Path(options["-ProfileDir"]) / "Settings.json").write_text('{"values":{"FPS":240}}', encoding="utf-8")
            return pc_check.subprocess.CompletedProcess(argv, 0)
        launch.side_effect = play
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as output:
            pc_check.check(Path("test.exe"), "display", Path(folder))
        self.assertEqual(launch.call_count, 2)
        self.assertEqual(launch.call_args_list[0], launch.call_args_list[1])
        self.assertIn("240", output.getvalue())

    @patch("pc_check.subprocess.run")
    def test_failure_does_not_start_again(self, launch):
        launch.return_value.returncode = 1
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit):
                pc_check.check(Path("test.exe"), "start", Path(folder))
        self.assertEqual(launch.call_count, 1)

    @patch("pc_check.subprocess.run")
    def test_controls_are_independent_and_reopen_real_legacy_bytes(self, launch):
        old = b'{"version":1,"values":{"Shake":40},"buttons":{"Boost, keyboard":"F","Trick, keyboard":"LeftShift"}}'
        profiles = []

        def play(argv, cwd, timeout):
            options = dict(arg.split("=", 1) for arg in argv if "=" in arg)
            profile = Path(options["-ProfileDir"])
            file = profile / "Settings.json"
            self.assertNotIn(profile, profiles)
            profiles.append(profile)
            self.assertIn("-RenderOffscreen", argv)
            self.assertIn("-NoGamepad", argv)
            self.assertIn("-unattended", argv)
            self.assertGreater(timeout, 0)
            test = options["-MenuTest"]
            if test == "save":
                self.assertEqual(argv[0], "old.exe")
                file.write_bytes(old)
            elif test == "controlcheck":
                self.assertFalse(file.exists())
            else:
                self.assertEqual(test, "control137")
                self.assertEqual(file.read_bytes(), old)
                self.assertIn("-LegacyBoostF", argv)
                self.assertIn("-LegacyShake=40", argv)
                file.write_bytes(b"changed")
            Path(options["-MenuResult"]).write_text(json.dumps({"stops": 21, "failed": 0, "test": test}))
            return pc_check.subprocess.CompletedProcess(argv, 0)

        launch.side_effect = play
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as output:
            pc_check.controls(Path("new.exe"), Path(folder), legacy_exe=Path("old.exe"))
            self.assertEqual((profiles[0] / "Settings.json").read_bytes(), old)
        self.assertEqual(launch.call_count, 3)
        self.assertIn("42/42", output.getvalue())

    @patch("pc_check.subprocess.run")
    def test_controls_reject_wrong_absent_short_and_failed_results(self, launch):
        for result in [None, {"failed": 0, "stops": 21, "test": "tour"},
                       {"failed": 0, "stops": 20, "test": "controlcheck"},
                       {"failed": 1, "stops": 21, "test": "controlcheck", "firstFailure": "one_pad_upgrade"}]:
            def play(argv, cwd, timeout):
                if result:
                    path = next(arg.split("=", 1)[1] for arg in argv if arg.startswith("-MenuResult="))
                    Path(path).write_text(json.dumps(result))
                return pc_check.subprocess.CompletedProcess(argv, 0)
            launch.side_effect = play
            with self.subTest(result=result), tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(SystemExit):
                    pc_check.controls(Path("new.exe"), Path(folder))
