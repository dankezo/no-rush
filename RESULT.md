# HER Hack-Astron #10 upgrade | private handoff

Completed on Danny-Phan, directly on Windows without a Codex handoff. A → C → B; A's mismatch is disclosed below, not hidden. Nothing was posted, edited on Hugging Face or pushed.

## A — original transparency
- [cases.jsonl](cases.jsonl): 100/100 from original Windows artifacts, not a new historical inference. Dev came from the exact submitted project ZIP; EN/VI came from the original local run and locked labels. 600/600 per-case scorecard indicators agree with the submitted artifact (six per case; ranks carried from the submitted scorecard).
- Urgency 26/40 dev, 25/40 EN held-out and 8/20 VI held-out. Development critical recall 6/7 and review flag recall 9/19; whole-corpus review flag recall 27/56. The pinned command had one mismatch and exited 1: its evaluator measures the flag rate over all rows but expected.json contains dev-only 9/19. [Unedited verifier transcript](verify-output.txt). [Scope-aware check](verify-scoped-output.txt) passes with the original expected.json unchanged.
- The VM dev prompt strings are not byte-identical to the Windows submitted prompts (0/40 exact). They are not used in the export. [Source paths relative to the Windows run, hashes and scope checks](A-source-audit.json). Retry prompts and original responses are retained in each case's attempt history.

## C — judge friction
- Five real-source screenshots: archived queue, workbook triage/summary, real capture of the shipped replay for the B2/B30 cell swap, and archived metrics. [Screenshot and video provenance](media/media-provenance.json).
- [Captioned 73.3-second highlight](media/highlight.mp4) uses the exact submitted 155.56 s video; the video does not claim to show the later cell swap. [Final local HF edit draft](HF-POST-EDIT-DRAFT.md).
- [Repo mirror](repo-mirror/UPGRADE-README.md) contains the exact submitted project plus data and reproducibility notes. The original project's independent verifier exited 0; [log](repo-original-verify.txt). Not pushed.

## B — fresh frozen routing test
- 60 inputs, 40 EN / 20 VI. Model revision 547ea7e236a6021ff027eab8e393f1bc38b6de81, runtime f0a99aabf082d42a7eb5cb3a605e8909a60cb547, Windows 10.0.26300, AMD Ryzen 7 H 255 w/ Radeon 780M Graphics, CPU-only, 4 threads, context 2,048, max 220 tokens, temperature 0, thinking off. Same historical policy. 229.37s measured classifier wall time, median 3.750s, nearest-rank p95 4.234s, startup 3.54s separate. [Inference seal](review-routing-v2/inference-seal.json) is before label opening; label hash reconfirmed after evaluation.
- [Frozen evaluator output](review-routing-v2/evaluate_v2-output.txt) (exit 1) and [independent audit of every gate](review-routing-v2/independent-gate-audit.json). Frozen evaluator prints top-10 but does not include it in ALL_GATES_PASS; the independent audit also checks exact cohort/ID coverage and trap count.

| Frozen criterion | Submitted approach on the new set | Candidate v2 on the same outputs | Verdict |
|---|---:|---:|---|
| Error-flag recall ≥14/19 (73.7%) | 17/28 (60.7%) | 17/28 (60.7%) | FAIL |
| Flag workload ≤40% | 38/60 (63.3%) | 38/60 (63.3%) | FAIL |
| Reference critical in first 10, no regression | 8/11 | 8/11 | PASS |
| Misleading urgent traps remain low/normal | 5/5 | 5/5 | PASS |

**Decision:** Candidate v2 fails the frozen gates; retain the submitted routing. Do not tune gate, labels, candidates, or the draft to hide a negative result. Ranking is identical by construction; there was no second-pass inference. No live workloads, clinical/customer records, or production benefits were tested. Pending: Danny's final approval before any public action, live URLs only after publication.
