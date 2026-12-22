# [HER Hack-Astron #10] [Spark × SparkACEHarness] The password reset could wait. The storefront couldn’t.

## Project and track

**No Rush** · Local support desk · [Watch the captioned run](output/demo.mp4)

A support lead has ten tickets’ worth of attention before the morning handoff. Which incidents will they see? Our first experiment looked like a perfect fix. Testing it on 60 more messages changed what we shipped.

## User and task

T04 says “URGENT!!!” but the sender is on holiday and says there is no rush. T21 quietly reports that every product image has vanished since deployment. Spark correctly lets the password reset wait. It marks the storefront problem high, one step below our critical reference.

The workbook keeps Spark’s priority order. The companion desk highlights exact passages about reported impact and presents a human checkpoint. Search T04 to see why a low-priority request still needs identity verification. Filter by **Reported impact** to see T21. Read the full queue. The software cannot send a reply, change access, delete data or refund a charge.

We started with 40 synthetic English tickets, seven reference critical incidents, three deliberately misleading low-priority subjects and two missing-context cases. Checks covered category, urgency, critical recall, all three traps and a complete 40-row workbook. We later compared the two queue orders at fixed reading budgets on separate synthetic English and Vietnamese messages.

## SparkACEHarness and Spark-X2.6 setup

I used [SparkACEHarness 0.1.0 at 9f77f678277b483671c6e49aefe53f853eefc379](https://github.com/XHToken/spark-ace-harness/tree/9f77f678277b483671c6e49aefe53f853eefc379). After the web quick start, a Node.js 24.19.0 runner used the core directly. LocalModelService verified the GGUF, LlamaRuntime started the Windows server and LocalModelGateway handled authenticated loopback requests. No external agent host ran inference.

The [official HF model](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/tree/547ea7e236a6021ff027eab8e393f1bc38b6de81) was Spark-X2.6-1.7B-Q4_K_M.gguf at revision 547ea7e236a6021ff027eab8e393f1bc38b6de81. The Windows runtime-v1 target uses f0a99aabf082d42a7eb5cb3a605e8909a60cb547. The model received subject and body, never the answer key. Its JSON contained category, urgency, a proposed action, a review flag and a reason. The checkpoint and impact quote come from separate rules.

## Demo (video or illustrated walkthrough required)

The 2:36 silent, English-captioned video shows the Windows run, with the middle of the batch sped up. The monitor is our own interface. The new desk and queue comparison are separate interactive files inside the ZIP.

1. **00:00 · Input.** Follow T04 from the CSV. The subject and body point in different directions.
2. **00:27 · Local inference.** Spark returns account, low and no review flag. The desk still asks for identity verification.
3. **01:17 · Harness.** StructuredSkillExecutor runs edge-tables 4.2.3. SQL orders and groups the rows. openpyxl styles the file, then inspect and calculate read the finished XLSX. A test query excluding T04 fails at 39 rows. The full query finds 40 unique IDs and zero invalid rows.
4. **01:40 · Excel.** T04 is on row 30. An independent readback checks all 360 data cells and the summary totals.
5. **02:00 · Evaluation.** Look at T21 on Excel row 16. Spark requests review, yet misses the critical label. Open `experiment.html` to see what happens when we promote quoted evidence.

**Try breaking the handoff.** Open `recovery.html` inside the ZIP. In a separate drill I swapped the priorities of T01, a production outage, and T04, the password reset. The same SQL still reported 40 unique IDs and zero invalid rows. A comparison against the saved predictions caught B2 and B30. It also rejected a duplicate ID and a truncated file. Harness rebuilt all three sheets with the original values, without another model call. The page replays saved results. The video predates this drill.

## Reproduction

Extract the ZIP to a short Windows path. Open `desk.html`, `output/support-triage.xlsx` and `output/review.html`. Run `python verify.py` from the extracted root to verify the saved project without installing packages. For fresh inference on the 40 development tickets, run `python entry/run.py --accept-download`. The flag permits a 1,768,720,512-byte HF download if no verified cache is present. The filmed run reused the verified file. The fresh command also downloads pinned software as needed.

Windows 11 Home build 26300, AMD Ryzen 7 H 255, 8 physical cores, 16 logical processors, Python 3.12.10 and Node 24.19.0 with npm. CPU only, four threads, one slot, 2,048 context tokens, 220 generated tokens maximum, temperature zero, thinking off. The filmed model startup took 5.88 s after configuration. Requests totaled 177.62 s, median 4.43 s and p95 4.86 s. The filmed pipeline took 203.10 s excluding setup. These timings exclude the companion desk and recovery drill.

## Results and limitations

| Synthetic set | Topic | Urgency | Both | Model critical recall | Critical in first ten, original → experimental |
|---|---:|---:|---:|---:|---:|
| English development | 34/40 | 26/40 | 21/40 | 6/7 | 6/7 → 7/7 |
| English held out | 31/40 | 25/40 | 19/40 | 4/6 | 4/6 → 4/6 |
| Vietnamese held out | 14/20 | 8/20 | 4/20 | 1/3 | 3/3 → 3/3 |

On development data the original prompt caught 4/7 critical cases. The retained prompt caught 6/7 but urgency accuracy fell from 28/40 to 26/40. Nine tickets were predicted critical, three incorrectly. All three loud traps scored low. The model flagged 21 tickets and caught only 9/19 label errors. Both missing-context tickets got flags and wrong urgencies.

**Why we kept the original queue.** With predictions fixed, experimental ordering moved T21 from rank 15 to 3. The impact rule found four passages in development and none in the 60 new messages. In the English test, a request quoting a priority instruction moved ahead of two real reference incidents. The last critical case fell from rank 15 to 16. With the same tie-breaking rule, the experimental order never improved English top-ten coverage across 100 seeded shuffles and reduced it in 16. These are sensitivity checks on the same cases. They are not independent trials.

The held-out set was AI-authored and used body-only messages with empty subjects. All examples are synthetic. We publish compact per-case score indicators and ranks for the extra 60, keeping their original messages and answer keys outside the public ZIP. Readers can recompute those counts but cannot independently re-label those messages from this edition. The original 40 have full input, prompts, responses, labels and error notes. No measured operator savings, production safety or disconnected-network claim. A next test should use independently adjudicated cases with both subject and body.

## Contributors and disclosure

[Danny Phan](https://github.com/dankezo) is the sole human entrant and directed the project and submission decisions. AI assistants from Dot and Codex helped with synthetic fixtures, code, policy design, test execution, review, presentation and drafting. Only local Spark classified the tickets. No customer data or paid inference service was used. The official model and Harness are Apache-2.0. Dependencies and weights are obtained separately under their upstream terms.
