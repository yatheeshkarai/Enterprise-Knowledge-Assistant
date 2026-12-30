
import streamlit as st

from frontend.api_client import (
    upload_document,
    get_documents,
    delete_document,
    ask_question
)

st.set_page_config(
    page_title="Enterprise Knowledge Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Enterprise Knowledge Assistant")

st.caption(
    "AI-powered document search and question answering"
)

# Sidebar
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Choose a section",
    ["Chat", "Upload Documents", "Manage Documents"]
)

# Upload Documents
if page == "Upload Documents":

    st.header("Upload Documents")

    uploaded_file = st.file_uploader(
        "Choose a PDF or DOCX file",
        type=["pdf", "docx"]
    )

    if uploaded_file is not None:

        st.write("Selected file:", uploaded_file.name)

        if st.button("Upload Document"):

            try:
                with st.spinner("Uploading and processing..."):
                    result = upload_document(uploaded_file)

                st.success(result["message"])

                st.json(result)

            except Exception as e:
                st.error(f"Upload failed: {e}")

# Manage Documents
elif page == "Manage Documents":

    st.header("Manage Documents")

    if st.button("Refresh Documents"):
        st.rerun()

    try:
        result = get_documents()

        st.write(
            "Total documents:",
            result["total_documents"]
        )

        for document in result["documents"]:

            col1, col2 = st.columns([4, 1])

            with col1:
                st.write(
                    f"**{document['filename']}** "
                    f"(ID: {document['document_id']})"
                )

            with col2:
                if st.button(
                    "Delete",
                    key=f"delete_{document['document_id']}"
                ):
                    delete_document(document["document_id"])
                    st.success("Document deleted.")
                    st.rerun()

    except Exception as e:
        st.error(f"Unable to load documents: {e}")

# Chat
elif page == "Chat":

    st.header("Ask Your Documents")

    question = st.text_input(
        "Enter your question",
        placeholder="What is the company password policy?"
    )

    if st.button("Ask AI"):

        if question.strip():

            try:
                with st.spinner("Generating answer..."):
                    result = ask_question(question)

                st.subheader("AI Answer")
                st.write(result["answer"])

                st.subheader("Sources")

                for source in result.get("sources", []):
                    st.write(
                        f"- {source['filename']} "
                        f"(Page {source['page_number']})"
                    )

            except Exception as e:
                st.error(f"Unable to generate answer: {e}")

        else:
            st.warning("Please enter a question.")