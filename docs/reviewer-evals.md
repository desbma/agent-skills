<!-- rumdl-disable MD024 -->

# Reviewer evals

Model, effort and skill changes of the agents `review-auto-loop` runs, newest first, each with the evaluation behind it. Revisions are jj change ids.

When an agent switches to a new model, the previous model, at its last effort level, becomes its fallback. An effort change alone leaves the fallback unchanged.

## Terms

- Runs, chains, waves, the assessor and the judge are those of the [review workflow](../README.md#review-workflow).
- **Item**: one issue a reviewer run raises, with a severity and a proposed change.
- **Applied**: items the user applied, as proposed or with changes.
- **Claims that do not hold**: items whose claim the assessor found false.
- **Declined**: items the assessor proposed to decline.
- **Accepted**: items the assessor proposed to apply, as proposed or with changes, and the judge did not overturn.
- **hax** and **pi**: the harnesses running the GPT agents. hax compacts a run's context into a summary at 85% of the model's context window.

## Replay bench

Rules for replaying past revisions under the reviewer configurations to compare, learned from the 2026-10-18, 2026-11-28 and 2026-12-12 evals:

1. **Repositories**: replay revisions of shh, sacad, agent-sandbox and private repositories. A bench on this repository's revisions alone was discarded on 2026-11-28 as unrepresentative.
2. **Isolation**: give each replayed revision a new change id with `jj duplicate`, and keep the original change id out of every path the reviewer can see. On 2026-10-18, 7 of 20 runs read the original reviews, found through directory names.
3. **Revisions**: replay the state first reviewed in the domain, from chains whose items the user all decided, so each revision has past decisions to anchor the judging.
4. **Runs**: 2 per configuration and revision, since runs of one configuration vary a lot.
5. **Anchors**: an issue the user decided on the same change keeps that decision. This favours the model that first reviewed the change, so also report the figures over issues judged on the criteria alone: on 2026-11-28, they cut GPT 6.2 Sol's docs lead from 0.78 to 0.13 worthwhile items per run.
6. **Criteria** for issues without past decision, drawn from the user's past decisions:
   - Verdicts:
     - worth applying: the user would apply it, as proposed or with changes
     - not worth the time: a nitpick, or a change the user would decline
     - wrong: the claim does not hold against the code, or the proposed change breaks behavior
   - Readability, not worth the time:
     - refactors code the change did not touch, or reaches beyond the change's purpose
     - merges tests into a table or shared fixture, or trims test fixtures, for a small saving
     - breaks a convention the surrounding code follows
     - adds a helper or indirection that saves a few lines
     - undoes a choice the change makes on purpose, as its description, comments or tests show
     - optimizes code where the cost does not matter
   - Readability, worth applying: cuts code the change added, like duplication it introduced, a branch or parameter nothing needs, or a hand-rolled version of a standard call, fixes a name or shape that misleads, or aligns the change with a convention it departs from, for a gain worth a commit.
   - Docs, worth applying:
     - documentation contradicts the code, or describes something the change removed
     - the change introduced something a reader could not tell from its name, its signature or the code beside it, and no documentation says it
     - text the change added breaks a comment and docstring rule of the user's instructions or of the repository's `AGENTS.md`
   - Docs, not worth the time:
     - adds a qualifier, a precision or a case the reader does not need to text that is not false
     - lengthens documentation that is correct, or rewords it without making it shorter or plainer
     - documents what a name or signature already says
     - targets text the change did not touch and did not make false
7. **Skill variants**: judge their items in the same pool as the configurations they compare against, and record their text in the entry.
8. **Execution**: run the reviewers in parallel, and report quota use as a share of the weekly subscription.
9. **Builds**: build every workspace before its runs, as production reviewers find the tests already compiled. On 2026-12-12, 39 runs that waited minutes on cold builds were discarded, as the wait may make a reviewer run fewer tests or stop early. Share build artifacts between workspaces only for registry dependencies: cargo takes copied artifacts of the workspace's own packages as fresh for another revision's sources.

Metrics, per run, averaged over every run of a configuration, runs without items included:

- **Items**: the items the run raised.
- **Worthwhile**: the distinct issues worth applying the run raised.
- **Noise**: the run's items judged not worth the time or wrong.
- **Reach**: of all the issues worth applying on the domain's revisions, found by any run including those of skill variants, the share a configuration raised in at least one of its runs. It drops when added runs find new issues.
- **Cost**: the run's price at API rates, from its hax session.

## 2026-12-25

- **Agent**: docs reviewer.
- **Trigger**: the user, wanting the docs review to propose rewording "common llm slop wording", like "a xxx of its own", and unsure how to detect it "since the review will be made by a similar slop machine".
- **Method**: not the replay bench. Each fixture was one revision adding real files of shh, with two planted factual errors, and real target phrases chosen before the runs. Two runs per configuration, on the same 3 files unless stated. The rewrites were not judged worthwhile or noise.
- **Results**, for the "Wording" section of `review-docs/SKILL.md` under several openings:
  - Phrase A is "A path below another one gets no mount of its own", phrase B "Get the process whose directory a path is an entry of, in the procfs below a root or the host's". The columns count the runs reporting each, then give each run's wording rewrites, and the costs in increasing order.

    | Opening | Reviewer | A | B | Rewrites | Cost |
    | --- | --- | --- | --- | --- | --- |
    | no section | GPT 6.1 Sol high | 0 of 2 | 0 of 2 | 0, 0 | $0.24, $0.25 |
    | check one sentence at a time | GPT 6.1 Sol high | 0 of 2 | 0 of 2 | 1, 2 | $0.23, $0.26 |
    | check one sentence at a time | GPT 6.1 Sol xhigh | 0 of 2 | 1 of 2 | 2, 1 | $0.34, $0.38 |
    | print all sentences, then check | GPT 6.1 Sol high | 0 of 2 | 1 of 2 | 5, 2 | $0.35, $0.35 |
    | write a verdict per sentence | GPT 6.1 Sol high | 2 of 2 | 1 of 2 | 14, 8 | $0.37, $0.52 |
    | write a verdict per sentence | GPT 6.2 Sol high | 1 of 2 | 1 of 2 | 15, 23 | $0.48, $0.52 |
    | write a verdict per sentence | GPT 6.2 Sol xhigh | 2 of 2 | 1 of 2 | 25, 6 | $0.60, $0.65 |
    | write a verdict per sentence | GPT 6.3 Astra low | 0 of 2 | 1 of 2 | 6, 5 | $0.87, $1.03 |
    | write a verdict per sentence | GPT 6.3 Astra medium | 0 of 2 | 1 of 2 | 9, 11 | $0.98, $1.02 |

  - Given only the section and 8 comments to rule on one by one, GPT 6.1 Sol high reported A and B in 3 of 3 runs. The session logs of the "print all sentences" runs show reviewers that listed and read every comment, then wrote the review without ruling on each.
  - On 3 other files, with a verdict per sentence, GPT 6.1 Sol high reported both noun chains chosen as targets in 2 of 2 runs, and "gets no mount of its own" in none, with 16 and 23 rewrites.
  - Every run on these 6 files found both planted errors, and none reported the phrases listed as legitimate, like "the caller's own thread group".
- **Decision**: "Wording" section added to `review-docs/SKILL.md` in `otzssyqr`, with a verdict per sentence and all rewrites in a single item, approved by the user. Model and effort unchanged. The user takes or leaves that item as a whole, and relies on the assessor and the judge to correct its rewrites.

## 2026-12-12

- **Agent**: correctness and tests reviewers.
- **Trigger**: release of GPT 6.3 Astra; the user: "should we switch some review domains to astra 6.3 ?", then, on the noise of its xhigh runs: "what about thinking levels ? we had cases before where lowering it made the model less noisy".
- **Method**: the replay bench on 20 correctness and 20 tests revisions, each domain with 10 of shh, 3 of sacad, 3 of agent-sandbox and 4 of a private repository, all first reviewed by GPT 6 Astra xhigh. 7 correctness and 4 tests revisions had no past item. One run per configuration and revision, to fit the quota the user set: the GPT 6 Astra xhigh figures are the revisions' first production runs, and GPT 6.3 Astra ran at xhigh, then at high. The 11 tests revisions first reviewed in a later wave got the earlier waves' reports as previous reviews. Judged by Claude Opus 5.5 subagents, the high runs in a second round against the issues of the first.
- **Results**, per run, with the share of items that are worthwhile issues:

  | Domain, reviewer | Items | Worthwhile | Share | Noise | Reach | Cost |
  | --- | --- | --- | --- | --- | --- | --- |
  | correctness, GPT 6 Astra xhigh | 1.20 | 0.75 | 62% | 0.45 | 56% | $1.88 |
  | correctness, GPT 6.3 Astra xhigh | 6.00 | 1.25 | 21% | 4.75 | 93% | $2.67 |
  | correctness, GPT 6.3 Astra high | 4.15 | 1.00 | 24% | 3.15 | 74% | $1.53 |
  | tests, GPT 6 Astra xhigh | 1.90 | 1.40 | 74% | 0.50 | 61% | $1.52 |
  | tests, GPT 6.3 Astra xhigh | 4.40 | 2.15 | 49% | 2.25 | 93% | $2.09 |
  | tests, GPT 6.3 Astra high | 3.85 | 1.75 | 45% | 2.10 | 76% | $1.20 |

  - GPT 6 Astra's items are the past items themselves, so the user's decisions judged all of them. Over issues judged on the criteria alone, GPT 6.3 Astra xhigh adds 0.50 worthwhile correctness issue per run, 4 of its 10 such issues on one revision and following from a fix the user applied, and 0.90 tests issue per run.
  - On the 7 correctness revisions without past item, GPT 6.3 Astra xhigh raised 4.71 items per run for 0.29 worthwhile issue.
  - GPT 6.3 Astra xhigh wrote a median of 10,383 output tokens per run, against 5,382 for GPT 6 Astra xhigh. At high, correctness noise fell by a third and worthwhile issues by a fifth, while tests noise barely moved and worthwhile issues fell by 0.40 per run. One worthwhile issue of the high runs was missing from the other two configurations.
  - Median duration: 3.7 min for the production runs, 6.8 min on correctness and 5.5 min on tests for GPT 6.3 Astra xhigh, 3.2 and 2.2 min at high.
  - The xhigh runs took the weekly quota from 10% to 19%, the high runs from 19% to 23%. The 39 discarded cold-build runs had used about 10% before.
- **Decision**: tests reviewer from GPT 6 Astra xhigh to GPT 6.3 Astra xhigh in `tuynxqvt`, the session's recommendation, which the user took to "see with usage". Correctness reviewer stays on GPT 6 Astra xhigh, as the session proposed.

## 2026-11-28

- **Agent**: judge.
- **Trigger**: the session's count of the user's overrides in past wave reports, made for the 2026-11-28 reviewer evals, showed far more of them under Fable 5.2 than under Fable 5.1.
- **Method**:
  1. Overrides in the decided wave reports of every project, 370 waves and 2,109 items: items the user decided against their default action, the judge's recommendation, or the assessor's proposal in an unjudged wave. The judge model comes from the report header.
  2. Judge-only replay of a skill variant on Claude Fable 5.2 xhigh, on the 11 shh and sacad waves holding an override of a judge reversal. Each wave's inputs were rebuilt from the reads of its original judge session, so its wave report holds neither the judge's verdicts nor the user's decisions, and its workspace was put on the reviewed commit. The variant was installed as a project skill in each workspace, since `claude` looks for none above the git root. Each item's new default action was compared with the user's decision. One wave was also rerun with the current skill. Runs used the 5-minute prompt cache.
- **Results**:

  | Domain, reviewer | Judge | Chains | Overrides per chain |
  | --- | --- | --- | --- |
  | readability, GPT 6.1 Sol xhigh | Fable 5.1 | 22 | 0.05 |
  | readability, GPT 6.1 Sol xhigh | Fable 5.2 | 46 | 0.24 |
  | readability, GPT 6.2 Sol xhigh | Fable 5.2 | 47 | 0.34 |
  | docs, GPT 6.1 Sol high | Fable 5.1 | 74 | 0.03 |
  | docs, GPT 6.1 Sol high | Fable 5.2 | 36 | 0.06 |

  - Correctness went from 0.04 to 0.06 overrides per chain under Fable 5.2, tests from 0 to 0.04. The judge skill was the same under both models, apart from the line-delta format.
  - Fable 5.2 reversed an assessor's decline on 50 of its 852 items, and the user declined 19 of them. Fable 5.1 did on 16 of its 1,252 items, and the user declined 1.
  - On declines resting on scope, the code predating the change: Fable 5.1 reversed 5 of 30, all kept by the user. Fable 5.2 reversed 32 of 59, 13 overridden, most often arguing that predating the change only decides which commit holds the fix.
  - The reversals the user overrode were mostly new shared abstractions over distinct things, like a constructor for 11 table entries or a macro over 5 parsers, conventions or past decisions of the user overruled, and widenings to code outside the diff. Those the user kept were mostly simplifications of older code adding nothing new.
  - Skill variant of `review-judge/SKILL.md`: "Keeping the change within the reviewed diff never justifies dropping a real improvement. It may mean splitting the work across several commits, and a recommendation may say so." replaced by:

    ```markdown
    A decline resting on scope, the code predating the change, which only touched it in passing, stands when the item is a refactor. Reverse it only for a defect, or to delete dead code or duplicated tests without adding anything in their place.
    ```

    and added after the list of arguments that never suffice to drop an improvement:

    ```markdown
    A convention the codebase follows throughout, or a decision the user made, such as an approved design or a rule they asked for, is not of that kind: it stands unless you show the code does not follow it.

    Nor is any of these ever sufficient on its own to apply an item, or to widen it:

    - *it removes N lines* — line count breaks ties between fixes; it does not make a change worth doing over leaving the code as it is.
    - *it can go in a separate commit* — a separate commit is still work the user reviews and schedules.
    - *the same shape sits elsewhere* — an objection that the item would make one site the odd one out is not a reason to change every site.
    ```

    Over the 64 decided items of the 11 waves:

    | Fable 5.2 verdicts | Judge said apply, user declined | Judge said decline, user applied |
    | --- | --- | --- |
    | Original, current skill | 18 | 0 |
    | Replay, skill variant | 3 | 9 |

    The variant removed all 15 overridden reversals, and lost 9 of the 11 reversals the user kept. The 3 remaining overrides were items the assessor proposed to apply. The rerun with the current skill reversed its wave's decline again.
  - Cost at API prices, with the 1-hour prompt cache of production runs: Fable 5.1 $1.48 per run (median) and $0.29 per item, Fable 5.2 $1.87 and $0.33. Fable 5.1 costs 25% more per token and uses about half as many. The 11 variant runs cost $15, and took the 5-hour quota window from 38% to 71% and the weekly quota from 37% to 40%: by these readings, Fable 5.2 weighs about 4 times more per dollar than Claude Opus 5.5 in the 5-hour window.
- **Decision**: judge from Claude Fable 5.2 xhigh to Claude Fable 5.1 xhigh in `ywzsryuo`, with the skill unchanged, on the session's proposal to revert without a further test, approved by the user. The skill variant was dropped.

## 2026-11-28

- **Agent**: readability reviewer.
- **Trigger**: the user: "compared to 6.1 it has more valid items I think, but it may also have some noise we could reduce by changing effort level or skill instructions".
- **Method**: the replay bench on 20 readability revisions: 10 of shh, 3 of sacad, 2 of agent-sandbox and 5 of a private repository, 9 first reviewed by GPT 6.1 Sol xhigh and 11 by GPT 6.2 Sol xhigh. Judged by Claude Opus 5.5 subagents at xhigh effort. The GPT 6.2 Sol medium runs and the skill variant runs were judged in a second round, against the issues of the first. One judge also read later code of its repository for issues without past decision.
- **Results**:

  | Reviewer | Items | Worthwhile | Noise | Reach | Cost |
  | --- | --- | --- | --- | --- | --- |
  | GPT 6.1 Sol xhigh | 1.90 | 1.10 | 0.80 | 44% | $0.21 |
  | GPT 6.2 Sol xhigh | 4.17 | 1.93 | 2.25 | 79% | $0.43 |
  | GPT 6.2 Sol high | 3.73 | 1.95 | 1.77 | 73% | $0.36 |
  | GPT 6.2 Sol medium | 3.00 | 1.48 | 1.51 | 56% | $0.23 |

  - High matches xhigh on worthwhile items per run for less noise and cost, with a reach of 73% against 79%. Medium loses a quarter of the worthwhile items.
  - Skill variant, adding to `review-readability/SKILL.md`:

    ```markdown
    Target the code the revision adds or modifies. An item may extend to code outside the revision when its change requires it, but never targets that code alone.

    Stay on code: documentation, comments and docstrings included, is covered by the docs review domain.
    ```

    Noise sorted by keywords of the judges' reasons, at high: comment and docstring rewording fell from 0.23 to 0.05 per run, refactors outside the change went from 0.50 to 0.55, test restructuring rose from 0.57 to 0.82. Total noise went from 1.77 to 1.82 at high, and from 1.51 to 1.65 at medium.
- **Decision**: readability reviewer from GPT 6.2 Sol xhigh to GPT 6.2 Sol high in `ozwwlkyn`, with the skill unchanged, approved by the user.

## 2026-11-28

- **Agent**: docs reviewer.
- **Trigger**: the user: "The doc model reviewer is super noisy", and of its extra items under GPT 6.2 Sol, "most of those accepted were ultra minor nitpicks".
- **Method**: the replay bench on 20 docs revisions: 10 of shh and 3 of sacad in Rust, 3 of agent-sandbox and 4 of a private repository in Python, 10 first reviewed by GPT 6.1 Sol high and 10 by GPT 6.2 Sol high. Judged by Claude Opus 5.5 subagents at xhigh effort.
- **Results**:

  | Reviewer | Items | Worthwhile | Noise | Reach | Cost |
  | --- | --- | --- | --- | --- | --- |
  | GPT 6.1 Sol high | 1.38 | 0.97 | 0.40 | 46% | $0.15 |
  | GPT 6.2 Sol high | 4.35 | 1.75 | 2.61 | 85% | $0.29 |
  | GPT 6.2 Sol medium | 3.48 | 1.30 | 2.18 | 67% | $0.22 |

  - Most of GPT 6.2's extra worthwhile items match GPT 6.2 items the user applied in past reviews. Over issues judged on the criteria alone, GPT 6.2 Sol high adds 0.13 worthwhile item per run for 1.77 more noise.
  - Skill variant of `review-docs/SKILL.md`: missing documentation narrowed to "in code, what a reader could not guess from the symbol's name, its signature or the code beside it; in a document, what its reader needs to follow it without failing", and the added rule "Report documentation that is false, or so loose that a reader relying on it goes wrong, not documentation that could say more". It cut no noise under GPT 6.2, and lowered worthwhile items under GPT 6.1 from 0.97 to 0.78.
- **Decision**: docs reviewer from GPT 6.2 Sol high to GPT 6.1 Sol high in `sknwqvpy`. The user made this switch after the discarded bench on this repository's revisions, then kept it after this one: "docs stays on 6.1 as changed in sknwqvpy". The skill variant was dropped as the session proposed, without comment from the user.

## 2026-11-18

- **Agent**: change summary.
- **Trigger**: the user: "gpt terra is known to be a better writer, should we use it as the summarize model ?"
- **Method**:
  1. GPT 6.2 Sol low and GPT 6.1 Terra low summaries of 11 revisions of this repository, compared by the main agent.
  2. Both on 6 large commits of shh, polybar-modules and agent-sandbox, adding 300 to 1600 lines each, judged blind by Claude Opus 5.5 subagents at xhigh effort on which summary better tells what the revision does.
  3. Terra at medium and high on the same 6 commits.
- **Results**:
  - The blind judges preferred Sol on all 6 commits. Sol's summary came first in 5 of the 6 pairs, a possible position bias.
  - Recounted by the main agent from the judges' reports:

    | | GPT 6.2 Sol low | GPT 6.1 Terra low |
    | --- | --- | --- |
    | Average length | 134 words | 82 words |
    | Major changes stated precisely | 17 of 17 | 15 of 17 |
    | Misleading claims | 0 | 1 |
    | Summaries describing behavior that did not change | 4 of 6 | 0 of 6 |

  - Terra at high effort used about as many output tokens as at low on 4 commits, and 2 to 3 times as many on the 2 largest, which took 3 to 4 times longer. Its high effort summaries dropped the misleading claim and stated one of the vague major changes, on commits where it reasoned no more than at low, so from sampling.
- **Decision**: change summary from GPT 6.2 Sol low to GPT 6.1 Terra low in `vmlwsyyl`. The user found Terra's higher level, less detailed summaries "a good thing".

## 2026-11-18

- **Agent**: correctness and tests reviewers.
- **Trigger**: the user: "Since the switch to 6.2 models, astra seems very noisy."
- **Method**:
  1. Session logs since 2026-10-20, every domain, GPT 6.2 against the previous reviewers. The GPT 6.2 sample is 10 runs from 3 loops on a single day.
  2. Replay of agent-sandbox `upzsxvvm`, the revision behind most of the noise, with the previous reviewers, 2 runs each, their items matched to the assessments of the original GPT 6.2 wave.
  3. Reasoning tokens per run, estimated from the output counts of the hax sessions.
- **Results**, session logs:

  | Domain | Reviewer | Runs | Items per run | Declined |
  | --- | --- | --- | --- | --- |
  | correctness | GPT 6 Astra xhigh | 199 | 1.1 | 27% |
  | correctness | GPT 6.2 Astra xhigh | 3 | 6.3 | 63% |
  | tests | GPT 6 Astra xhigh | 132 | 2.1 | 12% |
  | tests | GPT 6.2 Astra xhigh | 2 | 5.0 | 30% |
  | readability | GPT 6.1 Sol xhigh | 131 | 1.4 | 24% |
  | readability | GPT 6.2 Sol xhigh | 3 | 3.7 | 45% |
  | docs | GPT 6.1 Sol high | 126 | 1.0 | 19% |
  | docs | GPT 6.2 Sol high | 2 | 3.5 | 43% |

  On `upzsxvvm`, 2 runs each, the GPT 6.2 figures from the original wave:

  | Domain | Reviewer | Items | Accepted |
  | --- | --- | --- | --- |
  | correctness | GPT 6.2 Astra xhigh, original wave | 17 | 4 |
  | correctness | GPT 6 Astra xhigh, replay | 6 | 3 |
  | readability | GPT 6.2 Sol xhigh, original wave | 8 | 4 |
  | readability | GPT 6.1 Sol xhigh, replay | 1 | 0 |

  - The only other GPT 6.2 loop, a 35-line shh change, was not noisy: 2 correctness items, both kept as major.
  - GPT 6.2 Astra raised all 6 items of GPT 6 Astra, and 10 of its 11 extra items were declined. GPT 6.2 Sol's 7 extra items gave 4 accepted.
  - GPT 6.2 Astra reasons about as much as GPT 6 Astra at xhigh, 3,900 to 5,500 tokens per run against 200 to 8,900, so a lower effort had no support.
- **Decision**: correctness and tests reviewers from GPT 6.2 Astra xhigh to GPT 6 Astra xhigh in `qzwvqpzt`, on the user's "downgrade astra". Readability and docs reviewers stay on GPT 6.2 Sol.

## 2026-11-17

- **Agent**: all four reviewers and the change summary.
- **Trigger**: release of GPT 6.2 Astra and GPT 6.2 Sol.
- **Method**: none, beyond checking that the GPT 6.2 models take the same context window and effort levels.
- **Results**: none.
- **Decision**: in `rsoulxxr`, correctness and tests reviewers from GPT 6 Astra xhigh to GPT 6.2 Astra xhigh, readability reviewer from GPT 6.1 Sol xhigh to GPT 6.2 Sol xhigh, docs reviewer from GPT 6.1 Sol high to GPT 6.2 Sol high, change summary from GPT 6.1 Sol low to GPT 6.2 Sol low.

## 2026-11-09

- **Agent**: judge.
- **Trigger**: release of Claude Fable 5.2.
- **Method**: none.
- **Results**: none.
- **Decision**: judge from Claude Fable 5.1 xhigh to Claude Fable 5.2 xhigh in `onqlxqsm`.

## 2026-11-05

- **Agent**: all four reviewers.
- **Trigger**: the user asked whether to raise the context window, after review loops on a change of 7,232 diff lines.
- **Method**: hax session logs of the loops on that change and on another large change, and the context windows the Codex backend declares.
- **Results**:
  - On the 7,232-line change, 1 of 17 runs compacted, a GPT 6 Astra tests run, which then reviewed the diff from its summary. On the other change, 11 runs of all domains compacted.
  - A run uses about 40 to 45 tokens per diff line, so compaction at 85% of a 272k window covers about 5,200 to 5,800 diff lines.
  - The backend declares a maximum of 872k for every model. A 344k input to GPT 5.6 Sol went through the same day; nothing larger was tested.
- **Decision**: in `wpulpwzs`, every reviewer chain gets an 872k context window instead of the model's default of 272k or 500k, so hax compacts only past about 741k tokens, about 17k diff lines. The user picked 872k over the session's proposed 500k. Reviewers now run on hax only, since pi does not take a context window.

## 2026-11-05

- **Agent**: readability reviewer.
- **Trigger**: the user asked about recent readability runs whose output failed the format check.
- **Method**: hax session logs of the failing runs, a long context test of GPT 5.6 Sol, and the session logs of readability loops since 2026-10-18.
- **Results**:
  - Both failing runs, on a large change, had been compacted at about 240k tokens, and their summary kept only a paraphrase of the output format. hax compacts at 85% of the window the Codex backend reports: 272k for GPT 5.6 Sol and GPT 6 Astra, 500k for GPT 6.1 Sol.
  - With a raised hax limit, GPT 5.6 Sol accepted a 344k token input, then repeated its answer for 15 minutes until killed. The same prompt cut to 12k tokens answered cleanly. One run each.
  - GPT 5.6 Sol readability was stable since the 2026-10-18 eval: 108 runs, 2.57 applied items per chain, 69% of decided items applied.
- **Decision**: readability reviewer from GPT 5.6 Sol xhigh to GPT 6.1 Sol xhigh in `omlxmsos`. The user gave no reason; the session had proposed it for GPT 6.1 Sol's 500k window.

## 2026-10-18

- **Agent**: readability reviewer.
- **Trigger**: the user asked to "analyze all reviews we made for readability to decide if we should keep it, switch to gpt astra, or to gpt 6.1 sol".
- **Method**:
  1. Readability chains since 2026-08-29 from session logs, with the assessor's and the user's verdicts.
  2. Replay of 10 revisions of this repository, one run each of GPT 5.6 Sol xhigh and GPT 6.1 Sol xhigh, items assessed blind by Claude Opus 5.5 subagents at xhigh effort, then ruled on by the Claude Fable 5.1 xhigh judge, with net lines counted on items the judge ruled to apply.
- **Results**, session logs:

  | Reviewer, period | Chains | Applied per chain | Share of decided items applied | Claims that do not hold |
  | --- | --- | --- | --- | --- |
  | GPT 5.6 Sol xhigh, Aug 29 – Sep 26 | 57 | 4.5 | 70% | 4% |
  | GPT 5.6 Sol xhigh, Oct 10 – 18 | 27 | 3.0 | 69% | 9% |
  | GPT 6 Astra xhigh, Oct 4 – 10 | 24 | 0.6 | 71% | 0% |

  Replay:

  | | GPT 5.6 Sol xhigh | GPT 6.1 Sol xhigh |
  | --- | --- | --- |
  | Items | 25 | 14 |
  | Ruled to apply by the judge | 18 | 12 |
  | Worthwhile changes, of 26 found by either | 19 | 13 |
  | Net lines of items ruled to apply | −283 | −100 |
  | Reviewer cost of the 10 runs | $8.46 at the promo price, $11.24 at the normal price | $2.35 |

  - 19 of the 20 replay runs listed the revisions' original reviews, found through change ids left in directory names, and 7 read them. 2 of those 7 said they dropped the items the old reviews covered. On the 4 revisions where no run read them, the gap held: 11 against 7 items, −149 against −46 lines.
  - On docs, in other periods: 1.1 applied items per chain for GPT 6.1 Sol high, 1.2 for GPT 6 Astra xhigh, 3.0 for GPT 5.6 Sol xhigh.
- **Decision**: no change, readability reviewer kept on GPT 5.6 Sol xhigh, as the user stated. Running GPT 6.1 Sol as a chain's second run was considered and not tried.

## 2026-10-10

- **Agent**: all four reviewers.
- **Trigger**: the user: "does gpt 6.1 Sol now have public data about its review performance ? should we switch from astra ?"
- **Method**: items per first run of a chain across all projects, from pi and hax session logs, and public benchmarks.
- **Results**, items per first run, major or worse in parentheses:

  | Domain | GPT 5.6 Sol xhigh, Sep, 58 runs | GPT 6 Astra medium, 12 runs | GPT 6 Astra xhigh, 28 runs |
  | --- | --- | --- | --- |
  | correctness | 2.53 (1.74) | 0.00 (0.00) | 2.38 (2.00) |
  | readability | 4.74 (0.47) | 0.67 (0.00) | 0.62 (0.00) |
  | tests | 3.00 (2.64) | 1.33 (1.33) | 1.00 (1.00) |
  | docs | 4.00 (0.11) | 1.00 (0.00) | 1.33 (0.33) |

  - In this repository, 81% of GPT 5.6 Sol's items were applied, 66 of 81, against 69% for GPT 6 Astra xhigh, 11 of 16.
  - No review benchmark covered GPT 6.1 Sol. In one blog post's test, both GPT 6.1 Sol and GPT 6 Astra found all 4 planted bugs.
  - GPT 6.1 Sol costs half as much per token as GPT 5.6 Sol, and on DeepSWE it scores lower at xhigh than at high.
- **Decision**: in `xllyrstn`, readability reviewer from GPT 6 Astra xhigh to GPT 5.6 Sol xhigh, docs reviewer from GPT 6 Astra xhigh to GPT 6.1 Sol high, as the user asked. Correctness and tests reviewers stay on GPT 6 Astra xhigh, which the user did not mention; the session had proposed GPT 6.1 Sol xhigh for tests.

## 2026-10-05

- **Agent**: change summary.
- **Trigger**: the user asked for a replacement of the summary model, suggesting GPT 6.1 Luna, which did not exist.
- **Method**: public benchmarks only.
- **Results**: GPT 6.1 Sol low scores 42 on the Artificial Analysis index against 30 for GPT 5.6 Terra medium, with about half the output tokens. Its hallucination rate is 54%, against about 88% for GPT 5.6 Terra in a third-party compilation that does not state Terra's effort.
- **Decision**: change summary from GPT 5.6 Terra medium to GPT 6.1 Sol low in `uuuzrwyv`.

## 2026-10-04

- **Agent**: judge.
- **Trigger**: the user asked to "Remove the astra judge", giving no reason.
- **Method**: none.
- **Results**: none.
- **Decision**: opt-in judge from a choice of GPT 6 Astra max or Claude Fable 5.1 xhigh to Claude Fable 5.1 xhigh alone in `qsommpyk`.

## 2026-10-04

- **Agent**: all four reviewers.
- **Trigger**: the user: "I ran the skill dozens of time with astra medium and it clearly finds less things than before."
- **Method**: pi session logs, 161 GPT 5.6 Sol xhigh runs against 13 GPT 6 Astra medium runs.
- **Results**:

  | Per run | GPT 5.6 Sol xhigh | GPT 6 Astra medium |
  | --- | --- | --- |
  | Items per first run of a chain, September runs for GPT 5.6 Sol | 3.4 | 0.75 |
  | Median duration | 6.7 min | 0.8 min |
  | Median tool calls | 34 | 10 |
  | Median output tokens | 17,700 | 800 |

  GPT 6 Astra medium spent 30 to 635 reasoning tokens per run, so the gap probably came from the effort level. Code written since the main agent moved to Claude Opus 5.5, leaving fewer items to raise, was not ruled out.
- **Decision**: every reviewer from GPT 6 Astra medium to GPT 6 Astra xhigh in `xlpypuqx`. The user chose to switch now and asked "high or xhigh ?"; the session picked xhigh, the effort of the GPT 5.6 Sol setup.

## 2026-09-30

- **Agent**: all four reviewers and the opt-in Astra judge.
- **Trigger**: not recorded.
- **Method**: none.
- **Results**: none.
- **Decision**: every reviewer from GPT 5.6 Sol xhigh to GPT 6 Astra medium, and the opt-in Astra judge from GPT 6 Astra xhigh to GPT 6 Astra max, in `ykwsuuvs`.

## Initial setup

Every reviewer ran on GPT 5.6 Sol xhigh. The change summary ran on GPT 5.6 Terra medium from `rownlwrq`, and the opt-in judge on GPT 6 Astra xhigh or Claude Fable 5.1 xhigh from `lwqlnstp`.
