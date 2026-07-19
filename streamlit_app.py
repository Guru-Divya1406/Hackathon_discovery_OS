"""DiscoveryOS -- Streamlit edition.

One pure-Python file for the whole UI: upload research, run the deep agent,
read the prioritized report. No HTML/CSS/JS files anywhere.

Run with: streamlit run streamlit_app.py
"""

import os
import uuid

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from agent import build_agent  # noqa: E402
from ingest import ingest_file, reset_collection  # noqa: E402

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {"txt", "pdf", "docx", "csv"}
SEGMENTS = ["enterprise", "smb", "free", "healthcare", "finance", "unknown"]

st.set_page_config(page_title="DiscoveryOS", page_icon="🧭", layout="centered")


@st.cache_resource(show_spinner=False)
def get_agent():
    """Built once per process and reused across reruns/interactions."""
    return build_agent()


if "ingested_files" not in st.session_state:
    st.session_state.ingested_files = []
if "report_markdown" not in st.session_state:
    st.session_state.report_markdown = None


st.title("🧭 DiscoveryOS")
st.caption("Product Discovery & User Research Intelligence")

# ---------------------------------------------------------------------------
# Step 1: Upload
# ---------------------------------------------------------------------------
st.header("1. Upload research")
st.caption("Interview transcripts, survey CSVs, support ticket exports, PDFs, or Word docs.")

col1, col2 = st.columns([1, 2])
with col1:
    segment = st.selectbox("Segment", SEGMENTS, index=len(SEGMENTS) - 1)
with col2:
    uploaded_files = st.file_uploader(
        "Files",
        type=list(ALLOWED_EXTENSIONS),
        accept_multiple_files=True,
    )

if st.button("Upload", disabled=not uploaded_files):
    with st.spinner("Parsing, chunking, and embedding..."):
        for f in uploaded_files:
            stored_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4()}_{f.name}")
            with open(stored_path, "wb") as out:
                out.write(f.getbuffer())

            try:
                n_chunks = ingest_file(stored_path, f.name, segment)
                st.session_state.ingested_files.append(
                    {"filename": f.name, "segment": segment, "chunks": n_chunks}
                )
            except Exception as exc:  # noqa: BLE001
                st.error(f"Failed to ingest {f.name}: {exc}")
    st.success(f"Ingested {len(uploaded_files)} file(s).")

if st.session_state.ingested_files:
    st.table(st.session_state.ingested_files)

# ---------------------------------------------------------------------------
# Step 2: Analyze
# ---------------------------------------------------------------------------
st.header("2. Generate report")
st.caption(
    "The agent searches all ingested research, extracts recurring pain points, "
    "groups them by theme and segment, and ranks them by impact."
)

run_col, reset_col = st.columns([1, 1])

with run_col:
    run_clicked = st.button(
        "Run Discovery Agent",
        type="primary",
        disabled=not st.session_state.ingested_files,
    )

with reset_col:
    if st.button("Start Over"):
        reset_collection()
        st.session_state.ingested_files = []
        st.session_state.report_markdown = None
        st.rerun()

if run_clicked:
    with st.spinner("Agent is analyzing your research... this can take a minute."):
        try:
            agent = get_agent()
            result = agent.invoke(
                {
                    "messages": (
                        "Analyze all ingested customer research and generate "
                        "the prioritized problem-space report now."
                    )
                }
            )
            st.session_state.report_markdown = result["messages"][-1].content
        except Exception as exc:  # noqa: BLE001
            st.error(f"Analysis failed: {exc}")

# ---------------------------------------------------------------------------
# Step 3: Report
# ---------------------------------------------------------------------------
if st.session_state.report_markdown:
    st.header("3. Prioritized problem space report")
    st.markdown(st.session_state.report_markdown)
    st.download_button(
        "Download Markdown",
        data=st.session_state.report_markdown,
        file_name="discoveryos-report.md",
        mime="text/markdown",
    )
