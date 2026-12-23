import os
import fitz
import streamlit as st

from PIL import Image
from io import BytesIO
from google import genai


def _clean_prescription_text(text):
    """Remove uncertainty labels and the separate unclear-text section."""
    if not text:
        return ""

    cleaned_lines = []
    skip_unclear_section = False

    for raw_line in str(text).splitlines():
        line = raw_line.strip()

        # Stop listing unreadable text; user wants readable prescription details only.
        if line.lstrip("#").strip().lower() in {
            "unclear handwriting",
            "unreadable text",
            "unclear text"
        }:
            skip_unclear_section = True
            continue

        if skip_unclear_section:
            if line.startswith("#"):
                skip_unclear_section = False
            else:
                continue

        # Omit uncertainty placeholders rather than displaying them.
        if "[unclear" in line.lower() or "verify with doctor" in line.lower():
            continue

        # Remove empty medicine headings left behind if an entry was omitted.
        if line.lower().startswith("### medicine") and line.lower().endswith(
            ("(unclear)", "[unclear]")
        ):
            continue

        cleaned_lines.append(raw_line)

    cleaned = "\n".join(cleaned_lines)
    cleaned = cleaned.replace("\n\n\n", "\n\n").strip()
    return cleaned


def extract_handwritten_document(uploaded_file):
    try:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            try:
                api_key = st.secrets.get("GEMINI_API_KEY")
            except Exception:
                api_key = None

        if not api_key:
            return "Document processing error: Gemini API key not found."

        client = genai.Client(api_key=api_key)
        file_bytes = uploaded_file.getvalue()
        file_type = uploaded_file.type

        if file_type == "application/pdf":
            pdf_document = fitz.open(stream=file_bytes, filetype="pdf")
            pages = []
            try:
                for page in pdf_document:
                    pix = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2),
                        alpha=False
                    )
                    image = Image.open(
                        BytesIO(pix.tobytes("png"))
                    ).convert("RGB")
                    pages.append(image)
            finally:
                pdf_document.close()

        elif file_type.startswith("image/"):
            image = Image.open(BytesIO(file_bytes)).convert("RGB")
            pages = [image]
        else:
            return "Unsupported file format."

        results = []

        for page_number, image in enumerate(pages, start=1):
            prompt = """
You are MediSimplify AI. Read this handwritten prescription and extract
the information that is clearly visible.

Return ONLY the prescription details. Do not add cautions, warnings,
disclaimers, medical advice, explanations, or a separate unclear-text section.

Use this simple format:

## Prescription Details

### Medicine 1
- Medicine Name:
- Strength:
- Dosage:
- Frequency:
- Duration:
- Food Instructions:

Add another medicine section only for another medicine that can be read
clearly. Include only fields that are legible in the prescription.
Include the doctor's written instructions, tests, or follow-up details
only when they are clearly visible.

Do not guess or complete unclear handwriting. If a medicine name or
instruction cannot be read confidently, omit that medicine/detail instead
of writing an uncertainty label. Do not replace omitted details with
"Not clearly mentioned". Preserve readable wording, numbers, and units.
Return clean Markdown only.
"""

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt, image]
            )

            page_text = _clean_prescription_text(response.text or "")
            if page_text:
                results.append(f"## Page {page_number}\n\n{page_text}")

        return "\n\n".join(results).strip()

    except Exception as e:
        return f"Document processing error: {str(e)}"
