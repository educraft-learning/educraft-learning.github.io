# Handoff

Current phase: P00 Foundation. Repository: shamseldeen/educraft-ai. Read AGENTS.md first. Owner wants delivery, not lessons; execute independently where authorized.

Next: verify foundation documents on main; obtain exact original site assets and original input scans privately; resolve reference access; select license with owner; prepare reproducible Kaggle/Colab benchmarks. Do not claim reference recovery or model quality before evidence. No implementation tests run. No paid resources authorized. Preserve the reference site unchanged.

EDU-CP002 update: read ACCEPTANCE_CRITERIA.md, research/BENCHMARK_PROTOCOL.md, research/MODEL_REGISTRY.md and SECURITY.md. Next technical work: establish private reference input inventory and prepare first reproducible OCR experiment with openly licensed or synthetic fixtures. Full reference inspection not yet available. Do not block unrelated research on reference recovery.

EDU-CP003: OCR smoke script and requirements committed. Equivalent local procedure PASS 3/3 exact English synthetic lines, evidence research/results/ocr-local-smoke.json (Pillow 12.3.0 differs from pinned 11.3.0). Exact pinned run and Kaggle/Colab NOT RUN. Next: degraded and Arabic fixtures, then compare OCR engines. Reference recovery pending.

EDU-CP004: executed local bilingual synthetic OCR robustness benchmark, 18/20 exact, English 10/10, Arabic 8/10; tilt and blur failures. See research/OCR_ROBUST_REPORT.md and results/ocr-robust-local.json. Next preprocessing recovery and PaddleOCR comparison. No real scans or Kaggle run yet.

Owner language decision: English-first, Arabic optional, multilingual-ready. See LANGUAGE_POLICY.md. Prioritize English prototype and benchmark work; Arabic support is separately validated and must not delay English release.

EDU-CP005: executed English preprocessing experiment locally, raw 4/5 exact, enhanced 5/5; one synthetic paragraph only. Evidence research/results/ocr-preprocessing-local.json. Next multi-column and diagram layout fixtures, independent OCR comparison. Kaggle and original reference NOT RUN.

EDU-CP006: local layout smoke test PASS 3/3 assertions on synthetic page; evidence research/results/layout-smoke-local.json. Colored region detection is not semantic diagram segmentation. Next complex layouts and vision model experiment; reference recovery pending.

CP007 continuation: vision fixture, strict evaluator and runbook prepared. Model inference NOT RUN; transformers absent locally, GPU not confirmed. Verify license and revision, then execute on GPU. Earlier OCR/layout recorded results require independent reproduction before release acceptance.

CP009: locally executed equivalent extract function with synthetic English page; exact text and review flag assertions passed, empty and 31-input rejection passed. Added prototype/test_extract.py (committed test file itself NOT RUN). CLI and valid 30-page batch NOT RUN. Next structured content review and static renderer. Prior benchmarks still require independent reproduction.

CP011: content record builder added; local execution passed six assertions/checks (source preservation, no approval, empty hints, pending review, unsupported language and empty input rejection). No AI-generated lessons or real curriculum run yet. Owner requires separate scientific hints, no autonomous corrections, PDF and PNG exports. Next validate schema and implement reviewed content renderer.

CP012–013 (prototype/artifact-memory): local content-addressed store, linked manifests, persistent project pointers and selective updates implemented. Test files written; execution NOT RUN. Single-writer prototype only; concurrency, crash durability, access controls, hosted links and UI not implemented. No merge. Next run tests and review before integrating content engine.

CP065 (branch claude/shosho-voice-and-photo-reading, 2026-12-24): Shosho narrator, local photo reading and module contract fixes. Read research/CP065_HANDOFF.md first. It supersedes the older "tests NOT RUN" notes above. Website, print layout and pipeline.py untouched, to avoid conflicts with unpushed Codex work.

CP066 (2026-12-24): working app in `app/`, from page photos to an offline lesson. Read research/CP066_HANDOFF.md first.

2026-12-23 owner reaffirmation: education and open-source learning are the mission. Adopt DATA_ETHICS_CHARTER.md as a release requirement; transparent contribution consent, no sale of user data, no unrelated exploitation, rights-cleared reuse only. Public code and reproducible learning resources, not private user data. Formal open-source license remains pending selection; no noncommercial restriction implied for downstream open-source users. Next implement consent and feedback gates; implementation and legal review pending.
