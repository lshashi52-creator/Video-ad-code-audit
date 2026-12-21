# -*- coding: utf-8 -*-
"""
Zerodha Video Ad-Code & Storyboarding Compliance Engine
Streamlit Web Application with 18-Point Multimodal Audit, Conversational Q&A,
and Living ENIT Exchange Rejection Precedents Knowledge Base.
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
MINOR_DEMO_DIR = os.path.join(DEMO_DIR, "minor_account_opening")
MINOR_EVIDENCE_DIR = os.path.join(MINOR_DEMO_DIR, "evidence")

# -----------------------------------------------------------------------------
# Data Loader Functions
# -----------------------------------------------------------------------------
def load_nri_report():
    report_path = os.path.join(DEMO_DIR, "report.json")
    if os.path.exists(report_path):
        with open(report_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def load_minor_report():
    report_path = os.path.join(MINOR_DEMO_DIR, "report.json")
    if os.path.exists(report_path):
        with open(report_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return load_nri_report()

def load_demo_markdown():
    md_path = os.path.join(DEMO_DIR, "Audit_Report.md")
    if os.path.exists(md_path):
        with open(md_path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

# Initialize session state (defaulting to the 9-finding Minor Account Opening 18-point audit)
if "audit_data" not in st.session_state:
    st.session_state.audit_data = load_minor_report()

if "qa_history" not in st.session_state:
    st.session_state.qa_history = []

if "evidence_dir" not in st.session_state:
    st.session_state.evidence_dir = MINOR_EVIDENCE_DIR if os.path.exists(MINOR_EVIDENCE_DIR) else DEMO_EVIDENCE_DIR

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
        18-Point Multimodal Audit: NSE Stock Broker Code (Circular 55482), ENIT Exchange Rejection Precedents, and Zerodha 13-Point Visual Standards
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
            "portal_url"
        ) or st.session_state.audit_data.get(
            "drive_source",
            "https://drive.google.com/drive/folders/1MAhsCgSYEQeWpCIrC0jeDK3EBNeEUmV1"
        )
        drive_url = st.text_input(
            "Google Drive or Video Review Web App URL",
            value=default_url,
            help="Paste any Google Drive folder/file sharing link, or a Zerodha Video Review Web App link (e.g., https://script.google.com/.../exec?group=kite-features).",
        )
    with col_btn:
        st.write("")
        st.write("")
        run_audit_clicked = st.button("Run Video Audit", use_container_width=True)

    is_portal_link = audit_engine.is_google_apps_script_url(drive_url)
    selected_video_id = None

    if is_portal_link:
        portal_videos, portal_group, portal_dep_id = audit_engine.fetch_gas_review_videos(drive_url)
        if portal_videos:
            video_options = {
                f"{v.get('title', 'Video')} ({v.get('version', 'v1')})": v.get("id")
                for v in portal_videos
            }
            selected_label = st.selectbox(
                f"🎬 Review Portal Group: '{portal_group}' ({len(portal_videos)} drafts available)",
                options=list(video_options.keys()),
                help="Select which draft or cut from the review group you want to audit."
            )
            selected_video_id = video_options.get(selected_label)
            st.caption(f"Connected to Google Apps Script Review Portal (`group: {portal_group}`). Select a draft above to audit.")
        else:
            st.warning(f"Could not load drafts from Review Web App: {drive_url}")

    col_sub1, col_sub2, col_sub3 = st.columns([1.6, 1.6, 3.2])
    with col_sub1:
        if st.button("Load Minor Account Draft", use_container_width=True, help="Instant 18-point audit of Minor Account Opening 2nd Draft"):
            st.session_state.audit_data = load_minor_report()
            st.session_state.evidence_dir = MINOR_EVIDENCE_DIR
            st.session_state.qa_history = []
            st.success("Loaded Minor Account Opening (2nd Draft) 18-point audit report.")
    with col_sub2:
        if st.button("Load NRI Account Draft", use_container_width=True, help="Instant 18-point audit of NRI Account Opening 5th Draft"):
            st.session_state.audit_data = load_nri_report()
            st.session_state.evidence_dir = DEMO_EVIDENCE_DIR
            st.session_state.qa_history = []
            st.success("Loaded NRI Account Opening (5th Draft) 18-point audit report.")
    with col_sub3:
        st.caption("Evaluates 100% of NSE Circular 55482 rules, Zerodha 13-Point Visual Standards, and all ENIT Rejection Precedents.")

if run_audit_clicked:
    st.info("Initiating 18-point multimodal compliance scan for: " + drive_url)
    progress_bar = st.progress(5)
    status_text = st.empty()

    def update_streamlit_progress(pct, msg):
        progress_bar.progress(min(100, max(0, int(pct))))
        status_text.text(msg)

    run_id = str(uuid.uuid4())[:8]
    run_dir = os.path.join("/tmp/video_audit_runs", run_id)

    try:
        with st.spinner("Running 18-point OCR, audio transcription, visual contrast, and ENIT rules evaluation..."):
            report = audit_engine.run_compliance_audit(
                drive_url, run_dir, progress_cb=update_streamlit_progress, selected_video_id=selected_video_id
            )
        st.session_state.audit_data = report
        st.session_state.evidence_dir = report.get("evidence_dir", os.path.join(run_dir, "evidence"))
        st.session_state.qa_history = []
        st.success(f"Compliance audit finished for: {report.get('video_title')} ({report.get('duration_formatted')}) - {len(report.get('findings', []))} findings flagged.")
    except Exception as e:
        st.error(f"Audit failed: {str(e)}")

st.markdown("---")

# -----------------------------------------------------------------------------
# Main Tabs Navigation
# -----------------------------------------------------------------------------
tab_summary, tab_qa, tab_findings, tab_timeline, tab_rules, tab_export = st.tabs([
    "Executive Summary",
    "Interactive AI Q&A Assistant",
    "Detailed Infractions & Evidence",
    "Video Scene Timeline",
    "Rules & ENIT Rejection Memory",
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
        pacing_or_logo_fail = any("PACING" in f.get("id", "") or "LOGO" in f.get("id", "") for f in findings)
        st.metric(
            label="Pacing & Brand Logo",
            value="REVIEW" if pacing_or_logo_fail else "PASS",
            delta="See Pacing & Logo Fixes" if pacing_or_logo_fail else "100% Compliant",
            delta_color="inverse" if pacing_or_logo_fail else "normal"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    meta_col1, meta_col2 = st.columns(2)
    with meta_col1:
        st.markdown(f"**Video Title:** `{data.get('video_title', 'Unknown')}`")
        st.markdown(f"**Resolution:** `{data.get('resolution', '1920x1080 (16:9)')}` | **FPS:** `{data.get('fps', 25.0)}`")
        st.markdown(f"**Duration:** `{data.get('duration_formatted', '00:00')}` ({data.get('total_frames', 0)} frames)")
    with meta_col2:
        status_cls = "status-fail" if "REVISION" in verdict or "FAIL" in verdict else "status-pass"
        st.markdown(f"**Audit Status:** <span class='{status_cls}'>{verdict}</span>", unsafe_allow_html=True)
        if data.get("is_portal") or data.get("portal_url"):
            st.markdown(f"**Review Portal Group:** `{data.get('portal_group', 'default')}`")
            st.markdown(f"**Review Portal Link:** [Open in Zerodha Review Web App]({data.get('portal_url', '#')})")
        else:
            st.markdown(f"**Source Link:** [Open in Google Drive]({data.get('drive_source', '#')})")
        st.markdown(f"**Audit Date:** {data.get('audit_date', 'December 2026')}")

    if data.get("portal_comments"):
        st.markdown("---")
        comments = data.get("portal_comments", [])
        st.subheader(f"💬 Editorial Review Comments from Zerodha Review Web App ({len(comments)})")
        st.caption(f"Draft: **{data.get('portal_video_title', '')} ({data.get('portal_version', '')})** in Group `{data.get('portal_group', '')}`")
        for c in comments:
            status_str = c.get("status", "open").upper()
            status_icon = "🟢" if status_str == "DONE" else "🟡"
            with st.expander(f"{status_icon} Review by {c.get('name', 'Reviewer')} ({c.get('date', 'Recent')}) - Status: {status_str}", expanded=True):
                st.markdown(f"> {c.get('text', '')}")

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
# TAB 2: INTERACTIVE AI Q&A ASSISTANT
# =============================================================================
with tab_qa:
    st.subheader(f"Interactive AI Video & Compliance Assistant ({data.get('video_title', '')})")
    st.write(
        "Ask any question about the video's scenes, on-screen text, spoken audio, timestamps, "
        "or check any rule from NSE Circular 55482, Zerodha Storyboarding Standards, and past ENIT Rejections."
    )

    is_minor_vid = "minor" in data.get("video_title", "").lower()
    st.caption("Quick sample questions:")
    chip_col1, chip_col2, chip_col3, chip_col4 = st.columns(4)
    if is_minor_vid:
        with chip_col1:
            if st.button("Why was Minor Account rejected by ENIT?"):
                st.session_state.selected_question = "Why was Minor Account Opening rejected by ENIT?"
        with chip_col2:
            if st.button("Is any Ashoka emblem shown?"):
                st.session_state.selected_question = "Is there any Ashoka emblem or government logo shown in this video?"
        with chip_col3:
            if st.button("What documents are required?"):
                st.session_state.selected_question = "What documents and bank proofs are required for a minor account?"
        with chip_col4:
            if st.button("What casing or logo bugs exist?"):
                st.session_state.selected_question = "What casing or logo issues were found in this video?"
    else:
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
            if st.button("What are all the compliance issues?"):
                st.session_state.selected_question = "What are the compliance issues in this video?"

    current_q = st.session_state.get("selected_question", "")
    user_q = st.text_input("Ask anything about the video or ENIT / NSE compliance rules:", value=current_q)

    with st.expander("Optional: Connect Gemini API Key for Open-Ended LLM Reasoning"):
        user_gemini_key = st.text_input(
            "Gemini API Key (optional - built-in RAG engine works without a key):",
            type="password",
            value=st.secrets.get("GEMINI_API_KEY", "") if hasattr(st, "secrets") and "GEMINI_API_KEY" in st.secrets else ""
        )

    if st.button("Ask AI Assistant", type="primary") and user_q.strip():
        ans = qa_engine.answer_video_question(
            user_q, st.session_state.evidence_dir, audit_data=data, gemini_api_key=user_gemini_key
        )
        st.session_state.qa_history.insert(0, {"question": user_q, "answer": ans})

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
                <p style="margin-top: 4px; font-size: 14px; color: #475569; white-space: pre-line;">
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
            st.markdown(f"**Clause / Precedent:** {item.get('clause', item.get('category', 'N/A'))}")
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
    dur_str = data.get("duration_formatted", "06:59")
    st.subheader(f"Video Scene Timeline Index (00:00 to {dur_str}) - {data.get('video_title', '')}")
    st.write("Browse all indexed visual scenes, on-screen OCR text banners, spoken audio notes, and frame previews.")

    search_term = st.text_input("Search scenes by keyword (e.g. 'DigiLocker', 'birth', 'aadhaar', 'Varsity', 'disclaimer'):")

    is_nri_video = "nri" in data.get("video_title", "").lower()
    is_minor_video = "minor" in data.get("video_title", "").lower()
    if is_nri_video:
        scenes = qa_engine.VIDEO_CONTENT_INDEX
    elif is_minor_video:
        scenes = qa_engine.MINOR_VIDEO_CONTENT_INDEX
    else:
        scenes = data.get("scenes") or qa_engine.MINOR_VIDEO_CONTENT_INDEX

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
            st.markdown(f"**Spoken Audio / Context:** *\"{s.get('spoken_text', '')}\"*")
            frame_sec = s.get("frame_sec", s.get("start_sec", 1))
            frame_file = s.get("frame_file") or f"sec_{int(frame_sec):03d}.jpg"
            f_p = os.path.join(st.session_state.evidence_dir, frame_file)
            if os.path.exists(f_p):
                st.image(f_p, caption=f"Frame at {s.get('time_range')}", width=520)

# =============================================================================
# TAB 5: RULES & ENIT REJECTION MEMORY
# =============================================================================
with tab_rules:
    st.subheader("Active Compliance Rulebook & ENIT Exchange Rejection Memory")
    st.write(
        "Every video audit and Q&A query evaluates against these 3 knowledge bases: "
        "(1) Empirical ENIT Exchange Rejection Precedents, (2) Core NSE Circular 55482 Rules, and "
        "(3) Zerodha 13-Point Visual & Storyboarding Standards."
    )

    rules_db = audit_engine.load_compliance_rules_db()

    st.markdown("### 1. Empirical ENIT Exchange Rejection Precedents")
    for p in rules_db.get("enit_rejection_precedents", []):
        with st.expander(f"[{p['ref_no']}] {p['video_name']} - {p['title']} ({p['severity']})", expanded=False):
            st.markdown(f"- **Exchange Rejection Notice:** *\"{p['rejection_notice']}\"*")
            st.markdown(f"- **Regulatory Basis:** {p['regulatory_basis']}")
            st.markdown(f"- **Audit Mandate:** {p['audit_mandate']}")
            st.markdown(f"- **Trigger Keywords:** `{', '.join(p.get('triggers', []))}`")
            st.info(f"**Editor Action Required:** {p['editor_action']}")

    st.markdown("---")
    st.markdown("#### Add a New ENIT Rejection Precedent to the Audit Engine")
    with st.form("add_enit_rule_form"):
        f_col1, f_col2 = st.columns(2)
        with f_col1:
            new_ref = st.text_input("ENIT Reference No. (e.g. 2516/ADV/1226/33999)")
            new_vid = st.text_input("Rejected Video Name (e.g. Sovereign Gold Bonds)")
            new_title = st.text_input("Short Rule Title (e.g. Mandatory SGB Risk Disclaimer)")
        with f_col2:
            new_triggers = st.text_input("Trigger Keywords (comma-separated, e.g. sgb, gold bond, sovereign gold)")
            new_sev = st.selectbox("Severity", ["Critical", "Major", "Minor"])
        new_notice = st.text_area("Exact ENIT Rejection Reason / Comment")
        new_action = st.text_input("Plain-English Editor Fix Instruction")
        submitted = st.form_submit_button("Save Rule to Compliance Database")
        if submitted and new_title.strip() and new_notice.strip():
            tr_list = [x.strip() for x in new_triggers.split(",") if x.strip()]
            saved = audit_engine.add_enit_rejection_rule(
                new_ref, new_vid, new_title, new_notice, tr_list, new_action or new_notice, new_sev
            )
            st.success(f"Added new ENIT precedent [{saved['id']}: {saved['title']}] to compliance_rules_db.json!")
            st.rerun()

    st.markdown("---")
    st.markdown("### 2. Core NSE Circular 55482 Rules")
    for r in rules_db.get("nse_circular_55482_rules", []):
        with st.expander(f"[{r['id']}] {r['title']} ({r['clause']})"):
            st.write(r["description"])
            st.info(f"**Editor Action:** {r['editor_action']}")

    st.markdown("### 3. Zerodha 13-Point Visual & Storyboarding Standards")
    for r in rules_db.get("zerodha_storyboarding_rules", []):
        with st.expander(f"[{r['id']}] {r['title']} ({r['clause']})"):
            st.write(r["description"])
            st.info(f"**Editor Action:** {r['editor_action']}")

# =============================================================================
# TAB 6: FULL AUDIT REPORT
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
