# No Rush · an audit-ready local support queue

**Private edit draft, not posted.** Target: [HER Hack-Astron #10](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/discussions/10). [Original project release](https://github.com/dankezo/no-rush/releases/tag/v1.0.0). [Watch the 73.3-second captioned cut](media/highlight.mp4) · [Browse the local repo mirror](repo-mirror/UPGRADE-README.md).

A password reset can have an urgent subject without being urgent. An outage can be quiet. No Rush runs Spark-X2.6-1.7B locally, then SparkACEHarness turns the responses into a checked Excel queue. The output is a handoff for a person, not permission to take action.

## Evidence without rerunning the model

We exported 100 original synthetic tickets from the submitted run, including the exact prompts sent, response text, parsed fields, reference labels and latency. Recomputed urgency: **26/40 development; 25/40 English held-out; 8/20 Vietnamese held-out.** Critical recall on development was **6/7**. The flag caught **9/19 development label errors** (21/40 flagged); across all 100 it caught **27/56**. Those are different denominators.

[Download the 100-case JSONL](cases.jsonl) · [Public scorecard provenance cross-check](A-source-audit.json) · [Scoped verifier output](verify-scoped-output.txt). The original upgrade [verifier log](verify-output.txt) reports a mismatch because its unmodified expectation compares the development flag rate with all 100. The supplied [scope-aware check](verify-scoped.py) reproduces both scopes without altering the original expected file.

## What the judge can see

![Queue input](media/01-input-queue.png)

![Real Excel triage](media/02-triage-sheet.png)

![Real Excel summary](media/03-summary.png)

![Recorded cell-swap recovery replay](media/04-recovery-drill.png)

![Submitted evaluation](media/05-metrics.png)

The video is cut from the original submitted demo with its embedded captions. It shows the omission check. The separately recorded recovery replay shows what the original demo does not: swapping B2/B30 passes aggregate SQL yet fails the cell-level comparison. Rebuilding restores the saved predictions; the check verifies delivery, not model correctness.

## New held-out set: review routing v2

Same local model, exact submitted policy and decoding settings on 60 newly frozen synthetic cases (40 English, 20 Vietnamese). The label hash was checked before use and the predictions were sealed before opening the labels. This comparison changes the review flag only, not the ordering or the predictions. No second model pass.

| Frozen criterion | Submitted approach on the new set | Candidate v2 on the same outputs | Verdict |
|---|---:|---:|---|
| Error-flag recall ≥14/19 (73.7%) | 17/28 (60.7%) | 17/28 (60.7%) | FAIL |
| Flag workload ≤40% | 38/60 (63.3%) | 38/60 (63.3%) | FAIL |
| Reference critical in first 10, no regression | 8/11 | 8/11 | PASS |
| Misleading urgent traps remain low/normal | 5/5 | 5/5 | PASS |

**Decision:** Candidate v2 fails the frozen gates; retain the submitted routing. Equal ordering is not a ranking improvement. Neither this evaluation nor the original run estimates operator savings, production safety or real-world generalization.

[Raw evaluation](review-routing-v2/evaluate_v2-output.txt) · [Independent gate audit](review-routing-v2/independent-gate-audit.json) · [Model and latency](review-routing-v2/latency-settings.json).

**Before public use:** the new media and data links above point to real files in this ZIP, not published URLs. Keep the existing release link or replace the new links with verified URLs only after the owner approves and deliberately publishes the assets.
