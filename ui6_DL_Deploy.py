"""Driving licence information extractor (Tesseract version).

A newer, tested version that also reads passports and CR books lives in the
COMMON_OCR repository.
"""
import pytesseract
import streamlit as st
from PIL import Image, ImageOps

from dl_parser import parse_licence_text, tesseract_config

try:  # lets iPhone photos (.heic) be opened too
    from pillow_heif import register_heif_opener

    register_heif_opener()
    IMAGE_TYPES = ["jpg", "jpeg", "png", "heic"]
except ImportError:
    IMAGE_TYPES = ["jpg", "jpeg", "png"]

# On Windows, point to Tesseract if it isn't on PATH:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'


@st.cache_data(show_spinner=False)
def ocr_config() -> str:
    try:
        return tesseract_config(set(pytesseract.get_languages(config="")))
    except Exception:
        return tesseract_config({"eng"})


def extract_information(image):
    """OCR the image and pull out the licence fields."""
    image = ImageOps.exif_transpose(image).convert("RGB")  # phone photos are often rotated
    text = pytesseract.image_to_string(image, config=ocr_config()).lower()
    return parse_licence_text(text), text


st.title("🪪 Driving License Information Extractor")

uploaded_file = st.file_uploader("Upload an image", type=IMAGE_TYPES)

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", use_container_width=True)

    try:
        with st.spinner("Reading the licence..."):
            fields, extracted_text = extract_information(image)
    except pytesseract.TesseractNotFoundError:
        st.error("Tesseract is not installed. Install it (see README) and try again.")
        st.stop()

    labels = {
        "name": "Name",
        "dl_id": "Driving License ID",
        "nic": "NIC Number",
        "dob": "Date of Birth",
        "address": "Address",
    }
    found = {labels[k]: v for k, v in fields.items() if v}
    if found:
        for label, value in found.items():
            st.write(f"**{label}:**", value)
    else:
        st.warning("No fields found. Try a sharper, straight photo of the front of the licence.")

    with st.expander("Extracted Text"):
        st.text(extracted_text)
