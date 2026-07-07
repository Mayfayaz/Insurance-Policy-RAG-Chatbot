import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Insurance Policy RAG Chatbot", layout="wide")

st.title("Insurance Policy RAG Chatbot")
st.write("Upload insurance policy PDFs, handbooks, or FAQs and ask coverage questions.")

uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

if uploaded_file:
    if st.button("Index Document"):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
        response = requests.post(f"{API_URL}/upload", files=files)
        if response.ok:
            st.success(response.json()["message"])
            st.write(response.json())
        else:
            st.error(response.text)

question = st.text_input("Ask a question", placeholder="Am I covered if hail damages my car?")

if st.button("Ask") and question:
    response = requests.post(
        f"{API_URL}/chat",
        json={"question": question, "top_k": 5},
    )

    if response.ok:
        data = response.json()
        st.subheader("Answer")
        st.write(data["answer"])

        st.subheader("Sources")
        for source in data["sources"]:
            st.markdown(f"**{source['source']} — page {source.get('page', 'N/A')}**")
            st.caption(source["excerpt"])
    else:
        st.error(response.text)
