# Prepare PDFs For RAG

This project extracts text from PDF documents stored in a categorized folder structure and aggregates the text by subcategory. Each subcategory's content is saved into a separate UTF-8 encoded `.txt` file, which can be used as input for Retrieval-Augmented Generation (RAG) workflows.

## Prerequisites

- Python 3.9+
- [PyMuPDF](https://pymupdf.readthedocs.io/) (`fitz`)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed locally (required for scanned/image-only PDFs)

## Installation

1. Install Python dependencies:
```powershell
pip install -r requirements.txt
```

2. Install Tesseract OCR with Arabic support:
   - See `TESSERACT_SETUP.md` for detailed instructions
   - Or run `check_tesseract.bat` to verify your installation

## Usage

1. Ensure all PDF documents are located under `D:\AMTech\Adel-AI\Law Docs\Offiical\هيئة الخبراء مجلس الوزراء`, organized by category/subcategory folders.
2. Run the script:

```powershell
python prepare_pdfs_for_rag.py
```

The script walks through the directory tree, extracts text from each PDF (without modifying the original files), and writes the aggregated text for each subcategory into the `processed_texts` folder inside the project workspace. When a page contains only an image (e.g., scans), the script falls back to OCR via Tesseract.

### OCR setup

1. Install Tesseract OCR (Windows users can download a prebuilt installer from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)).
2. Ensure the `tesseract` executable is available on your `PATH`. Alternatively, set the `TESSERACT_CMD` environment variable to the full path of the executable (e.g., `C:\Program Files\Tesseract-OCR\tesseract.exe`).
3. Optionally, set `OCR_LANG` to change OCR language packs (default is `ara+eng` for mixed Arabic/English content). Multiple languages can be combined (e.g., `ara+eng`).
4. Optionally, adjust `OCR_CONFIG` (default `--psm 6`) to fine-tune Tesseract layout analysis.
5. The script aborts if Tesseract or the required languages are missing. To run without OCR (not recommended for scanned PDFs), set `SKIP_OCR_CHECK=1`.

## Output

- `processed_texts/<subcategory>.txt`: Contains the concatenated text from all PDFs in the corresponding subcategory.

## Notes

- The script logs any errors encountered while reading PDF files, and reports if the source directory is missing.
- If OCR is not available, the script explains the missing pieces and exits. Install Tesseract with Arabic language data to avoid empty outputs or set `SKIP_OCR_CHECK=1` to bypass the safeguard (text extraction will then rely solely on embedded text).
- Existing files with the same name in `processed_texts` will be overwritten.
