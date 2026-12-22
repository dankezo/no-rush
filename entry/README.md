# No rush | A support desk you can audit

Open **../output/review.html** locally. Choose any ticket or click an error on Evaluation to see the message, Spark response, gold and Excel row. Open **../output/support-triage.xlsx** for the actual handoff. Filter Checkpoint, read the original message and confirm the proposed action. No reply or account change is automated.

## Verify the archived result in seconds

From this entry folder, `python audit.py` uses the Python standard library. It recomputes the four scorecards from saved responses, compares the two policy runs, checks the sorted workbook cells and totals, and checks the two SQL results. It needs the sibling output folder. The archive root also includes SHA256SUMS.txt.

## Reproduce on Windows 11 x64

Use a short writable path such as C:\NoRush\entry. Keep the entry folder intact. The test machine had Python 3.12.10 x64, Node.js v24.19.0 with npm/npx, curl.exe and 8 physical cores (16 logical). Use those versions. Budget 5 GiB of free workspace plus package caches. The HF weight alone is **1,768,720,512 bytes**. The flag below authorizes that free download if a matching local copy is missing. The script checks the entry folder and standard Hugging Face cache first.

```powershell
python run.py --accept-download
```

That single command installs pinned dependencies into .local, starts the model through the Harness, runs the revised 40-ticket policy, evaluates, exports Excel and executes the delivery checks. Open runs\<local timestamp>\policy. The recording used this command after a separate setup check and reused a verified GGUF. No Excel installation, hosted model key, Git login or workbench login is needed. Allow network access for setup. This is not a network-disconnection test.

* `python run.py --accept-download --all` also runs the unchanged original prompt and the separate five-ticket Vietnamese probe. Run the default command again for a second revised-policy measurement.
* `python run.py --accept-download --setup-only` prepares the environment. To use a prior download, place Spark-X2.6-1.7B-Q4_K_M.gguf beside run.py. Use a fresh entry folder after changing dependency pins. Only the packaged synthetic fixture is supported by the scorer and fixed-size gate.
* A checksum error stops the run. Compare with the pinned sources below. Keep the previous output for inspection. New runs go into separate timestamped folders.
* The filmed run monitor and publication media are supporting evidence. The command regenerates the model, scores, workbook and gates. It does not automate Excel or record your screen.

## What connects to what

The initial quick start used the upstream source at [9f77f67](https://github.com/XHToken/spark-ace-harness/tree/9f77f678277b483671c6e49aefe53f853eefc379), `pnpm install --frozen-lockfile` and `pnpm web`. The initial launcher used pnpm 11.25.0. The clean bootstrap calls npx pnpm@11.25.0, which selected the repository pin 11.5.2. It fetches the same Windows runtime directly and skips the browser build. Python package versions are in requirements.txt. See output/quickstart.log for the redacted startup extract.

1. **src/spark.mjs** imports the official core modules. importModelFile copies and checks the bytes against the Harness catalog. LocalModelService.configure verifies them again. LlamaRuntime verifies its manifest and starts the server. LocalModelGateway accepts the request on authenticated loopback. Ephemeral keys are never saved. No external agent or workbench agent session steered this batch.
2. **src/classify.py** sends the subject and body one at a time, with a literal empty-body marker. Prompt text, usage, response text, finish state, retries and latency stay in classifications.json. Only JSON containing exactly the five fields with valid enums, nonempty strings and a Boolean is accepted. Retry once, then record a human fallback, count both labels wrong and preserve both responses. No repair or relabeling. The baseline preserves the supplied prompt. The policy in src/policy.txt gives routing ownership, then an independent impact rubric and explicit review reasons. Both use the stricter parser.
3. **src/evaluate.py** joins the reference CSV after inference. The checkpoint column uses the first matching English rule for missing context, identity, impact, billing or wording. It never changes the model prediction. Checkpoint is an attention cue, not a safety guarantee. The Vietnamese probe is scored separately without applying these English heuristics.
4. **src/harness-run.mjs** loads the actual skill catalog and uses StructuredSkillExecutor with scoped file authorization and the upstream Python executor. edge-tables 4.2.3 runs excel with SQL for ordering and grouping. **src/finish.py** adds presentation styles only. inspect reopens the XLSX. calculate runs twice against the saved Triage sheet. A simulated omission in SQL must be rejected. The full read must pass. finish.py compares every Triage value, order and summary count against queue.csv and writes verified.json. This is a snapshot, so editing Excel does not refresh SQL counts.
5. Inspect harness-log.json for the calls, paths, results and UTC stamps. Open delivery-check.json for the complete SQL, sources and result. negative-control.json is a deliberate test of a missing row, not a model failure. The two test gates check structure. Neither certifies semantic accuracy.

## Measurement contract

All 40 English synthetic examples count. Gold labels, including subjective boundaries, were supplied before the run. They were visible during prompt development. There is no independent test set. Classification accuracy and urgency accuracy are exact per-field matches. Joint accuracy needs both. Critical recall uses the seven gold critical tickets. The false-urgent score requires low on T04, T16 and T26. Flag precision is errors among flagged tickets. Flag recall is flagged errors among all tickets with either label wrong. This proxy does not measure the usefulness of action wording or the appropriateness of a safety review.

Load is wall time around LocalModelService.start through readiness, including its state call, after import/configuration. Python times each local HTTP round trip through parsing and retries. Total is the sum of unrounded ticket times. loop_s also includes trace writes between requests. P95 is nearest rank. elapsed.json additionally times the filmed pipeline from Node launch through Excel verification, excluding setup. Timings reflect this machine and its concurrent load, including recording on the filmed run. No time-saving or speedup claim.

## Pins and attribution

* [Official HF weights and card](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/tree/547ea7e236a6021ff027eab8e393f1bc38b6de81), Apache-2.0. HF revision 547ea7e236a6021ff027eab8e393f1bc38b6de81. The catalog names a different mirror revision, but the exact file name, length and SHA-256 match. SHA-256 is 7abd9859c10924be3c583945456fa9b25d0569484876105a7b7376f7938fffb7.
* [SparkACEHarness](https://github.com/XHToken/spark-ace-harness), Apache-2.0. [Windows runtime-v1](https://github.com/XHToken/spark-ace-harness/releases/tag/runtime-v1) targets f0a99aabf082d42a7eb5cb3a605e8909a60cb547. It overrides the generic runtime pin. Source archive and runtime digests are enforced by run.py. Third-party software and weights are downloaded separately under their upstream terms.
* CPU, 4 threads, 0 GPU layers, one slot, context 2048, generation cap 220, temperature 0, enable_thinking false, generation acceleration off. See runtime.json and classifications.json. Source dataset and code were prepared for Danny Phan with AI assistance. No customer records.

