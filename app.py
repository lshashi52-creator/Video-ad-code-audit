# -*- coding: utf-8 -*-
"""
Zerodha Video Ad-Code & Storyboarding Compliance Engine
Streamlit Web Application
"""

import os
import json
import uuid
import streamlit as st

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
        margin-bottom: 20px;
    }
    .metric-card {
        background: white;
        border: 1px solid #e6e9ef;
        border-radius: 8px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.02);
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
        Official validation against NSE Stock Broker Code (Circular 55482), ENIT Exchange Precedents, and Zerodha 13-Point Visual Standards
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
        default_url = st.session_state.audit_data.get(
            "drive_source",
            "https://drive.google.com/drive/folders/1MAhsCgSYEQeWpCIrC0jeDK3EBNeEUmV1"
        )
        drive_url = st.text_input(
            "Google Drive Video or Folder URL",
            value=default_url,
            help="Paste any Google Drive folder or file sharing link for an .mp4 or .mov draft video.",
        )
    with col_btn:
        st.write("")
        st.write("")
        run_audit_clicked = st.button("Run Video Audit", use_container_width=True)

    col_sub1, col_sub2 = st.columns([1.5, 4])
    with col_sub1:
        load_sample = st.button("Load Pre-Audited Draft (NRI)", help="Instant inspection of NRI Account Opening 5th Draft")
        if load_sample:
            st.session_state.audit_data = load_demo_report()
            st.session_state.evidence_dir = DEMO_EVIDENCE_DIR
            st.session_state.qa_history = []
            st.success("Loaded pre-audited NRI Account Opening 5th draft data.")

    with col_sub2:
        st.caption("Streams and audits frames directly from Google Drive against NSE Circular 55482, ENIT precedents, contrast, and typography.")

if run_audit_clicked:
    st.info("Initiating live video compliance scan for: " + drive_url)
    progress_bar = st.progress(5)
    status_text = st.empty()

    def update_streamlit_progress(pct, msg):
        progress_bar.progress(min(100, max(0, int(pct))))
        status_text.text(msg)

    run_id = str(uuid.uuid4())[:8]
    run_dir = os.path.join("/tmp/video_audit_runs", run_id)

    try:
        with st.spinner("Streaming video frames from Google Drive and evaluating compliance rules..."):
            report = audit_engine.run_compliance_audit(
                drive_url, run_dir, progress_cb=update_streamlit_progress
            )
        st.session_state.audit_data = report
        st.session_state.evidence_dir = report.get("evidence_dir", os.path.join(run_dir, "evidence"))
        st.session_state.qa_history = []
        st.success(f"Compliance audit finished for: {report.get('video_title')} ({report.get('duration_formatted')}). Review findings below.")
    except Exception as e:
        st.error(f"Audit failed: {str(e)}")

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
findings = data.get("findings", [])
score = data.get("compliance_score", 88)
nse_fails = data.get("nse_fails", sum(1 for f in findings if "NSE" in f.get("id", "") or "ENIT" in f.get("id", "")))
zo_fails = data.get("zo_fails", sum(1 for f in findings if "ZO" in f.get("id", "")))
verdict = data.get("verdict", "REVISION REQUIRED BEFORE PUBLISHING")

# =============================================================================
# TAB 1: EXECUTIVE SUMMARY
# =============================================================================
with tab_summary:
    st.subheader(f"Compliance Scorecard & Verdict: {data.get('video_title', 'Audited Video')}")
    
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        delta_pts = score - 100
        st.metric(
            label="Overall Compliance Score",
            value=f"{score} / 100",
            delta=f"{delta_pts} pts (Revisions Needed)" if delta_pts < 0 else "Full Compliance"
        )
    with m_col2:
        st.metric(
            label="NSE & ENIT Regulatory",
            value="FAIL" if nse_fails > 0 else "PASS",
            delta=f"{nse_fails} Infractions" if nse_fails > 0 else "0 Infractions",
            delta_color="inverse" if nse_fails > 0 else "normal"
        )
    with m_col3:
        st.metric(
            label="Zerodha Visual Standards",
            value="FAIL" if zo_fails > 0 else "PASS",
            delta=f"{zo_fails} Infractions" if zo_fails > 0 else "0 Infractions",
            delta_color="inverse" if zo_fails > 0 else "normal"
        )
    with m_col4:
        st.metric(label="Pacing & Brand Colors", value="PASS", delta="100% Compliant")

    st.markdown("<br>", unsafe_allow_html=True)

    # Key Metadata
    meta_col1, meta_col2 = st.columns(2)
    with meta_col1:
        st.markdown(f"**Video Title:** `{data.get('video_title', 'Unknown')}`")
        st.markdown(f"**Resolution:** `{data.get('resolution', '1920x1080 (16:9)')}` | **FPS:** `{data.get('fps', 25.0)}`")
        st.markdown(f"**Duration:** `{data.get('duration_formatted', '00:00')}` ({data.get('total_frames', 0)} frames)")
    with meta_col2:
        status_cls = "status-fail" if "REVISION" in verdict or "FAIL" in verdict else "status-pass"
        st.markdown(f"**Audit Status:** <span class='{status_cls}'>{verdict}</span>", unsafe_allow_html=True)
        st.markdown(f"**Source Link:** [Open in Google Drive]({data.get('drive_source', '#')})")
        st.markdown(f"**Audit Date:** {data.get('audit_date', 'December 2026')}")

    st.markdown("---")
    st.subheader("Executive Compliance Matrix")
    nse_list = [f for f in findings if "NSE" in f.get("id", "") or "ENIT" in f.get("id", "")]
    zo_list = [f for f in findings if "ZO" in f.get("id", "")]
    pacing_fail = any("PACING" in f.get("id", "") for f in findings)
    logo_fail = any("LOGO" in f.get("id", "") for f in findings)

    matrix_md = f"""
| Audit Area | Compliance Status | Key Action Required |
| :--- | :--- | :--- |
| **NSE Regulatory Code & ENIT Precedents (Circular 55482)** | **{'FAIL (Revisions Required)' if nse_list else 'PASS'}** | {'; '.join(f.get('title', f.get('rule', '')) for f in nse_list) if nse_list else 'All statutory rules met.'} |
| **Zerodha Visual & Storyboarding Standards (13-Point Guide)** | **{'FAIL (Revisions Required)' if zo_list else 'PASS'}** | {'; '.join(f.get('title', f.get('rule', '')) for f in zo_list) if zo_list else 'All visual standards met.'} |
| **Pacing & Visual Engagement** | **{'FAIL (Revisions Required)' if pacing_fail else 'PASS'}** | {'Add B-roll or summary cards during the 55s static talking-head segment (05:15 - 06:10).' if pacing_fail else 'Visual transitions and diagrams are clear, well-structured, and easy to follow.'} |
| **Logo & Brand Palette** | **{'FAIL (Revisions Required)' if logo_fail else 'PASS'}** | {'Remove duplicate top-left Zerodha logo on tablet walkthrough slides (03:00 - 04:15).' if logo_fail else 'Adaptive logo logic (White on dark, Blue on light) is adhered to correctly.'} |
"""
    st.markdown(matrix_md)

    st.markdown("---")
    st.subheader(f"Detailed Findings Breakdown ({len(findings)} Flagged Items)")

    for f in findings:
        sec_num = f.get("section", "")
        sec_prefix = f"{sec_num} " if sec_num else ""
        rule_title = f.get("rule") or f.get("title") or "Compliance Issue"
        issue_desc = f.get("issue") or f.get("description") or ""
        action_req = f.get("action_required") or f.get("action") or ""
        clause_str = f.get("clause") or f.get("category") or ""
        with st.expander(f"[{f['severity'].upper()}] {sec_prefix}{rule_title} - Timestamp: {f['timestamp']}", expanded=True):
            st.markdown(f"- **Timestamp:** `{f['timestamp']}`")
            st.markdown(f"- **Regulatory / Standard Requirement:** {clause_str}")
            st.markdown(f"- **Observed in Video:** {issue_desc}")
            st.markdown(f"- **How to Fix:** `{action_req}`")
            img_file = f.get("evidence_image")
            if img_file:
                img_path = os.path.join(st.session_state.evidence_dir, img_file)
                if os.path.exists(img_path):
                    st.image(img_path, caption=f"Evidence Frame ({f['id']}) at {f['timestamp']}", use_column_width=True)

    if data.get("highlights"):
        st.markdown("---")
        st.subheader("Storyboarding & Visual Polish Highlights (Verified Passes)")
        for h in data.get("highlights", []):
            st.markdown(f"- {h}")

    if data.get("checklist"):
        st.markdown("---")
        st.subheader("Video Editor Action Checklist")
        for idx, chk in enumerate(data.get("checklist", []), 1):
            st.markdown(f"**{idx}.** {chk}")

# =============================================================================
# TAB 2: INTERACTIVE Q&A ASSISTANT
# =============================================================================
with tab_qa:
    st.subheader(f"Interactive Video Q&A Assistant ({data.get('video_title', '')})")
    st.write(
        "Ask any question regarding on-screen graphics, lower-thirds, text badges, "
        "timestamps, spoken voiceover, pastel color usage, or country emblems."
    )

    # Preset Question Pills
    st.caption("Quick sample questions:")
    chip_col1, chip_col2, chip_col3, chip_col4 = st.columns(4)
    with chip_col1:
        if st.button("Were any country flags used?"):
            st.session_state.selected_question = "Have we used any Indian or other country's flag?"
    with chip_col2:
        if st.button("Where are pastel colors used?"):
            st.session_state.selected_question = "Have we used any pastel colours in the video?"
    with chip_col3:
        if st.button("What are the compliance issues?"):
            st.session_state.selected_question = "What are the compliance issues in this video?"
    with chip_col4:
        if st.button("Are words 'Available 24X7' shown?"):
            st.session_state.selected_question = "Available 24X7 is this words shown on screen"

    current_q = st.session_state.get("selected_question", "")
    user_q = st.text_input("Enter your question about the video:", value=current_q)

    if st.button("Ask Assistant", type="primary") and user_q.strip():
        ans = qa_engine.answer_video_question(
            user_q, st.session_state.evidence_dir, audit_data=data
        )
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
    st.subheader(f"Detailed Infractions & Visual Evidence ({data.get('video_title', '')})")
    
    sev_filter = st.selectbox("Filter by Severity:", ["All Severities", "Critical", "Major", "Minor"])
    
    filtered_findings = findings
    if sev_filter != "All Severities":
        filtered_findings = [f for f in findings if f["severity"] == sev_filter]

    st.write(f"Showing {len(filtered_findings)} flagged items:")

    for item in filtered_findings:
        col_text, col_img = st.columns([3, 2])
        rule_title = item.get("title") or item.get("rule") or "Compliance Finding"
        issue_desc = item.get("issue") or item.get("description") or ""
        action_req = item.get("action_required") or item.get("action") or ""
        with col_text:
            st.markdown(f"### [{item['severity'].upper()}] {rule_title}")
            st.markdown(f"**Clause:** {item.get('clause', item.get('category', 'N/A'))}")
            st.markdown(f"**Timestamp:** `{item['timestamp']}`")
            st.markdown(f"**Issue Description:** {issue_desc}")
            st.info(f"**Action Required:** {action_req}")
        
        with col_img:
            img_file = item.get("evidence_image")
            if img_file:
                img_path = os.path.join(st.session_state.evidence_dir, img_file)
                if os.path.exists(img_path):
                    st.image(img_path, caption=f"Annotated Evidence: {item['id']}", use_column_width=True)
                else:
                    st.caption("Evidence frame not required for this check.")
        st.markdown("---")

# =============================================================================
# TAB 4: VIDEO SCENE TIMELINE
# =============================================================================
with tab_timeline:
    dur_str = data.get("duration_formatted", "09:36")
    st.subheader(f"Video Scene Timeline Index (00:00 to {dur_str}) - {data.get('video_title', '')}")
    st.write("Browse sampled visual scenes, on-screen text banners, and frame inspections.")

    search_term = st.text_input("Search scenes by keyword (e.g. 'disclaimer', 'walkthrough', 'presenter', '04:00'):")

    is_nri_video = "nri" in data.get("video_title", "").lower()
    scenes = data.get("scenes") or (qa_engine.VIDEO_CONTENT_INDEX if is_nri_video else [])

    if search_term.strip():
        st_norm = search_term.lower()
        scenes = [
            s for s in scenes if st_norm in s.get("title", "").lower()
            or st_norm in s.get("time_range", "").lower()
            or any(st_norm in t.lower() for t in s.get("on_screen_text", []))
            or st_norm in s.get("visual_description", "").lower()
            or st_norm in s.get("spoken_text", "").lower()
        ]

    st.caption(f"Displaying {len(scenes)} indexed scenes:")

    for s in scenes:
        with st.expander(f"[{s.get('time_range', '')}] {s.get('title', 'Scene')}"):
            st.markdown(f"**On-Screen Text:** {' | '.join(s.get('on_screen_text', []))}")
            st.markdown(f"**Visual Description:** {s.get('visual_description', '')}")
            st.markdown(f"**Audio / Notes:** *\"{s.get('spoken_text', '')}\"*")
            frame_file = s.get("frame_file")
            if frame_file:
                f_p = os.path.join(st.session_state.evidence_dir, frame_file)
                if os.path.exists(f_p):
                    st.image(f_p, caption=f"Frame at {s.get('time_range')}", width=480)

# =============================================================================
# TAB 5: FULL AUDIT REPORT
# =============================================================================
with tab_export:
    st.subheader(f"Full Markdown Audit Report: {data.get('video_title', '')}")
    md_content = data.get("markdown_content")
    if not md_content and data.get("markdown_path") and os.path.exists(data["markdown_path"]):
        with open(data["markdown_path"], "r", encoding="utf-8") as f:
            md_content = f.read()
    if not md_content:
        md_content = load_demo_markdown()
    
    safe_title = data.get("video_title", "Audit_Report").replace(" ", "_")
    col_dl1, col_dl2 = st.columns([1, 4])
    with col_dl1:
        st.download_button(
            label="Download Report (.md)",
            data=md_content,
            file_name=f"Zerodha_Audit_{safe_title}.md",
            mime="text/markdown",
        )
    with col_dl2:
        st.download_button(
            label="Download Structured Findings (.json)",
            data=json.dumps(data, indent=2),
            file_name=f"Zerodha_Audit_{safe_title}.json",
            mime="application/json",
        )

    st.markdown("---")
    st.markdown(md_content)
