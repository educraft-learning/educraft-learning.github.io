# Candidate registry

All candidates UNVERIFIED / NOT RUN; exact versions and licenses must be checked before download or redistribution.

| Task | Candidates | Gate |
|---|---|---|
| Preprocessing | OpenCV, Pillow | preserve text and diagrams |
| OCR | PaddleOCR, Tesseract | Arabic/English CER/WER |
| Vision | Qwen-VL, SmolVLM | source-grounded facts |
| Text | Qwen, Gemma | structured output and accuracy |
| Illustration | SDXL, ControlNet, SVG | scientific fidelity and style |
| Speech | Piper, eSpeak NG | pronunciation and intelligibility |

Open weights do not automatically mean open source. Record model-specific license and output rights. Prefer smallest model meeting gates; external AI APIs optional only.

## Update 2026-12-24 (CP065)

| Item | Status | License |
|---|---|---|
| RapidOCR 3.10.1 with bundled PP-OCRv6 small | RUN on CPU, see CP065_HANDOFF.md | Apache-2.0 reported for PaddleOCR; confirm the wheel's notices before release |
| Kokoro-82M int8 through kokoro-onnx 0.6.1 | RUN on CPU, owner chose the voice | Apache-2.0 weights; check phonemizer/eSpeak notices before bundling |
| Qwen2.5-VL-3B-Instruct | NOT RUN, do not adopt | Qwen Research License, non-commercial; conflicts with the owner's commercial-reuse decision |
| Qwen3-VL-4B-Instruct | NOT RUN, proposed replacement | Apache-2.0 |
| VoxCPM2 (Arabic voice) | NOT RUN, candidate | Apache-2.0; about 8 GB VRAM |
