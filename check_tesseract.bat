@echo off
echo Checking Tesseract OCR installation...
echo.

echo Checking if Tesseract is in PATH...
where tesseract >nul 2>&1
if %errorlevel% equ 0 (
    echo ✓ Tesseract found in PATH
    tesseract --version
) else (
    echo ✗ Tesseract not found in PATH
)

echo.
echo Checking TESSERACT_CMD environment variable...
if defined TESSERACT_CMD (
    echo ✓ TESSERACT_CMD is set to: %TESSERACT_CMD%
    if exist "%TESSERACT_CMD%" (
        echo ✓ Tesseract executable exists
        "%TESSERACT_CMD%" --version
    ) else (
        echo ✗ Tesseract executable not found at specified path
    )
) else (
    echo ✗ TESSERACT_CMD not set
)

echo.
echo Checking available languages...
if defined TESSERACT_CMD (
    if exist "%TESSERACT_CMD%" (
        "%TESSERACT_CMD%" --list-langs
    )
) else (
    where tesseract >nul 2>&1
    if %errorlevel% equ 0 (
        tesseract --list-langs
    ) else (
        echo Cannot check languages - Tesseract not found
    )
)

echo.
echo Checking OCR environment variables...
if defined OCR_LANG (
    echo OCR_LANG = %OCR_LANG%
) else (
    echo OCR_LANG not set (will use default: ara+eng)
)

if defined OCR_CONFIG (
    echo OCR_CONFIG = %OCR_CONFIG%
) else (
    echo OCR_CONFIG not set (will use default: --psm 6)
)

if defined SKIP_OCR_CHECK (
    echo SKIP_OCR_CHECK = %SKIP_OCR_CHECK%
) else (
    echo SKIP_OCR_CHECK not set (good - OCR checks enabled)
)

echo.
pause