<!-- rumdl-disable-file MD033 -->

# Agent skills

[![CI checks](https://img.shields.io/github/actions/workflow/status/desbma/agent-skills/ci.yml?label=checks)](https://github.com/desbma/agent-skills/actions)

Personal [coding agent skills](https://agentskills.io/).

---

**This repository contains personal tools that I publish for sharing, documentation and convenience. They may or may not work for your use case, and little effort has been made to support systems and workflows other than the ones I use.**

---

## General

- Skills are agent-agnostic.
- Some skills start agent subprocesses with specific harnesses and models, regardless of the main agent: see [Review agents](#review-agents).

## Content

- [`audit-skill-run`](.agents/skills/audit-skill-run/SKILL.md) (**meta skill**, for improving the other skills): Audit recent runs of a skill from their session transcripts, and propose improvements.
- [`backlog`](backlog/SKILL.md): Track a list of items worked through one at a time, like the fixes from an audit.
- [`challenge-handoff`](challenge-handoff/SKILL.md): Adversarially review a handoff document, investigating as deep as needed, and append to it a single verified path forward with its rationale, or confirm its plan holds.
- [`dot-diagrams`](dot-diagrams/SKILL.md): Generate diagrams, for example to illustrate Markdown docs, from Graphviz `.dot` files.
- [`handoff`](handoff/SKILL.md): Summarize the conversation into one self-contained document per divergent path.
- [`implem-brake`](implem-brake/SKILL.md): Forbid the agent from touching project files until explicitly allowed again, to discuss a change without it jumping to implementation. Invoked manually with `on`/`off`.
- [`resume-handoff`](resume-handoff/SKILL.md): Import a handoff file.
- [`review-auto-loop`](review-auto-loop/SKILL.md): Run waves of parallel chains of reviews with external reviewer agents, to balance thoroughness and speed. The user gets presented a report of all findings after each wave, opening on a summary of the reviewed change, each finding assessed by the main agent, and can choose which to apply (see [Review workflow](#review-workflow)). It runs the following child skills as agent subprocesses:
  - Per-domain review skills:
    - [`review-correctness`](review-correctness/SKILL.md): Look for bugs, logic holes, incomplete changes, hidden quadratic complexity, etc.
    - [`review-readability`](review-readability/SKILL.md): Simplify code, use idiomatic patterns, counter model tendency to write overly verbose code.
    - [`review-tests`](review-tests/SKILL.md): Improve tests, find untested areas or useless tests.
    - [`review-docs`](review-docs/SKILL.md): Find docs or comments that are stale, missing, or breaking written conventions.
  - [`review-judge`](review-judge/SKILL.md): Recommend an action on every item of a review wave.
  - [`summarize-change`](summarize-change/SKILL.md): Describe the changes of a revision as high level prose.
- [`rust-project-maintenance`](rust-project-maintenance/SKILL.md): Run mechanical maintenance tasks for Rust projects, pausing for review after each change.
- [`settle-discussion`](settle-discussion/SKILL.md): Variant of the [`grill-me` skill](https://github.com/mattpocock/skills/blob/170ad48655825783d0193e850e31a9aac957bb95/skills/productivity/grilling/SKILL.md) that keeps the state of the discussion in a decision log file. Ideal for fleshing out an idea into a spec.
- [`web-search`](web-search/SKILL.md): Search the web and get a cited answer, through OpenAI's hosted search tool, for agents like `hax` that have no web search tool.

## Review workflow

`review-auto-loop` drives the other review skills as one pipeline. A wave runs one phase, each domain as a chain of runs: phase A chains `review-correctness` and `review-readability`, phase B chains `review-tests` and `review-docs`. The split keeps the domains that change production code apart from those that follow it, so tests and docs are not reviewed against code a correctness fix from the same wave may still move, except on a change small enough that every chain runs once, where the first wave runs all four domains. Within a chain, each run reads the captures of the runs before it and only raises new items, until a run finds none or the chain reaches its cap. `summarize-change` runs alongside the chains, and its prose opens the wave report.

Once the main agent has assessed every item of a wave, `review-judge`, unless disabled, recommends an action on each. It does not review again: it takes the assessment as settled and rules on the course of action, with encoded priorities — whether the fix goes far enough, whether the defect can be reached, fewer lines in production code and more coverage in tests when two courses tie — and arguments like "the linter would warn" or "a test pins this behaviour" never settle a call on their own.

The user keeps the final say: the recommendation is only each item's default, and they pick item by item. The main agent applies the picks, the user squashes them, then chooses to repeat the wave's domains or move to the other phase. Every default can be overridden along the way: the domains a wave runs, the cap of each chain, and whether a wave is judged at all.

<a href="docs/review-auto-loop-light.svg">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/review-auto-loop-light.svg">
    <img src="docs/review-auto-loop-dark.svg" alt="Review workflow">
  </picture>
</a>

### Review agents

`review-auto-loop` runs these skills as agent subprocesses through [`agent-worker`](https://github.com/desbma/agent-sandbox#agent-worker), which picks the first harness listed that can run them:

| Skill | Model | Fallback | Harness |
| --- | --- | --- | --- |
| `review-correctness` | GPT 6 Astra xhigh | GPT 6.3 Astra high | `hax` |
| `review-readability` | GPT 6.2 Sol high | GPT 6.1 Sol xhigh | `hax` |
| `review-tests` | GPT 6.3 Astra xhigh | GPT 6 Astra xhigh | `hax` |
| `review-docs` | GPT 6.1 Sol high | GPT 6.2 Sol medium | `hax` |
| `summarize-change` | GPT 6.1 Terra low | GPT 6.2 Sol low | `hax` / `pi` |
| `review-judge` | Claude Fable 5.1 xhigh | none | `claude` |

The fallback takes over when the provider still fails after 3 retries, like on an overloaded model.

I run [eval tests](docs/reviewer-evals.md) after each GPT release to update models if needed. The most recent versions are **not** always better.

## License

[MIT](LICENSE).
