
import os
import fitz
import streamlit as st

from PIL import Image
from io import BytesIO
from google import genai


def extract_handwritten_document(uploaded_file):

    try:
        # Get Gemini API key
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

        # Read PDF pages or image
        if file_type == "application/pdf":

            pdf_document = fitz.open(
                stream=file_bytes,
                filetype="pdf"
            )

            pages = []

            for page in pdf_document:

                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )

                image = Image.open(
                    BytesIO(pix.tobytes("png"))
                ).convert("RGB")

                pages.append(image)

            pdf_document.close()

        elif file_type.startswith("image/"):

            image = Image.open(
                BytesIO(file_bytes)
            ).convert("RGB")

            pages = [image]

        else:
            return "Unsupported file format."

        results = []

        for page_number, image in enumerate(pages, start=1):

            prompt = """
You are MediSimplify AI, a medical handwriting extraction assistant.

Carefully read the handwritten medical prescription.

Extract only information that is actually visible.
Never guess medicine names, strengths, dosages or instructions.

Return the extracted information using EXACTLY this structure:

## Prescription Overview

Write a short description of the document.

## Medicines

For every medicine, use this format:

### Medicine 1
- Medicine Name:
- Strength:
- Dosage:
- Frequency:
- Duration:
- Food Instructions:

Repeat for each medicine found.

If a detail is not visible, write "Not clearly mentioned".
If a medicine name is uncertain, write "[Unclear - verify with doctor]".

## Doctor's Instructions

List observations and instructions written by the doctor.

## Tests Mentioned

List any medical tests written in the prescription.

If no tests are mentioned, write "None clearly mentioned".

## Follow-up Instructions

List follow-up dates or instructions, if visible.

## Unclear Handwriting

List every word or detail that could not be read confidently.

If everything is readable, write "No major unclear text identified".

IMPORTANT SAFETY RULES:

1. Do not invent any medicine or dosage.
2. Preserve the original handwritten meaning.
3. Do not convert unclear handwriting into a guessed medicine name.
4. Do not recommend additional medicines.
5. Do not suggest changing prescribed treatment.
6. Separate extracted information from interpretation.
7. Do not provide a diagnosis.
8. Return clean Markdown only.
"""

            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt, image]
            )

            page_text = (response.text or "").strip()

            results.append(
                f"## Page {page_number}\n\n{page_text}"
            )

        return "\n\n".join(results)

    except Exception as e:

        return f"Document processing error: {str(e)}"
