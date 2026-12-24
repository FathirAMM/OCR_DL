# OCR_DL: Sri Lankan driving licence reader

A small Streamlit app. Upload a photo of the front of a Sri Lankan driving licence and it
reads the text with Tesseract OCR, then pulls out:

- Name (field 1,2)
- Date of birth (field 3)
- NIC number (field 4d, old `123456789V` or new 12-digit)
- Licence number (field 5)
- Address (field 8)

> A newer, tested version that also reads passports and vehicle CR books (with PaddleOCR)
> is in the **COMMON_OCR** repository.

## Run it

1. Install Tesseract with the English and Sinhala language packs:
   - Ubuntu/Debian: `sudo apt install tesseract-ocr tesseract-ocr-eng tesseract-ocr-sin`
   - macOS: `brew install tesseract tesseract-lang`
   - Windows: install from the UB Mannheim build and tick Sinhala, then set
     `pytesseract.pytesseract.tesseract_cmd` in `ui6_DL_Deploy.py` if needed.
2. Install the Python packages and start the app:
   ```bash
   pip install -r requirements.txt
   streamlit run ui6_DL_Deploy.py
   ```

On Streamlit Community Cloud, `packages.txt` installs Tesseract and the language packs.
The app only asks Tesseract for language packs that are installed, so a missing pack no
longer breaks every image. JPG, PNG and iPhone HEIC photos are accepted, and rotated
phone photos are straightened first.

## Files

- `ui6_DL_Deploy.py`: the Streamlit app
- `dl_parser.py`: turns the OCR text into fields (no Tesseract needed)
- `tests/`: tests for the parser

## Tests

```bash
python -m unittest discover -s tests -v
```

The sample in the tests is made up, not a real licence.
