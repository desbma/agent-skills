---
name: rust-project-maintenance
description: Execute Rust project maintenance around dependencies, lint lists, etc.
disable-model-invocation: true
---

# Rust project maintenance

This file describes how to run a set of maintenance operations common to several Rust projects.

## Scope

Maintenance can be done according to 3 different scopes:

- _light_: doing only a quick, minimal set of tasks
- _standard_: doing a common set of tasks
- _complete_: doing a full, thorough set of tasks, typically before a release

Decide the scope according to the user's request formulation. If unsure, default to the _standard_ scope.

## Workflow

Execute each task in order, one at a time, and never do work belonging to a later task before reaching it.
When a command run during a task (build, tests, linters...) reports issues that a later task covers, leave them for that task, even if the current task definition says to fix all surfacing issues. For example, do not fix lint warnings before the _Lint list update_ task, as the updated lint list may disable some of the reported lints.
If a task is skipped, or requires no change to the code after being analyzed, simply continue to the next one.
If a task has required some code changes, pause before executing the next task, show a _progress report_ as shown below, followed by a short description of your last changes, and wait for the user to review your work and signal you can continue.
Once all tasks are done, show a final _progress report_.

### Progress report

Show a status output for the user, with the number of tasks already executed or skipped, the total number of tasks, and the status for each task ("done", "skipped", "review", "pending"). Tasks that required no action are considered "done", tasks waiting for user approval to continue are in "review" state.

Follow the output format of the content of this code block:

```text
Maintenance tasks (3/4):
1. ☑ AGENTS.md update [DONE]
2. ☑ Dependencies compatible update [SKIPPED]
3. ☑ Cargo audit [REVIEW]
4. ☐ Lint list update
```

Note that `[PENDING]` is omitted for pending tasks.

## Task list

Before starting your work, check that the current repository is a Rust project, and if not, say so to the user, it is likely an error.
The list of tasks to execute for each scope follows. Refer to the task definition part for detailed instructions for each task.

### _Light_ scope

- Pre commit hook removal
- AGENTS.md update
- Cargo audit
- Lint list update

### _Standard_ scope

- Pre commit hook removal
- AGENTS.md update
- Dependencies compatible update
- Cargo audit
- MSRV check
- Lint list update

### _Complete_ scope

- Pre commit hook removal
- AGENTS.md update
- Dependencies breaking update
- Cargo audit
- MSRV check
- Lint list update
- GitHub actions update
- Changelog template update
- Release script update

## Task definition

### Pre commit hook removal

Pre-commit files:

- `.git/hooks/pre-commit`
- `.pre-commit-config.yaml`

Skip this task if none of these files exist, remove them if they do.

### AGENTS.md update

Skip this task if the current project has no `AGENTS.md` file in the root directory.

Compare the current repository `AGENTS.md` file with the reference template at `https://github.com/desbma/cargo-template/blob/master/AGENTS.md`. The goal is to copy relevant points from the reference to the local file, and to drop local points your global instructions or the project files already cover. Do not blindly copy the content, follow these rules:

- if a bullet point from the "Code Style" part is present in the reference, but not in the local file, add it locally
- if a bullet point from the "Code Style" part is present in the reference, and overlaps with the meaning of a rule in the local file, keep the most restrictive one
- if an instruction from any part of the local file is absent from the reference, and your global user instructions, loaded from outside the repository, already cover it at least as strictly, remove it
- ignore differences that can be explained by local project specifics (e.g. workspace with multiple packages...)
- if a command from the "Build & Test" part seems more thorough in the reference than in the local file (e.g. runs Clippy or tests with more features, passes more flags to `cargo fmt`...), **and** it makes sense to use such command locally (for example it is not needed to run `cargo test --all-features` if local project has no features), then replace it locally
- remove from the local file, even if the reference has it, anything `Cargo.toml` already states (MSRV, edition, dependencies, lint configuration) and basic Cargo commands (`cargo build --release`, `cargo test <test_name>`); keep commands that select features or targets, or set formatting options. If a point also says something else, remove only the redundant part
- once done updating `AGENTS.md`, run build, check and formatting commands, and fix any surfacing issues

### Dependencies compatible update

Run:

```bash
cargo upgrade
cargo update --config 'resolver.incompatible-rust-versions="fallback"'
cargo check
```

Fix any compilation errors reported by `cargo check`. If the project supports different feature combinations or platforms (check this by looking for example at the CI jobs), run `cargo check` for all configurations you can, for example `cargo check --target x86_64-pc-windows-gnu --features foo`. Then run the project's other test/lint/format commands, if any, and fix errors that surface.

### Dependencies breaking update

Run the _Dependencies compatible update_ task, using `cargo upgrade -i --ignore-rust-version` and `cargo update --config 'resolver.incompatible-rust-versions="allow"'`, and follow the same checks.
Dependency upgrades may raise the MSRV; the _MSRV check_ task updates `rust-version` accordingly.
You will likely need to do some adjustments to the code to accommodate the breaking changes.

In the description of your changes for this task, list each dependency that `cargo upgrade` moved to a semver-incompatible version, with its old and new versions and a link to its changelog, or to its release notes if it has no changelog file.

### Cargo audit

Run `cargo audit` and fix all reported warnings:

- replace abandoned dependencies by mature and maintained ones, similar in scope
- consider the recommended actions for security issues (version bump, feature to disable...)

### MSRV check

Skip this task if the current project has no `package.rust-version` attribute set in `Cargo.toml`.

Run `cargo msrv verify`. Update reported MSRV if it is incorrect, using `cargo msrv` to find the correct value.

### Lint list update

Compare the current lint configuration from `lints.*` or `workspace.lints.*` sections in `Cargo.toml` file with the reference template at `https://github.com/desbma/cargo-template/blob/master/Cargo.toml`.
Copy the reference lint configuration locally, including comments, but respect lints that were intentionally disabled:

- by being already present in the list commented out
- by being set to `allow` (leave such lines)

Ask the user, for each lint set locally to `warn` or `deny` and absent from the reference, whether to remove it.

If `Cargo.toml` sets a `rust-version`, run `cargo +<rust-version> check`, installing the toolchain if needed, and remove the copied entries it warns about, such as an `unknown lint` or an `unused manifest key` under `lints`. List them as skipped in the description of your changes.

Also copy the `https://github.com/desbma/cargo-template/blob/master/clippy.toml` reference file locally if it is missing or less complete than the reference.

Then run Clippy on the local project, covering all code (including tests and features not enabled by default), and fix any warnings that surface, either by running `cargo fix`, by updating the code to fix the root cause, or by ignoring it locally.

### GitHub actions update

Skip this task if the local repository does not have GitHub actions files.

Steps:

- for each workflow in `https://github.com/desbma/cargo-template/tree/master/.github/workflows`, if it exists locally, compare them and consider updating the local version:
  - if a job exists in the reference action, but does not make sense locally (MSRV check when the local project declares no MSRV) => ignore it
  - for the `release` workflow, only update jobs existing locally, do not add new ones
  - do not make changes that affect the output (e.g. compilation toolchains, library packages installed)
  - ignore the `untemplate` line noise, it is an artifact of the `cargo-generate` use
  - if a check is in the reference action, and not in the local one, or is more thorough in the reference (e.g. runs Clippy on test code and the local project has tests) **and** it makes sense to use such command locally (for example it is not needed to run `cargo test --all-features` if local project has no features) => add it
- run `pinact run -u --min-age 10` to update GitHub actions versions, and pin them with hashes

### Changelog template update

Skip this task if the current project has no `CHANGELOG.md` file in the root directory.

Compare the current Git Cliff configuration from the `cliff.toml` file with the reference template at `https://github.com/desbma/cargo-template/blob/master/cliff.toml`. Update the local version, ignoring obviously local-specific elements like project URL, or changelog header.

### Release script update

Skip this task if the current project has no `release` script in the root directory.

Compare the current `release` script file with the reference template at `https://github.com/desbma/cargo-template/blob/master/release`. Update the local version, ignoring obviously local-specific elements like:

- changelog update if the local project has no changelog
- different base version for the changelog
- different version convention (e.g. CalVer vs SemVer)
- beta version naming replacements if the local project has no beta version
