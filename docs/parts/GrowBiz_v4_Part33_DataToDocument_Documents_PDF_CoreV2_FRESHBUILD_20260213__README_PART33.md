# GrowBiz v4 — Part 33 (FRESH BUILD) — CoreV2 Data-to-Document (Docs) + PDF Export

Build ID: PART33-20260213-1c0478ac

Routes:
- /docs
- /docs/new
- /docs/<doc_id>
- /docs/<doc_id>/pdf

Install:
```sh
cd ~
termux-storage-get ~/GrowBiz_v4_Part33_DataToDocument_Documents_PDF_CoreV2_FRESHBUILD_20260213.zip
cd ~/growbiz_v3_stitched_demo/app
mkdir -p ./_patch33
unzip -o ~/GrowBiz_v4_Part33_DataToDocument_Documents_PDF_CoreV2_FRESHBUILD_20260213.zip -d ./_patch33
cp -r ./_patch33/patch/. .
python core_v2/apply_part33_patch.py
pkill -f "python -m core_v2.app_v2" 2>/dev/null || true
python -m core_v2.app_v2
```