# [HER Hack-Astron #10] [Spark × SparkACEHarness] The password reset could wait. The storefront couldn’t.

## Project and track

**No rush** · Local support desk · [Open the workbook](output/support-triage.xlsx) · [Inspect all 40 tickets](output/review.html) · [Reproduce the run](entry/README.md)

## User and task

A support lead starts the day with 40 tickets. One subject says “URGENT!!!” but the sender is on holiday. Another quietly reports that every product image has disappeared. Which one should get a call first?

Without triage, the lead would read the inbox in arrival order. This workbook puts predicted critical tickets first and keeps the original message next to the proposed action. A separate checkpoint tells the lead what to verify. No suggestion sends a reply, grants access or issues a refund.

Before inference, we had 40 synthetic tickets with fixed category and urgency labels, seven critical cases, three deliberately loud low-priority requests and two missing-context cases. We set out to measure exact matches, critical recall and how many loud requests land at low. The file had to contain 40 complete records. We also tested whether Spark’s own review flag finds mistakes.

## SparkACEHarness and Spark-X2.6 setup

I used [SparkACEHarness 0.1.0 at 9f77f678277b483671c6e49aefe53f853eefc379](https://github.com/XHToken/spark-ace-harness/tree/9f77f678277b483671c6e49aefe53f853eefc379). After the web quick start, a Node.js 24.19.0 runner called the Harness core directly. No external agent host ran the queue. **LocalModelService** imported and verified the GGUF, **LlamaRuntime** started it and **LocalModelGateway** handled authenticated loopback requests. A Python client requested category, urgency, proposed action, review flag and reason. Gold labels stayed out of the prompt.

The weights came from [XHToken/Spark-X2.6-1.7B-GGUF at 547ea7e236a6021ff027eab8e393f1bc38b6de81](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/tree/547ea7e236a6021ff027eab8e393f1bc38b6de81). The filmed repeat reused the verified HF file. The Windows runtime-v1 manifest pins f0a99aabf082d42a7eb5cb3a605e8909a60cb547. [Runtime trace](output/runtime.json) · [Raw model responses](output/classifications.json) · [Skill calls](output/harness-log.json)

## Demo (video or illustrated walkthrough required)

These are captures of our local run monitor and Microsoft Excel. The monitor reads the pipeline’s files. It is a custom interface. The silent video has English captions. The middle of the batch plays at 4×.

![T04 arrives in the queue](output/screens/01-input.png)

**1 · Read past the subject.** T04 requests a password reset “when you get a chance, no rush”. The user is away until Monday.

![Spark response to the same ticket](output/screens/02-spark.png)

**2 · Follow the local inference.** Spark returned account and low. It also returned needs_review=false. A password reset still needs identity verification.

![Structured skill log and SQL readback](output/screens/03-harness.png)

**3 · Build and challenge the file.** StructuredSkillExecutor ran edge-tables 4.2.3. Its excel operation sorted and grouped the predictions with SQL. openpyxl applied styling. inspect and calculate then read the saved workbook. A deliberate query excluding T04 failed at 39 rows. The full query found 40 unique IDs and zero invalid rows. [Full SQL](output/delivery-check.json) · [Negative control](output/negative-control.json)

![Critical queue in Microsoft Excel](output/screens/04-queue.png)

**4 · Start the shift.** Nine tickets appear as critical. Six match the critical reference set. T05, T07 and T17 need scope checks before escalating.

![T04 in the workbook](output/screens/05-T04.png)

**5 · Check T04 in Excel.** In Triage row 30, the model’s low urgency and No flag are intact. The rule-based checkpoint says Verify identity. A separate readback matched all 360 data cells to the sorted input predictions and checked Summary totals.

![All 40 scores](output/screens/07-evaluation.png)

**6 · Look at the misses.** The file passed. Its judgments still need a person.

![T21 shows a critical miss](output/screens/08-miss.png)

**7 · The storefront.** T21 describes a store with every image broken. Spark chose high and asked for review. Our gold calls a storefront-wide failure critical. The lead should check the extent of the outage immediately. A missing revenue figure is a reason to investigate.

## Reproduction

Extract the project archive to a short Windows path. From entry, with Python 3.12.10 x64, Node 24.19.0, npm and curl.exe, run `python run.py --accept-download`. The flag permits a **1,768,720,512-byte** download of Spark-X2.6-1.7B-Q4_K_M.gguf if uncached. Dependencies are fetched separately. Add `--all` for the original prompt and Vietnamese probe. To check the saved evidence without downloading anything, run `python audit.py`.

Windows 11 Home build 26300, AMD Ryzen 7 H 255, 8 cores / 16 logical processors, 31.3 GiB visible RAM. CPU only, four threads, one slot, context 2048, max 220 generated tokens, temperature 0, thinking disabled. No other model performed inference.

## Results and limitations

| All 40 English tickets | Original prompt | Revised policy, filmed |
|---|---:|---:|
| Category | 28/40 | 34/40 |
| Urgency | 28/40 | 26/40 |
| Both labels | 18/40 | 21/40 |
| Critical recall | 4/7 | 6/7 |
| Critical precision | 4/6 | 6/9 |
| Loud traps scored low | 3/3 | 3/3 |
| Flag precision for any label error | 1/1 | 9/21 |
| Flag recall for any label error | 1/22 | 9/19 |

The revised prompt assigns a topic owner before grading impact. I would use it for the morning review because it caught two more critical cases, including continuing access by a former employee. Urgency accuracy fell five percentage points. T15 and T35 both triggered review, and both received the wrong urgency. All 40 revised responses passed the JSON contract on the first attempt.

On the filmed run the Harness took **5.88 s** to start the model after configuration. The sum of timed requests was **177.62 s** (mean 4.44, median 4.43, p95 4.86 seconds). The whole pipeline took 203.10 s excluding setup. The two completed revised-policy runs differed on 0/40 label pairs, 0/40 flags and 0/40 raw response texts. [Scores and misses](output/metrics.json) · [Every error explained](output/MISSES.md) · [Repeat diff](output/repeat.json)

The model flagged 21 tickets but missed 10 of 19 errors. Our broader checkpoints prioritize 32 tickets and cover 14 of the 19 errors. Five errors remain in the eight Standard rows. **Standard is not clearance.** People must review every proposed action, particularly billing, access and privacy requests.

One attempt at recording stopped during the T32 trace write. Windows denied file replacement while the live reader was running. I added a bounded retry for the write and restarted from T01. The partial run is excluded. A [controlled file-lock test](output/lock-test.json) reproduces the failure and the fix with the same 250 ms hold. Run `python test_lock.py` to check it.

A separate [five-ticket Vietnamese probe](output/vn/metrics.json) scored 4/5 on each field and 3/5 jointly. V01 correctly recognized a sales-stopping outage but routed it to billing. V05 flagged an empty message yet guessed low. This tiny probe cannot establish language performance.

The English set was visible during prompt refinement. These are development results. Gold contains judgment calls, especially feature wishes versus practical enhancements. Action quality was not scored. Next I would freeze the policy and have independent reviewers label unseen tickets, with explicit rules for store-wide visual failures and unknown impact.

## Contributors and disclosure

[Danny Phan](https://github.com/dankezo) is the sole human entrant and directed the project and submission decisions. AI assistants helped create the synthetic data, code, prompt revisions, local execution, tests, interface, captions, analysis and draft. Only local Spark classified tickets. No customer data, cloud inference service or paid API was used for the workflow. The official model and Harness are Apache-2.0. The archive contains project code, synthetic examples and run evidence. External dependencies stay under their own upstream licenses.

