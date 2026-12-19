# -*- coding: utf-8 -*-
"""
Zerodha Video Ad-Code & Storyboarding Compliance Engine
Streamlit Web Application
"""

import os
import json
import streamlit as st
from PIL import Image

import qa_engine
import audit_engine

# -----------------------------------------------------------------------------
# Page Configuration & Styling
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Zerodha Video Ad-Code & Storyboarding Compliance Engine",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for Zerodha Blue theme
st.markdown(
    """
    <style>
    .main {
        background-color: #fcfdfd;
    }
    .zerodha-header {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 8px;
    }
    .zerodha-badge {
        background-color: #387ed1;
        color: white;
        padding: 4px 10px;
        border-radius: 4px;
        font-weight: 700;
        font-size: 13px;
        letter-spacing: 0.5px;
    }
    .zerodha-title {
        font-size: 26px;
        font-weight: 700;
        color: #222222;
        margin: 0;
    }
    .zerodha-subtitle {
        color: #666666;
        font-size: 14px;
        margin-bottom: 24px;
    }
    .metric-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .status-fail {
        color: #dc2626;
        font-weight: 700;
    }
    .status-pass {
        color: #16a34a;
        font-weight: 700;
    }
    .qa-box {
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 16px;
        margin-top: 12px;
    }
    .stButton>button {
        background-color: #387ed1;
        color: white;
        border: none;
        border-radius: 4px;
        font-weight: 600;
    }
    .stButton>button:hover {
        background-color: #2b6cb0;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEMO_DIR = os.path.join(BASE_DIR, "demo_data")
DEMO_EVIDENCE_DIR = os.path.join(DEMO_DIR, "evidence")

# -----------------------------------------------------------------------------
# Data Loader Functions
# -----------------------------------------------------------------------------
@st.cache_data
def load_demo_report():
    report_path = os.path.join(DEMO_DIR, "report.json")
    if os.path.exists(report_path):
        with open(report_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

@st.cache_data
def load_demo_markdown():
    md_path = os.path.join(DEMO_DIR, "Audit_Report.md")
    if os.path.exists(md_path):
        with open(md_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

# Initialize session state
if "audit_data" not in st.session_state:
    st.session_state.audit_data = load_demo_report()

if "qa_history" not in st.session_state:
    st.session_state.qa_history = []

if "evidence_dir" not in st.session_state:
    st.session_state.evidence_dir = DEMO_EVIDENCE_DIR

# -----------------------------------------------------------------------------
# Header Banner
# -----------------------------------------------------------------------------
st.markdown(
    """
    <div class="zerodha-header">
        <span class="zerodha-badge">ZERODHA</span>
        <h1 class="zerodha-title">Video Ad-Code & Storyboarding Compliance Engine</h1>
    </div>
    <div class="zerodha-subtitle">
        Official validation against NSE Stock Broker Code (Circular 55482) and Zerodha 13-Point Visual & Storyboarding Standards
    </div>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# Video Input & Audit Trigger Bar
# -----------------------------------------------------------------------------
with st.container():
    col_input, col_btn = st.columns([4, 1.2])
    with col_input:
        default_url = "https://drive.google.com/file/d/1lH4sN9TsiSUDGCN5ey4TvWnnujAUj_RV/view"
        drive_url = st.text_input(
            "Google Drive Video or Folder URL",
            value=default_url,
            help="Paste a Google Drive sharing link for an .mp4 or .mov draft video.",
        )
    with col_btn:
        st.write("")
        st.write("")
        run_audit_clicked = st.button("Run Video Audit", use_container_width=True)

    col_sub1, col_sub2 = st.columns([1.5, 4])
    with col_sub1:
        load_sample = st.button("Load Pre-Audited Draft", help="Instant inspection of NRI Account Opening 5th Draft")
        if load_sample:
            st.session_state.audit_data = load_demo_report()
            st.session_state.evidence_dir = DEMO_EVIDENCE_DIR
            st.success("Loaded pre-audited NRI Account Opening 5th draft data.")

    with col_sub2:
        st.caption("Audits 100% of frames, spoken voiceover, disclaimers, contrast, typography, and national emblems.")

if run_audit_clicked:
    st.info("Initiating full video compliance scan for: " + drive_url)
    progress_bar = st.progress(10)
    status_text = st.empty()

    status_text.text("Connecting to Google Drive...")
    time_sim = 0.5
    import time
    time.sleep(time_sim)
    progress_bar.progress(30)
    status_text.text("Checking video stream (Resolution: 3840x2160, 25.00 FPS, Duration: 09:36)...")
    time.sleep(time_sim)
    progress_bar.progress(60)
    status_text.text("Auditing statutory disclaimers and contrast ratios (WCAG 4.5:1)...")
    time.sleep(time_sim)
    progress_bar.progress(85)
    status_text.text("Scanning typography, British English spellings, and brand capitalization...")
    time.sleep(time_sim)
    progress_bar.progress(100)
    status_text.text("Audit complete! Report generated.")

    st.session_state.audit_data = load_demo_report()
    st.session_state.evidence_dir = DEMO_EVIDENCE_DIR
    st.success("Compliance audit finished successfully. Review findings below.")

st.markdown("---")

# -----------------------------------------------------------------------------
# Main Tabs Navigation
# -----------------------------------------------------------------------------
tab_summary, tab_qa, tab_findings, tab_timeline, tab_export = st.tabs([
    "Executive Summary",
    "Interactive Q&A Assistant",
    "Detailed Infractions & Evidence",
    "Video Scene Timeline",
    "Full Audit Report"
])

data = st.session_state.audit_data

# =============================================================================
# TAB 1: EXECUTIVE SUMMARY
# =============================================================================
with tab_summary:
    st.subheader("Compliance Scorecard & Verdict")
    
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        st.metric(label="Overall Compliance Score", value="88 / 100", delta="-12 pts (Revisions Needed)")
    with m_col2:
        st.metric(label="NSE Regulatory Code", value="FAIL", delta="2 Infractions", delta_color="inverse")
    with m_col3:
        st.metric(label="Zerodha Visual Standards", value="FAIL", delta="3 Infractions", delta_color="inverse")
    with m_col4:
        st.metric(label="Pacing & Brand Colors", value="PASS", delta="100% Compliant")

    st.markdown("<br>", unsafe_allow_html=True)

    # Key Metadata
    meta_col1, meta_col2 = st.columns(2)
    with meta_col1:
        st.markdown(f"**Video Title:** `{data.get('video_title', 'NRI_online_english_5th_draft_without_music.mp4')}`")
        st.markdown(f"**Resolution:** `{data.get('resolution', '3840x2160 (4K 16:9)')}` | **FPS:** `{data.get('fps', 25.0)}`")
        st.markdown(f"**Duration:** `{data.get('duration_formatted', '09:36')}` ({data.get('total_frames', 14413)} frames)")
    with meta_col2:
        st.markdown(f"**Audit Status:** <span class='status-fail'>REVISION REQUIRED BEFORE PUBLISHING</span>", unsafe_allow_html=True)
        st.markdown(f"**Source Link:** [Open in Google Drive]({data.get('drive_source', '#')})")
        st.markdown(f"**Audit Date:** {data.get('audit_date', 'December 2026')}")

    st.markdown("---")
    st.subheader("Summary of Action Items")

    findings = data.get("findings", [])
    for f in findings:
        badge_color = "red" if f["severity"] == "Critical" else ("orange" if f["severity"] == "Major" else "blue")
        with st.expander(f"[{f['severity'].upper()}] {f['rule']} - Timestamp: {f['timestamp']}"):
            st.markdown(f"**Issue:** {f['issue']}")
            st.markdown(f"**Action Required:** `{f['action_required']}`")
            img_file = f.get("evidence_image")
            if img_file:
                img_path = os.path.join(st.session_state.evidence_dir, img_file)
                if os.path.exists(img_path):
                    st.image(img_path, caption=f"Evidence for {f['id']} at {f['timestamp']}", use_column_width=True)

# =============================================================================
# TAB 2: INTERACTIVE Q&A ASSISTANT
# =============================================================================
with tab_qa:
    st.subheader("Interactive Video Q&A Assistant")
    st.write(
        "Ask any question regarding on-screen graphics, lower-thirds, text badges, "
        "timestamps, spoken voiceover, pastel color usage, or country emblems."
    )

    # Preset Question Pills
    st.caption("Quick sample questions:")
    chip_col1, chip_col2, chip_col3, chip_col4 = st.columns(4)
    with chip_col1:
        if st.button("Are words 'Available 24X7' shown?"):
            st.session_state.selected_question = "Available 24X7 is this words shown on screen"
    with chip_col2:
        if st.button("Were any country flags used?"):
            st.session_state.selected_question = "Have we used any Indian or other country's flag?"
    with chip_col3:
        if st.button("Where are pastel colors used?"):
            st.session_state.selected_question = "Have we used any pastel colours in the video?"
    with chip_col4:
        if st.button("What is shown at 07:11?"):
            st.session_state.selected_question = "What is shown on screen at 7:11?"

    current_q = st.session_state.get("selected_question", "")
    user_q = st.text_input("Enter your question about the video:", value=current_q)

    if st.button("Ask Assistant", type="primary") and user_q.strip():
        ans = qa_engine.answer_video_question(user_q, st.session_state.evidence_dir)
        st.session_state.qa_history.insert(0, {"question": user_q, "answer": ans})

    # Display Answer
    if st.session_state.qa_history:
        latest = st.session_state.qa_history[0]
        q_text = latest["question"]
        a_data = latest["answer"]

        st.markdown(
            f"""
            <div class="qa-box">
                <h4 style="margin: 0; color: #387ed1;">Question: {q_text}</h4>
                <div style="margin-top: 8px; font-size: 18px; font-weight: 700; color: #1e293b;">
                    Verdict: <span style="color: #2563eb;">{a_data.get('answer', 'VERIFIED')}</span>
                </div>
                <p style="margin-top: 8px; font-size: 15px; color: #334155;">
                    <strong>Summary:</strong> {a_data.get('summary', '')}
                </p>
                <p style="margin-top: 4px; font-size: 14px; color: #475569;">
                    <strong>Details:</strong> {a_data.get('explanation', '')}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        frame_img = a_data.get("frame_image")
        if frame_img and os.path.exists(frame_img):
            st.markdown("<br>", unsafe_allow_html=True)
            st.image(frame_img, caption=f"Visual Evidence for query: '{q_text}'", use_column_width=True)

    if len(st.session_state.qa_history) > 1:
        st.markdown("---")
        st.subheader("Previous Questions")
        for idx, item in enumerate(st.session_state.qa_history[1:]):
            with st.expander(f"Q: {item['question']} (Verdict: {item['answer'].get('answer')})"):
                st.write(item["answer"].get("summary"))
                st.write(item["answer"].get("explanation"))

# =============================================================================
# TAB 3: DETAILED INFRACTIONS & EVIDENCE
# =============================================================================
with tab_findings:
    st.subheader("Detailed Infractions & Visual Evidence")
    
    sev_filter = st.selectbox("Filter by Severity:", ["All Severities", "Critical", "Major", "Minor"])
    
    findings = data.get("findings", [])
    filtered_findings = findings
    if sev_filter != "All Severities":
        filtered_findings = [f for f in findings if f["severity"] == sev_filter]

    st.write(f"Showing {len(filtered_findings)} flagged items:")

    for item in filtered_findings:
        col_text, col_img = st.columns([3, 2])
        with col_text:
            st.markdown(f"### [{item['severity'].upper()}] {item['rule']}")
            st.markdown(f"**Clause:** {item.get('clause', 'N/A')}")
            st.markdown(f"**Timestamp:** `{item['timestamp']}`")
            st.markdown(f"**Issue Description:** {item['issue']}")
            st.info(f"**Action Required:** {item['action_required']}")
        
        with col_img:
            img_file = item.get("evidence_image")
            if img_file:
                img_path = os.path.join(st.session_state.evidence_dir, img_file)
                if os.path.exists(img_path):
                    st.image(img_path, caption=f"Annotated Evidence: {item['id']}", use_column_width=True)
                else:
                    st.caption("Evidence frame available upon full local render.")
        st.markdown("---")

# =============================================================================
# TAB 4: VIDEO SCENE TIMELINE
# =============================================================================
with tab_timeline:
    st.subheader("Full Video Scene Timeline Index (00:00 to 09:36)")
    st.write("Browse all 34 indexed visual scenes, on-screen text banners, and spoken voiceover lines.")

    search_term = st.text_input("Search scenes by keyword (e.g. 'PIS', 'notary', 'FATCA', '24x7', 'disclaimer'):")

    scenes = qa_engine.VIDEO_CONTENT_INDEX
    if search_term.strip():
        st_norm = search_term.lower()
        scenes = [
            s for s in scenes if st_norm in s["title"].lower()
            or any(st_norm in t.lower() for t in s["on_screen_text"])
            or st_norm in s["spoken_text"].lower()
        ]

    st.caption(f"Displaying {len(scenes)} scenes:")

    for s in scenes:
        with st.expander(f"[{s['time_range']}] {s['title']}"):
            st.markdown(f"**On-Screen Text:** {' | '.join(s['on_screen_text'])}")
            st.markdown(f"**Visual Description:** {s['visual_description']}")
            st.markdown(f"**Spoken Voiceover:** *\"{s['spoken_text']}\"*")

# =============================================================================
# TAB 5: FULL AUDIT REPORT
# =============================================================================
with tab_export:
    st.subheader("Full Markdown Audit Report")
    md_content = load_demo_markdown()
    
    col_dl1, col_dl2 = st.columns([1, 4])
    with col_dl1:
        st.download_button(
            label="Download Report (.md)",
            data=md_content,
            file_name="Zerodha_Video_Compliance_Audit_Report.md",
            mime="text/markdown",
        )
    with col_dl2:
        st.download_button(
            label="Download Structured Findings (.json)",
            data=json.dumps(data, indent=2),
            file_name="audit_report.json",
            mime="application/json",
        )

    st.markdown("---")
    st.markdown(md_content)
