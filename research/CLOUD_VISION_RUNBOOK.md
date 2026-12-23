# CP039 — Cloud vision experiment

Verified CI: https://github.com/shamseldeen/educraft-ai/actions/runs/51429686464
Commit cee57abbca7ad926ed9d858d74f9b02117deeda1: 39 tests passed in 0.191s; deterministic demo ZIPs 1003 bytes each; artifact upload passed. This does not test GPU inference.

## Cloud experiment (Kaggle or Colab)
1. Use an authorized public synthetic fixture only. Do not upload textbook scans or learner data.
2. Enable a GPU session; verify CUDA, available VRAM, runtime quota and internet access. Stop if unavailable; no paid upgrades.
3. Verify model license and exact upstream revision. Record dependency versions and GPU type. Candidate dependencies: torch, transformers with Qwen2.5-VL support, Pillow. Compatibility not yet tested; pin verified versions before reproducibility claims.
4. Clone the public repository and checkout d432e24f9f93488d467fda8aeaad8705a58ca9da.
5. Run `python research/run_qwen_vision.py fixture.png prediction-raw.json --revision VERIFIED_SHA --public-fixture` replacing VERIFIED_SHA with the verified 40-character commit.
6. Preserve raw output; manually separate transcription and labels without correcting errors. Evaluate using prototype/benchmark_runner.py and approved reference JSON. Record parsing failures.
7. Save sanitized metrics and environment evidence; do not publish private images or outputs.

GPU inference, license verification, dependency compatibility and browser acceptance: NOT RUN. No cloud account access assumed. No merge authorized.
