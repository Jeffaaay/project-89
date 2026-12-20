# SPDX-License-Identifier: Apache-2.0
"""Pinned RoboPianist launcher. No training or file writes without --execute."""

import argparse
import ast
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import traceback
import types


HERE = Path(__file__).resolve().parent


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError("Pinned upstream source does not match the adaptation: " + old[:80])
    return source.replace(old, new, 1)


def adapt_source(source):
    source = replace_once(
        source,
        "from dataclasses import dataclass, asdict\n",
        "from dataclasses import dataclass, asdict, field\n",
    )
    source = replace_once(
        source,
        "    agent_config: sac.SACConfig = sac.SACConfig()\n",
        "    agent_config: sac.SACConfig = field(default_factory=sac.SACConfig)\n",
    )
    source = replace_once(
        source,
        '    environment_name: str = "RoboPianist-debug-TwinkleTwinkleRousseau-v0"\n',
        '    environment_name: str = "RoboPianist-debug-TwinkleTwinkleRousseau-v0"\n'
        '    midi_file: Optional[Path] = None\n'
        '    checkpoint_interval: int = 100_000\n',
    )
    source = replace_once(
        source,
        "        environment_name=args.environment_name,\n",
        "        environment_name=args.environment_name,\n"
        "        midi_file=args.midi_file,\n",
    )
    source = replace_once(
        source,
        "    experiment_dir.mkdir(parents=True)\n",
        "    experiment_dir.mkdir(parents=True, exist_ok=True)\n",
    )
    source = replace_once(
        source,
        "                timestep = eval_env.reset()\n"
        "                while not timestep.last():\n"
        "                    timestep = eval_env.step(agent.eval_actions(timestep.observation))\n",
        "                eval_timestep = eval_env.reset()\n"
        "                while not eval_timestep.last():\n"
        "                    eval_timestep = eval_env.step(agent.eval_actions(eval_timestep.observation))\n",
    )
    source = replace_once(
        source, "            eval_env.latest_filename.unlink()\n", ""
    )
    source = replace_once(
        source,
        "\n\nif __name__ == \"__main__\":\n",
        "\n        if i % args.checkpoint_interval == 0 or i == args.max_steps:\n"
        "            save_agent_checkpoint(agent, experiment_dir, i)\n"
        "\n\nif __name__ == \"__main__\":\n",
    )
    ast.parse(source)
    return source


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def json_value(value):
    if isinstance(value, Path):
        return str(value)
    if hasattr(value, "item"):
        return value.item()
    return str(value)


def write_json(path, value):
    Path(path).write_text(
        json.dumps(value, ensure_ascii=False, indent=2, default=json_value) + "\n",
        encoding="utf-8",
    )


def git_output(root, *args):
    return subprocess.check_output(
        ["git", "-C", str(root), *args], text=True, stderr=subprocess.STDOUT
    ).strip()


def check_checkout(root, expected):
    if git_output(root, "rev-parse", "HEAD") != expected:
        raise ValueError(f"Wrong source revision: {root}; expected {expected}")
    if git_output(root, "status", "--porcelain", "--untracked-files=no", "--ignore-submodules=all"):
        raise ValueError(f"Tracked source changes found: {root}")


def read_configuration(profile, seed=None, midi=None):
    config = json.loads((HERE / "profiles.json").read_text(encoding="utf-8"))
    if profile not in config["profiles"]:
        raise ValueError(f"Unknown profile: {profile}")
    args = dict(config["task"]) | dict(config["learner"])
    args.update(config["profiles"][profile])
    if seed is not None:
        args["seed"] = seed
    if type(args["seed"]) is not int or not 0 <= args["seed"] < 2**32:
        raise ValueError("seed must be an integer from 0 to 4294967295 for NumPy")
    args["midi_file"] = str(midi.resolve()) if midi else None
    for key in (
        "max_steps", "warmstart_steps", "batch_size", "replay_capacity",
        "log_interval", "eval_interval", "checkpoint_interval",
    ):
        if not isinstance(args[key], int) or args[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")
    if args["batch_size"] > args["replay_capacity"]:
        raise ValueError("batch_size exceeds replay_capacity")
    if args["max_steps"] <= args["warmstart_steps"]:
        raise ValueError("Run would stop before learning starts")
    return config, args


def save_agent_checkpoint(agent, experiment_dir, step):
    from flax import serialization
    target = experiment_dir / f"agent-{step:09d}.msgpack"
    temporary = target.with_suffix(".tmp")
    temporary.write_bytes(serialization.to_bytes(agent))
    temporary.replace(target)
    write_json(
        experiment_dir / "latest-checkpoint.json",
        {"step": step, "file": target.name, "sha256": file_hash(target),
         "exact_training_resume": False},
    )


def load_training_module(rl_root, source):
    sys.path.insert(0, str(rl_root))
    name = "_cadenza_pinned_robopianist_train"
    module = types.ModuleType(name)
    module.__file__ = str(rl_root / "train.py")
    sys.modules[name] = module
    module.save_agent_checkpoint = save_agent_checkpoint
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("baseline", "smoke"), default="smoke")
    parser.add_argument("--rl-root", type=Path)
    parser.add_argument("--env-root", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--midi", type=Path)
    parser.add_argument("--allow-cpu", action="store_true")
    parser.add_argument("--execute", action="store_true")
    cli = parser.parse_args()
    try:
        config, arguments = read_configuration(cli.profile, cli.seed, cli.midi)
    except ValueError as error:
        parser.error(str(error))
    summary = {
        "mode": "execute" if cli.execute else "dry-run",
        "profile": cli.profile,
        "sources": config["sources"],
        "args": arguments,
        "agent_config": config["agent"],
        "output_dir": str(cli.output_dir) if cli.output_dir else None,
        "custom_midi": bool(cli.midi),
        "status": "No simulation/training was run by this preview.",
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not cli.execute:
        return 0
    if sys.platform not in ("linux", "darwin"):
        parser.error("Execute in Linux/WSL2 or macOS; native Windows is unvalidated.")
    if not cli.rl_root or not cli.env_root or not cli.output_dir:
        parser.error("--execute requires --rl-root, --env-root and --output-dir")
    rl_root = cli.rl_root.resolve()
    env_root = cli.env_root.resolve()
    output = cli.output_dir.resolve()
    if output.exists():
        parser.error("Output directory already exists; select a fresh run directory.")
    if cli.midi and not cli.midi.is_file():
        parser.error("Custom MIDI/NoteSequence file does not exist.")
    check_checkout(rl_root, config["sources"]["rl"]["commit"])
    check_checkout(env_root, config["sources"]["environment"]["commit"])
    menagerie = env_root / "third_party" / "mujoco_menagerie"
    check_checkout(menagerie, config["sources"]["menagerie"]["commit"])
    original = (rl_root / "train.py").read_text(encoding="utf-8")
    adapted = adapt_source(original)
    output.mkdir(parents=True)
    write_json(output / "status.json", {"status": "preflight"})
    (output / "profiles.snapshot.json").write_text(
        (HERE / "profiles.json").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (output / "train.adapted.py").write_text(adapted, encoding="utf-8")
    (output / "run.snapshot.py").write_text(
        Path(__file__).read_text(encoding="utf-8"), encoding="utf-8"
    )
    write_json(output / "request.json", summary)
    old_log = None
    training = None
    try:
        for key, value in config["environment_variables"].items():
            os.environ[key] = value
        os.environ["WANDB_DIR"] = str(output)
        os.environ.setdefault("MUJOCO_GL", "egl" if sys.platform == "linux" else "glfw")
        import robopianist
        if Path(robopianist.__file__).resolve() != env_root / "robopianist" / "__init__.py":
            raise ValueError("Imported robopianist is not the selected editable checkout.")
        import jax
        devices = [str(d) for d in jax.devices()]
        if not cli.allow_cpu and not any(d.platform == "gpu" for d in jax.devices()):
            raise ValueError("No JAX GPU found; resolve CUDA or explicitly choose --allow-cpu.")
        training = load_training_module(rl_root, adapted)
        import importlib.metadata
        versions = {}
        for name in ("jax", "jaxlib", "mujoco", "dm_control", "flax", "optax",
                     "tyro", "wandb", "dm_env_wrappers", "numpy"):
            versions[name] = importlib.metadata.version(name)
        freeze = subprocess.check_output([sys.executable, "-m", "pip", "freeze"], text=True)
        (output / "requirements.runtime.txt").write_text(freeze, encoding="utf-8")
        write_json(output / "runtime.json", {
            "python": sys.version, "platform": platform.platform(),
            "devices": devices, "packages": versions, "gl": os.environ["MUJOCO_GL"],
            "upstream_train_sha256": file_hash(rl_root / "train.py"),
            "adapted_train_sha256": file_hash(output / "train.adapted.py"),
        })
        arguments["root_dir"] = str(output.parent)
        arguments["name"] = output.name
        arguments["mode"] = "disabled"
        arguments["project"] = "cadenza-robopianist"
        arguments["tqdm_bar"] = True
        arguments["record_resolution"] = tuple(arguments["record_resolution"])
        if cli.midi:
            arguments["midi_file"] = cli.midi.resolve()
            from robopianist.music.midi_file import MidiFile
            midi = MidiFile.from_file(cli.midi.resolve())
            write_json(output / "midi.json", {
                "file": str(cli.midi.resolve()), "sha256": file_hash(cli.midi),
                "has_fingering_by_upstream_heuristic": midi.has_fingering(),
                "note_count": midi.n_notes, "duration_seconds": midi.duration,
                "fingering_semantics_manually_verified": False,
            })
        args = training.Args(
            **arguments,
            agent_config=training.sac.SACConfig(**config["agent"]),
        )
        write_json(output / "resolved-args.json", dataclasses.asdict(args))
        old_log = training.wandb.log

        def log_local(data, step=None, **kwargs):
            values = {k: v for k, v in data.items() if k != "video"}
            with (output / "metrics.jsonl").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps(
                    {"step": step, "metrics": values},
                    default=json_value, ensure_ascii=False,
                ) + "\n")
            return old_log(data, step=step, **kwargs)

        training.wandb.log = log_local
        write_json(output / "status.json", {"status": "running"})
        training.main(args)
        write_json(output / "status.json", {
            "status": "completed", "environment_steps": args.max_steps,
            "profile": cli.profile,
            "meaning": "Configured run completed; musical success requires evaluation.",
        })
    except BaseException as error:
        write_json(output / "status.json", {
            "status": "failed_or_interrupted", "error": repr(error),
            "traceback": traceback.format_exc(),
        })
        raise
    finally:
        if old_log is not None:
            training.wandb.log = old_log
        if training is not None:
            training.wandb.finish()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
