# Tesseract OCR Installation Guide

## Quick Setup Script (Windows)

Run these commands in PowerShell **as Administrator**:

```powershell
# Clear any OCR bypass flag if previously set
setx SKIP_OCR_CHECK ""

# Install Tesseract manually (recommended)
# Download from: https://github.com/UB-Mannheim/tesseract/wiki

# During installation make sure to check "Arabic (ara)" language pack

# Set the executable path (adjust if installed elsewhere)
setx TESSERACT_CMD "C:\Program Files\Tesseract-OCR\tesseract.exe"

# Restart PowerShell after setting environment variables
```

## Manual Installation Steps

1. **Download Tesseract installer**
   - Go to: https://github.com/UB-Mannheim/tesseract/wiki
   - Download the latest Windows installer (64-bit recommended)

2. **Run installer**
   - During installation, on the "Language Data" screen
   - **IMPORTANT**: Check the box for "Arabic (ara)"
   - You can also keep "English (eng)" checked

3. **Verify installation**
   ```powershell
   # Check if tesseract is in PATH
   tesseract --version
   
   # List available languages (should include 'ara')
   tesseract --list-langs
   ```

4. **If tesseract is not in PATH, set environment variable**
   ```powershell
   setx TESSERACT_CMD "C:\Program Files\Tesseract-OCR\tesseract.exe"
   ```

5. **Restart PowerShell and VS Code** to pick up new environment variables

## Verification

After installation, run this to verify everything is working:

```powershell
# Check Tesseract version
tesseract --version

# List available languages (should see 'ara' and 'eng')
tesseract --list-langs

# Run the PDF processor
& ".\.venv\Scripts\python.exe" prepare_pdfs_for_rag.py
```

You should see output like:
```
Using Tesseract 5.x.x at 'C:\Program Files\Tesseract-OCR\tesseract.exe' with languages: ara, eng.
```

## Common Issues

- **"tesseract: command not found"** → Install Tesseract or set TESSERACT_CMD
- **"ara language not available"** → Reinstall with Arabic language pack checked
- **Still getting empty files** → Check if PDFs are truly scanned images vs text-based

## Optional Configuration

```powershell
# Set OCR language (default is already ara+eng)
$env:OCR_LANG = "ara+eng"

# Adjust OCR settings for better accuracy
$env:OCR_CONFIG = "--psm 6"  # Good for uniform text blocks
# Other options: --psm 4 (multi-column), --psm 3 (auto)
```