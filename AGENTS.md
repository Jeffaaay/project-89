# Project 89

Limit public documentation, metadata, examples and commit messages to Project 89 and its technical work. Keep internal creative notes outside the repository.

## One integration line and two mechanical studies

Project 89 is a piano robotics project using OpenArm 2.0 and custom hands. The GitHub repository is [Jeffaaay/project-89](https://github.com/Jeffaaay/project-89). Keep the slug until an explicit remote rename.

Keep P0–P5 in README.md, performance criteria in BASELINES.md, interfaces in BUILD.md and source pins in upstreams.lock.json. Preserve historical results, including the test geometry for each arm load case, and the optional fault-injection research. Lower body work remains deferred.

| Scope | Branch | Owned files |
|---|---|---|
| Arm actuators and transmissions | `research/arm-drive` | [hardware/arm-drive/](hardware/arm-drive/README.md) |
| Compact hand mechanics and internal drives | `research/compact-hand` | [hardware/hand/](hardware/hand/README.md) |

Read the relevant brief first. Use independent checkouts when working concurrently. Each study owns its own CAD, test scripts, measured parameters, results and failure notes. Keep the archived loads and benchmark rows immutable. Add candidate results alongside them. Work on a shared interface by proposing a change in the study directory, including units, origin, sign conventions and a test. Keep separate the STS calibration model, ORCA v2 arm assembly, and Shadow reference.

Integration on `main` owns the root documents, source pins, shared models, simulation, training, evaluation and merge decisions. Change one subsystem at a time before testing both. Each handoff includes the base commit, changed files, reproduction command, test denominator, failures, unknowns and the next decision. Document proposed experiments separately from executed ones. Do not launch a second study from another study branch.

## Evidence and engineering contracts

- Preserve existing CAD, material/FEA data, negative results and offline inference artifacts. No source/document update constitutes a physical assembly or trained result.
- Original J4/J6 same-shape PLA failed the recorded stiffness screen. An idealized closed section, rigid-body simulation or shell preview does not validate a manufactured structure.
- Keep geometry/material experiments separate; changing the research task does not authorize silent CAD redesign, altered result hashes, procurement or hardware actuation.
- Custom hands need explicit actuator, joint, fingertip, wrist, mass/inertia, limit, timing and sensor contracts. Equal action dimensions do not establish compatibility with Shadow Hand or OpenArm policies.
- Shell mass, collision clearance, cooling and view changes require remeasurement; distinguish structural components from cosmetic covers.
- Record source revisions, configuration, song hash, seeds, failed/interrupted runs and evaluation denominators. Mark unmeasured quantities as unknown.
- Motor current or model torque is not a measured fingertip force; encoder kinematics is not independent absolute position validation.
- Do not change baseline metrics or data exclusions after seeing final test results.

## RoboPianist baseline

Use experiments/robopianist as the single executable entry. It includes source pins, baseline versus smoke profiles, a dry-run-first launcher, local records, retained videos/checkpoint hooks and host tests.

Source pins are not a validated dependency lock. Distinguish static/host tests, MuJoCo simulation, RL training and real robot results. The full-length evaluation score has not been frozen. Do not claim this current-code baseline is byte-identical to the 2023 paper: discount, activation, physics timestep and missing-fingering reward differ.

The adapter preserves sac.py and task rewards while fixing train/eval timestep mixing, dataclass default compatibility and output retention. Record adaptations in NOTICE and run snapshots. Checkpoints do not include replay/environment state and are not exact training-resume snapshots.

## Documentation and publication

- Paper interpretation belongs in Jeffaaay/robotics-research-notes/robopianist; runnable project configuration stays here. Avoid duplicate plans and copied upstream repositories.
- Preserve OpenArm and RoboPianist attribution and licenses. The project is an integration/custom-hand/shell and experimentation effort, not authorship of their mechanisms or algorithms.
- Keep project files few and useful. Store large datasets, media, environments and raw upstream assets outside this repository; record sources and hashes.
- Public updates must not reproduce private email/chat links, delivery details or purchase records. Use public technical requirements and evidence summaries; do not republish private history by copying an old document wholesale.
- For routine Project 89 updates, commit the requested changes, push the relevant branch without force and check the remote commit before reporting completion. Respect explicit local-only instructions and keep unrelated changes out of the push.
- Follow the user's existing authorization for routine repository work; source/docs changes alone do not authorize purchases, manufacturing or motor activation.
