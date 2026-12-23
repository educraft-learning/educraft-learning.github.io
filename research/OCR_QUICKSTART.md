# OCR experiment 01

Status: NOT RUN. Synthetic English smoke test only, not a curriculum benchmark. On Kaggle or Colab use a Python notebook with internet enabled for installation if necessary. Run:

```bash
!git clone https://github.com/shamseldeen/educraft-ai.git
%cd educraft-ai
!apt-get -qq install -y tesseract-ocr fonts-dejavu-core
!pip install -r research/requirements-ocr.txt
!python research/ocr_smoke.py --output /tmp/educraft-ocr
```

Save report.json as evidence. Next: Arabic fixtures, degraded scans, PaddleOCR comparison, then authorized original inputs. Do not publish private scans. No external AI API required.
