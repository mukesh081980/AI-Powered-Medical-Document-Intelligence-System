
import streamlit as st
from dotenv import load_dotenv
from handwriting_service import extract_handwritten_document

load_dotenv()

st.set_page_config(
    page_title="MediSimplify Handwriting Test",
    page_icon="📝",
    layout="wide"
)

st.title("MediSimplify AI")
st.subheader("Handwritten Prescription Recognition")

st.write(
    "Upload a handwritten prescription or medical note."
)

uploaded_file = st.file_uploader(
    "Upload your document",
    type=["png", "jpg", "jpeg", "pdf"]
)

if uploaded_file:

    st.success("Document uploaded successfully!")

    if uploaded_file.type.startswith("image/"):
        st.image(uploaded_file, width=500)

    if st.button("Read Handwritten Document"):

        with st.spinner("Gemini AI is reading your document..."):

            result = extract_handwritten_document(uploaded_file)

        st.subheader("Extracted Information")

        st.text_area(
            "Recognized medical text",
            result,
            height=400
        )

        st.download_button(
            "Download Extracted Text",
            result,
            file_name="medical_notes.txt"
        )

        st.warning(
            "Verify all medicine names and dosage "
            "instructions with a healthcare professional."
        )
