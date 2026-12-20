# SPDX-License-Identifier: Apache-2.0
import ast
import dataclasses
from typing import Optional, Tuple
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import types
import unittest


ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("piano_runner", ROOT / "run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def run_loop(source, directory):
    module = ast.parse(source)
    main = next(n for n in module.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    main.returns = None
    for arg in main.args.args:
        arg.annotation = None
    main_only = ast.fix_missing_locations(ast.Module(body=[main], type_ignores=[]))
    actions = []
    saves = []
    inserts = []

    class Step:
        def __init__(self, kind, index):
            self.observation = (kind, index)
            self.kind, self.index = kind, index

        def last(self):
            return self.kind == "eval" and self.index == 1

    class Env:
        def __init__(self, kind):
            self.kind, self.index, self.random_state = kind, 0, None
            self.latest_filename = Path(directory) / "evaluation.mp4"
            if kind == "eval":
                self.latest_filename.write_bytes(b"test-video")

        def reset(self):
            self.index = 0
            return Step(self.kind, self.index)

        def step(self, action):
            self.index += 1
            return Step(self.kind, self.index)

        def get_statistics(self):
            return {"return": 1}

        def get_musical_metrics(self):
            return {"f1": 0.25}

    class Agent:
        @staticmethod
        def initialize(**kwargs):
            return Agent()

        def sample_actions(self, observation):
            if observation[0] != "train":
                raise AssertionError("Training action used an evaluation observation")
            actions.append(observation)
            return self, 0

        def eval_actions(self, observation):
            return 0

        def update(self, transitions):
            return self, {"loss": 1}

    class Buffer:
        def __init__(self, **kwargs):
            pass

        def insert(self, timestep, action):
            inserts.append((timestep.observation, action))

        def is_ready(self):
            return True

        def sample(self):
            return None

    args = types.SimpleNamespace(
        name="run", root_dir=str(directory), seed=42,
        project="test", entity="", tags="", notes="", mode="disabled",
        environment_name="test", agent_config=None, discount=0.8,
        replay_capacity=100, batch_size=1, max_steps=3, warmstart_steps=1,
        log_interval=1, eval_interval=2, eval_episodes=1, tqdm_bar=False,
        checkpoint_interval=2,
    )
    ticks = iter(range(100))
    namespace = {
        "Path": Path, "asdict": lambda obj: vars(obj),
        "random": types.SimpleNamespace(seed=lambda value: None),
        "np": types.SimpleNamespace(random=types.SimpleNamespace(seed=lambda value: None)),
        "wandb": types.SimpleNamespace(init=lambda **k: None, log=lambda *a, **k: None,
                                      Video=lambda *a, **k: "video"),
        "get_env": lambda args, record_dir=None: Env("eval" if record_dir else "train"),
        "specs": types.SimpleNamespace(EnvironmentSpec=types.SimpleNamespace(
            make=lambda env: types.SimpleNamespace(observation_dim=2, action_dim=1))),
        "sac": types.SimpleNamespace(SAC=Agent),
        "replay": types.SimpleNamespace(Buffer=Buffer),
        "time": types.SimpleNamespace(time=lambda: float(next(ticks))),
        "tqdm": lambda seq, **kwargs: seq,
        "prefix_dict": lambda prefix, data: {f"{prefix}/{k}": v for k, v in data.items()},
        "save_agent_checkpoint": lambda agent, path, step: saves.append(step),
    }
    exec(compile(main_only, "upstream-loop-test", "exec"), namespace)
    namespace["main"](args)
    return actions, saves, inserts


class EntryTests(unittest.TestCase):
    def test_dry_run_needs_no_rl_dependencies_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(ROOT / "run.py"), "--profile", "smoke"],
                cwd=directory, capture_output=True, text=True, check=True,
            )
            payload = json.loads(result.stdout)
            self.assertEqual(payload["mode"], "dry-run")
            self.assertEqual(payload["args"]["max_steps"], 6000)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_smoke_reaches_learning_and_evaluation(self):
        config, args = runner.read_configuration("smoke")
        self.assertGreater(args["max_steps"], args["warmstart_steps"])
        self.assertLessEqual(args["eval_interval"], args["max_steps"])
        self.assertEqual(args["discount"], 0.8)
        self.assertEqual(config["agent"]["activation"], "gelu")
        self.assertTrue(args["primitive_fingertip_collisions"])

    def test_baseline_preserves_training_budget(self):
        _, args = runner.read_configuration("baseline", seed=7)
        self.assertEqual(args["max_steps"], 5000000)
        self.assertEqual(args["replay_capacity"], 1000000)
        self.assertEqual(args["seed"], 7)

    def test_seed_boundaries_and_default_are_preserved(self):
        for profile in ("smoke", "baseline"):
            for seed, expected in ((None, 42), (0, 0), (4294967295, 4294967295)):
                with self.subTest(profile=profile, seed=seed):
                    _, args = runner.read_configuration(profile, seed=seed)
                    self.assertEqual(args["seed"], expected)

    def test_configuration_rejects_non_integer_seeds(self):
        for seed in (True, 12.5, "42"):
            with self.subTest(seed=seed), self.assertRaisesRegex(ValueError, "seed"):
                runner.read_configuration("smoke", seed=seed)

    def test_dry_run_rejects_out_of_range_seeds_before_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            for seed in ("-1", "4294967296"):
                with self.subTest(seed=seed):
                    result = subprocess.run(
                        [sys.executable, str(ROOT / "run.py"), "--seed", seed,
                         "--output-dir", "trial"],
                        cwd=directory, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn("seed", result.stderr)
                    self.assertIn("4294967295", result.stderr)
                    self.assertEqual(list(Path(directory).iterdir()), [])

    def test_unknown_upstream_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.adapt_source("def main(): pass\n")


@unittest.skipUnless(os.environ.get("ROBOPIANIST_UPSTREAM_TRAIN"), "Set ROBOPIANIST_UPSTREAM_TRAIN to pinned train.py")
class UpstreamLoopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = Path(os.environ["ROBOPIANIST_UPSTREAM_TRAIN"]).read_text(encoding="utf-8")

    def test_original_exposes_train_eval_state_mixup(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(AssertionError, "evaluation observation"):
                run_loop(self.original, directory)

    def test_adapted_loop_keeps_training_state_and_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            actions, saves, inserts = run_loop(runner.adapt_source(self.original), directory)
            self.assertEqual(actions, [("train", 0), ("train", 1), ("train", 2)])
            self.assertEqual(saves, [2, 3])
            self.assertEqual([x[0][0] for x in inserts], ["train"] * 4)
            self.assertTrue((Path(directory) / "evaluation.mp4").exists())

    def test_args_use_independent_dataclass_defaults(self):
        tree = ast.parse(runner.adapt_source(self.original))
        cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Args")

        @dataclasses.dataclass
        class Config:
            rate: float = 0.0003

        namespace = {
            "dataclass": dataclasses.dataclass, "field": dataclasses.field,
            "sac": types.SimpleNamespace(SACConfig=Config), "Path": Path,
            "Optional": Optional, "Tuple": Tuple,
        }
        exec(compile(ast.fix_missing_locations(ast.Module(body=[cls], type_ignores=[])), "args", "exec"), namespace)
        self.assertIsNot(namespace["Args"]().agent_config, namespace["Args"]().agent_config)

    def test_custom_midi_reaches_suite_loader(self):
        tree = ast.parse(runner.adapt_source(self.original))
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "get_env")
        function.returns = None
        for arg in function.args.args:
            arg.annotation = None
        function.body = function.body[:1]
        function.body.append(ast.Return(value=ast.Name(id="env", ctx=ast.Load())))
        capture = {}
        namespace = {"suite": types.SimpleNamespace(load=lambda **kw: capture.update(kw))}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])), "loader", "exec"), namespace)
        _, args = runner.read_configuration("smoke", midi=Path("piece.proto"))
        args["midi_file"] = Path(args["midi_file"])
        namespace["get_env"](types.SimpleNamespace(**args))
        self.assertEqual(capture["midi_file"], Path("piece.proto").resolve())
        self.assertEqual(capture["task_kwargs"]["control_timestep"], 0.05)


if __name__ == "__main__":
    unittest.main()
