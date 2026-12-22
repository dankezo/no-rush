# No Rush · Start here

Open **desk.html** locally. Filter by **Reported impact**, select **T21**, then search for **T04**. The desk keeps workbook order and marks exact source text. Read status stays in this tab. Review every ticket. The underlying model and the deterministic checkpoint can both be wrong.

Open **experiment.html** to move the reading cutoff across all three cohorts. **output/review.html** is the separate development audit view with reference answers. **output/support-triage.xlsx** is the original urgency-first workbook. The desk adds independent routing cues, so its checkpoint language can differ from the workbook. It keeps the same IDs, labels and rows. **output/demo.mp4** records the original run before the companion pages. The experimental reorder is for evaluation only.

## Can a broken file pass the count check?

Open **recovery.html**. Compare Original, Swap and Rebuild. The swapped copy is intentionally wrong and lives only in proof/recovery. Use output/support-triage.xlsx for the handoff.

The drill exchanges T01 and T04 urgency values in B2 and B30. The same edge-tables SQL accepts the counts. The independent check catches both cells. A duplicate ID and a cut file also fail. Rebuilding from the saved responses reproduces the original sheet values. This drill uses disposable copies and assumes trusted archived inputs. It checks delivery fidelity, not model accuracy.

Run `python verify.py` to compare the archived files offline. The truncated and duplicate files are temporary, with their rejection records saved in recovery.json. To recreate all three tests after setup run `python entry/run.py --drill`. From a clean Windows folder, `python entry/run.py --drill --accept-download` prepares the same dependencies and weights with the normal setup. The drill does not start inference. Its results go to a new folder under entry/runs.

## One-command verification

From the extracted root, run `python verify.py` with Python 3.12, without -O. It verifies the byte manifest, checks the development evidence and workbook offline and reproduces the reading-budget calculations from proof/scorecard.json. The 60 additional messages are represented by indicator rows and ranks only. The source text and full keys for those cohorts stay outside this edition.

## Fresh local run

On Windows 11 x64 with Python 3.12.10, Node 24.19.0, npm and curl.exe, use `python entry/run.py --accept-download`. This allows a 1,768,720,512-byte download of the pinned HF file if uncached plus the free dependencies. See entry/README.md for pins, supported paths and settings. A fresh 40-ticket policy run writes a workbook and stand-alone desk.html to the timestamped policy folder. Experimental scorecards refer to the saved cohort only. The original runner has one additional post-export step to create the operator page. Run `python entry/build_desk.py` to regenerate both static pages from archived evidence.

The evidence-highlighting rules come from the Dot queue experiment in entry/queue_policy.py. Model labels were kept intact. No auto-reply, identity change or payment action is implemented. See WALKTHROUGH.md for the recorded sequence and the accompanying submission for the held-out findings.


## Upgrade evidence (2026-12-23)

See [UPGRADE-README.md](UPGRADE-README.md), [100-case transparency export](transparency/cases.jsonl), [scoped verifier output](transparency/verify-scoped-output.txt), and [review-routing v2 negative result](review-routing-v2/evaluate_v2-output.txt). Candidate v2 failed its frozen gates, so the submitted routing is retained.
