# No Rush | upgrade evidence

The original entry ships unchanged under this directory. From this folder:
1. Open desk.html, recovery.html and output/support-triage.xlsx for the recorded replay.
2. Run python verify.py for the original public bundle.
3. Run python transparency/verify-scoped.py to verify all 100 real run records with the correct review-recall scopes. The frozen transparency/verify.py command by itself exits 1 because the distribution template uses the wrong denominator; see transparency/verify-output.txt.
4. Run python review-routing-v2/verify-frozen-gates.py for the new 60, entirely offline and without another inference. Run python review-routing-v2/evaluate_v2.py review-routing-v2/classifications.json review-routing-v2/heldout-v2-labels.csv for the unmodified scorer; a failed research gate exits 1.
5. For local reproduction of inference, entry/run.py describes the pinned SparkACEHarness setup. For the new evaluation, pass only the 60 subject/body inputs, use the bundled entry/src/policy.txt at temperature 0, context 2048, max tokens 220 and thinking off, seal predictions, then use the offline scorer. Do not put gold labels into the inference prompt.

No credentials, model weights or local runtime cache included. The old shipped queue remains unchanged. Published with owner approval on 2026-12-23.
