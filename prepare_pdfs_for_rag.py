import os
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Dict, Optional

import fitz  # PyMuPDF
import pytesseract
from PIL import Image


# Define the root folder containing the legal documents
ROOT_FOLDER = Path(r"D:\AMTech\Adel-AI\Law Docs\Offiical\هيئة الخبراء مجلس الوزراء")
OUTPUT_FOLDER = Path("processed_texts")
OCR_LANG = os.getenv("OCR_LANG", "ara+eng")
OCR_CONFIG = os.getenv("OCR_CONFIG", "--psm 6")
_TESSERACT_CMD_ENV = os.getenv("TESSERACT_CMD")


def _resolve_tesseract_command() -> Optional[str]:
    if _TESSERACT_CMD_ENV:
        candidate = Path(_TESSERACT_CMD_ENV)
        if candidate.exists():
            return str(candidate)

    detected = shutil.which("tesseract")
    if detected:
        return detected

    return None


_TESSERACT_CMD = _resolve_tesseract_command()
OCR_AVAILABLE = _TESSERACT_CMD is not None
if OCR_AVAILABLE:
    pytesseract.pytesseract.tesseract_cmd = _TESSERACT_CMD

SKIP_OCR_CHECK = os.getenv("SKIP_OCR_CHECK") == "1"

_OCR_WARNING_EMITTED = False
_OCR_READY_LOGGED = False


def warn_missing_ocr_once() -> None:
    global _OCR_WARNING_EMITTED

    if OCR_AVAILABLE or _OCR_WARNING_EMITTED:
        return

    print(
        "Warning: Tesseract OCR executable not found. "
        "Scanned PDFs may yield empty text. Install Tesseract or set the "
        "TESSERACT_CMD environment variable to its path."
    )
    _OCR_WARNING_EMITTED = True


def print_tesseract_setup_help() -> None:
    print("Tesseract OCR is required for extracting text from scanned PDFs.")
    print("Setup steps (Windows):")
    print("  1. Install Tesseract OCR, e.g. from https://github.com/UB-Mannheim/tesseract/wiki")
    print("  2. During installation, select the Arabic language data (ara).")
    print(
        "  3. Ensure the executable is on PATH or set TESSERACT_CMD to the full path, "
        "for example:"
    )
    print("     setx TESSERACT_CMD \"C:\\Program Files\\Tesseract-OCR\\tesseract.exe\"")
    print("  4. Run `tesseract --list-langs` to verify that 'ara' is listed.")


def ensure_ocr_ready() -> bool:
    global _OCR_READY_LOGGED

    if SKIP_OCR_CHECK:
        if not OCR_AVAILABLE:
            warn_missing_ocr_once()
        return True

    if not OCR_AVAILABLE:
        warn_missing_ocr_once()
        print_tesseract_setup_help()
        return False

    try:
        version = pytesseract.get_tesseract_version()
    except Exception as exc:  # noqa: BLE001
        print(f"Unable to launch Tesseract at '{_TESSERACT_CMD}': {exc}")
        print_tesseract_setup_help()
        return False

    try:
        available_langs = set(pytesseract.get_languages(config=OCR_CONFIG))
    except pytesseract.TesseractError as exc:
        print(f"Could not list Tesseract languages: {exc}")
        available_langs = set()

    required_langs = {lang.strip() for lang in OCR_LANG.split("+") if lang.strip()}
    missing_langs = required_langs - available_langs

    if missing_langs:
        print(
            "Tesseract is installed but missing required languages: "
            + ", ".join(sorted(missing_langs))
        )
        print("Install the missing language data and try again.")
        print_tesseract_setup_help()
        return False

    if not _OCR_READY_LOGGED:
        lang_list = ", ".join(sorted(required_langs)) or "<none>"
        print(
            f"Using Tesseract {version} at '{_TESSERACT_CMD}' with languages: {lang_list}."
        )
        _OCR_READY_LOGGED = True

    return True


def extract_text_with_ocr(page: fitz.Page) -> str:
    if not OCR_AVAILABLE:
        warn_missing_ocr_once()
        return ""

    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
    mode = "RGB" if pix.alpha == 0 else "RGBA"
    image = Image.frombytes(mode, (pix.width, pix.height), pix.samples)

    try:
        return pytesseract.image_to_string(
            image,
            lang=OCR_LANG,
            config=OCR_CONFIG,
        ).strip()
    except pytesseract.TesseractError as exc:
        print(f"OCR failed on page {page.number} with error: {exc}")
        return ""


def extract_page_text(page: fitz.Page) -> str:
    text = page.get_text().strip()
    if text:
        return text

    return extract_text_with_ocr(page)


def determine_subcategory(root_folder: Path, current_dir: Path) -> str:
    """Return the subcategory label based on the directory structure."""
    relative_parts = current_dir.relative_to(root_folder).parts

    if not relative_parts:
        return root_folder.name

    if len(relative_parts) == 1:
        return relative_parts[0]

    return f"{relative_parts[0]} - {relative_parts[1]}"


def extract_pdf_texts(root_folder: Path) -> Dict[str, str]:
    """Walk the folder tree and aggregate PDF text by subcategory."""
    aggregated_texts: Dict[str, str] = defaultdict(str)

    for dirpath, _dirnames, filenames in os.walk(root_folder):
        current_dir = Path(dirpath)

        for filename in filenames:
            if not filename.lower().endswith(".pdf"):
                continue

            pdf_path = current_dir / filename
            subcategory = determine_subcategory(root_folder, current_dir)
            print(f"Processing: {pdf_path.name} -> {subcategory}")

            try:
                with fitz.open(pdf_path) as doc:
                    print(f"  Opening PDF with {len(doc)} pages...")
                    for page_num, page in enumerate(doc, 1):
                        page_text = extract_page_text(page)
                        if page_text:
                            aggregated_texts[subcategory] += page_text + "\n"
                        if page_num % 5 == 0:  # Progress every 5 pages
                            print(f"    Processed {page_num}/{len(doc)} pages...")
            except Exception as exc:  # noqa: BLE001
                print(f"Error reading {pdf_path}: {exc}")

    return aggregated_texts


def persist_texts(output_folder: Path, subcategory_texts: Dict[str, str]) -> None:
    """Write each subcategory's text to a separate UTF-8 file."""
    output_folder.mkdir(exist_ok=True)

    for subcategory, text in subcategory_texts.items():
        safe_filename = f"{subcategory}.txt".replace("/", "_")
        output_path = output_folder / safe_filename
        if not text.strip():
            print(
                f"Warning: No text extracted for subcategory '{subcategory}'. "
                "The output file will be empty."
            )
        output_path.write_text(text, encoding="utf-8")


def main() -> None:
    if not ROOT_FOLDER.exists():
        print(f"Source folder '{ROOT_FOLDER}' not found. Nothing to process.")
        return

    print(f"Scanning for PDFs in: {ROOT_FOLDER}")
    
    # Count PDFs first
    pdf_count = 0
    for dirpath, _dirnames, filenames in os.walk(ROOT_FOLDER):
        pdf_count += sum(1 for f in filenames if f.lower().endswith(".pdf"))
    
    if pdf_count == 0:
        print("No PDF files found in the source directory.")
        return
    
    print(f"Found {pdf_count} PDF files to process.")
    
    if not ensure_ocr_ready():
        return
    
    subcategory_texts = extract_pdf_texts(ROOT_FOLDER)
    persist_texts(OUTPUT_FOLDER, subcategory_texts)
    print(f"Text extraction complete. Files saved in '{OUTPUT_FOLDER}' folder.")


if __name__ == "__main__":
    main()
