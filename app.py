
import streamlit as st

st.set_page_config(
    page_title="TroubleMap",
    page_icon="🧭",
    layout="wide"
)

st.title("🧭 TroubleMap")

st.caption(
    "Enterprise Knowledge & Troubleshooting Intelligence Platform"
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Documents Indexed", "0")

with col2:
    st.metric("Total Chunks", "0")

with col3:
    st.metric("Queries Processed", "0")

st.divider()

st.subheader("Welcome to TroubleMap")

st.write(
    "Find reliable technical solutions using your organization's "
    "knowledge base."
)

st.info(
    "Your knowledge base is currently empty. "
    "Document ingestion will be implemented in the next phase."
)
