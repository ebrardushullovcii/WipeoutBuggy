"""Exercise the workflow's actual skip and required-check scripts with Git and Bash."""
from functools import partial
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml

from ci_rounds import PARTS

WORKFLOWS = Path(__file__).resolve().parents[1] / ".github" / "workflows"


def workflow(name):
    return yaml.load((WORKFLOWS / name).read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


BUILD = workflow("build-check.yml")
JOBS = BUILD["jobs"]


def run_git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=CI", "-c", "user.email=CI", *args], cwd=cwd, check=True)


def bash(script, cwd, **env):
    executable = "bash"
    if os.name == "nt":
        git = subprocess.check_output(["git", "--exec-path"], text=True).strip()
        executable = Path(git).parents[2] / "bin" / "bash.exe"
    return subprocess.run([executable, "-ec", script], cwd=cwd, env={**os.environ, **env}).returncode


class WorkflowTests(unittest.TestCase):
    def test_read_only_pinned_actions_and_no_event_interpolation(self):
        for flow in (BUILD, workflow("guardrails.yml")):
            self.assertEqual(flow["permissions"], {"contents": "read"})
            self.assertEqual(flow["concurrency"]["cancel-in-progress"], "${{ github.event_name == 'pull_request' }}")
            for job in flow["jobs"].values():
                self.assertEqual(job["runs-on"], "ubuntu-latest")
                self.assertNotIn("permissions", job)
                for step in job["steps"]:
                    self.assertNotIn("${{", step.get("run", ""))
                    if "uses" not in step:
                        continue
                    action = step["uses"]
                    self.assertRegex(action, r"^actions/(checkout|cache/(restore|save)|(?:up|down)load-artifact)@[a-f0-9]{40}$")
                    if action.startswith("actions/checkout@"):
                        self.assertEqual(step["with"]["persist-credentials"], "false")
                    if action.startswith("actions/cache/save@"):
                        self.assertTrue(step["if"].startswith(
                            "github.event_name == 'push' && github.ref == 'refs/heads/next' && "))

    def test_races_are_counted_only_on_branches_made_for_it(self):
        # Merging next into any other branch brings a changed list along, and must not start a count there.
        flow = workflow("count-races.yml")
        self.assertEqual(flow["name"], "Count races")
        self.assertEqual(flow["on"]["push"], {"branches": ["count/**"], "paths": ["harness/race-count.json"]})
        self.assertEqual(set(flow["on"]), {"push", "workflow_dispatch"})

    def test_check_stacked_release_pr_without_extra_push_runs(self):
        for flow in (BUILD, workflow("guardrails.yml")):
            want = ["next", "main", "fix/eyes-menus"] if flow is BUILD else ["next", "main"]
            self.assertEqual(flow["on"]["push"], {"branches": want})
            self.assertEqual(flow["on"]["pull_request"], {
                "branches": ["next", "main", "play/everything-after-137"]
            })

    def test_native_local_build_and_portable_ci_build(self):
        makefile = Path(__file__).with_name("Makefile").read_text(encoding="utf-8")
        self.assertIn("MARCH ?= native", makefile.splitlines())
        self.assertIn("-march=$(MARCH)", makefile)
        build = "python3 harness/harness.py build"
        step = next(step for step in JOBS["build"]["steps"] if build in step.get("run", ""))
        self.assertEqual(step["env"]["MARCH"], "x86-64-v2")
        commands = step["run"].splitlines()
        self.assertLess(commands.index("ccache -z"), commands.index(build))
        self.assertLess(commands.index(build), commands.index("ccache -s"))

    def test_map_key_tracks_raw_plant_names_and_only_exact_inputs(self):
        script = next(step["run"] for step in JOBS["build"]["steps"] if step.get("id") == "map-key")
        with tempfile.TemporaryDirectory() as tmp:
            git = partial(run_git, tmp)
            git("init", "-q")
            git("config", "core.quotePath", "true")

            def key_after(path, content):
                file = Path(tmp, path)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(content)
                git("add", "--force", path)
                git("commit", "-qm", "test")
                output = Path(tmp, "output")
                output.write_text("")
                self.assertEqual(bash("set -o pipefail\n" + script, tmp, GITHUB_OUTPUT="output"), 0)
                return output.read_text().strip()

            coast = key_after("art/map-coast/map-coast.blend", "coast")
            plant = key_after("art/plants/café.blend", "first")
            self.assertNotEqual(plant, coast)
            changed = key_after("art/plants/café.blend", "second")
            self.assertNotEqual(changed, plant)
            for path in ("art/plants/nested/tree.blend", "art/plants/art/plants/tree.blend",
                         "art/map-coast/other.blend", "Game/Tools/maps/Other.json"):
                self.assertEqual(key_after(path, "ignored"), changed, path)
            shapes = key_after("Game/Tools/map_shapes.json", "{}")
            self.assertNotEqual(shapes, changed)
            scenery = key_after("Game/Tools/round_scenery.csv", "first")
            self.assertNotEqual(scenery, shapes)
            moved = key_after("Game/Tools/round_scenery.csv", "second")
            self.assertNotEqual(moved, scenery)
            self.assertNotEqual(key_after("Game/Tools/maps/Coast.json", "{}"), moved)

    def test_map_job_compares_checkpoints_and_live_fights_separately(self):
        steps = JOBS["saves"]["steps"]
        checkpoint = next(step for step in steps if "--case=defense-maps" in step.get("run", ""))
        self.assertNotIn("HARNESS_SYNC_PHYSICS", checkpoint.get("env", {}))
        fight = next(step for step in steps if "--case=continue_minute" in step.get("run", ""))
        self.assertEqual(fight["env"]["HARNESS_RESUME_MODE"], "endless")
        self.assertEqual(fight["env"]["HARNESS_RESUME_AT"], "20")
        self.assertEqual(fight["env"]["HARNESS_SYNC_PHYSICS"], "1")
        self.assertNotIn("HARNESS_RESUME_MAP", fight["env"])

    def test_defense_map_key_tracks_scenery_when_it_arrives(self):
        script = next(step["run"] for step in JOBS["saves"]["steps"] if step.get("id") == "maps")
        with tempfile.TemporaryDirectory() as tmp:
            git = partial(run_git, tmp)
            git("init", "-q")
            output = Path(tmp, "output")

            def key():
                output.write_text("")
                self.assertEqual(bash("set -o pipefail\n" + script, tmp, GITHUB_OUTPUT="output", **BUILD["env"]), 0)
                return output.read_text().strip()

            before = key()
            path = Path(tmp, "Game/Tools/round_scenery.csv")
            path.parent.mkdir(parents=True)
            path.write_text("tree,12")
            git("add", "Game/Tools/round_scenery.csv")
            added = key()
            self.assertNotEqual(before, added)
            path.write_text("tree,18")
            git("add", "Game/Tools/round_scenery.csv")
            self.assertNotEqual(added, key())

    def test_check_always_runs_and_requires_all_four_parts(self):
        self.assertEqual(JOBS["check"]["if"], "always()")
        self.assertCountEqual(JOBS["check"]["needs"], ["build", "tests", "smoke", "flyers", "play", "saves"])
        self.assertEqual(PARTS, 4)
        self.assertEqual(JOBS["play"]["strategy"]["matrix"]["part"], ["1", "2", "3", "4"])
        self.assertIn("ci_rounds.py collect", JOBS["check"]["steps"][-1]["run"])

    def test_only_an_explicit_skip_can_pass_with_skipped_jobs(self):
        script = JOBS["check"]["steps"][0]["run"]
        passed = "success success success success success"
        skipped = "skipped skipped skipped skipped skipped"
        for event, build, needed, results, ok in [
            ("pull_request", "success", "false", skipped, True),
            ("push", "success", "false", skipped, False),
            ("pull_request", "failure", "false", skipped, False),
            ("pull_request", "success", "", skipped, False),
            ("push", "success", "true", passed, True),
            ("pull_request", "success", "true", "success success success success skipped", False),
            ("pull_request", "success", "true", "success failure success success success", False),
        ]:
            with self.subTest(event=event, build=build, needed=needed, results=results):
                code = bash(script, WORKFLOWS, GITHUB_EVENT_NAME=event, BUILD=build, NEEDED=needed, RESULTS=results)
                self.assertEqual(code == 0, ok)

    def test_skip_uses_git_paths_including_deletions(self):
        script = next(step["run"] for step in JOBS["build"]["steps"] if step.get("id") == "scope")
        with tempfile.TemporaryDirectory() as tmp:
            git = partial(run_git, tmp)

            def needed(event="pull_request"):
                output = Path(tmp, "output")
                output.write_text("")
                self.assertEqual(bash(script, tmp, GITHUB_EVENT_NAME=event, GITHUB_OUTPUT="output", **BUILD["env"]), 0)
                return output.read_text().strip()

            git("init", "-q")
            for path in ("docs/guide", "Game/Friends/start", "art/plants/tree.blend",
                         "art/screens/fonts/OFL-test.txt", "harness/scenarios/test.txt",
                         ".github/workflows/build-check.yml", ".githooks/pre-commit"):
                file = Path(tmp, path)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("test")
                git("add", "--force", path)
                git("commit", "-qm", "test")
                if path == "docs/guide":
                    self.assertEqual(needed(), "needed=true")  # No parent. Fail closed.
                    file.write_text("changed")
                    git("commit", "-qam", "docs")
                    self.assertEqual(needed(), "needed=false")
                    self.assertEqual(needed("push"), "needed=true")
                else:
                    self.assertEqual(needed(), "needed=true", path)
            git("rm", "-q", ".githooks/pre-commit")
            git("commit", "-qm", "delete")
            self.assertEqual(needed(), "needed=true")
