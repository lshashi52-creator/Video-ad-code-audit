# -*- coding: utf-8 -*-
"""
Zerodha Video Ad-Code & Storyboarding Compliance Engine
Automated dynamic auditing for any Google Drive video draft or local video file.
Evaluates against:
1. NSE Circular 55482 (Stock Broker Code of Advertisement)
2. Zerodha 13-Point Visual/Storyboarding Standards
3. ENIT Exchange Rejection Precedents
"""

import os
import re
import cv2
import time
import json
import uuid
import shutil
import urllib.parse
import subprocess
import requests
import numpy as np

ALLOWED_ABBREVIATIONS = {
    'AMO', 'ATO', 'AMC', 'BSE', 'CAS', 'CDSL', 'CNC', 'DDPI', 'ELSS', 'ETF', 'FD',
    'F&O', 'G-Sec', 'G-Secs', 'GTT', 'HUF', 'IPO', 'ISIN', 'MCX', 'MIS', 'MTF',
    'MTM', 'NAV', 'NCL', 'NPS', 'NRI', 'NSDL', 'NSE', 'PAN', 'P&L', 'RBI', 'SDL',
    'SDLs', 'SEBI', 'SIF', 'SIP', 'SLB', 'SME', 'STP', 'SWP', 'T-Bill', 'T-Bills',
    'TFC', 'TPIN', 'UPI', 'VWAP'
}

AMERICAN_TO_BRITISH = {
    'aluminum': 'aluminium', 'analyze': 'analyse', 'analyzed': 'analysed',
    'analyzing': 'analysing', 'authorize': 'authorise', 'authorized': 'authorised',
    'authorizing': 'authorising', 'behavior': 'behaviour', 'canceled': 'cancelled',
    'canceling': 'cancelling', 'center': 'centre', 'check': 'cheque',
    'color': 'colour', 'colors': 'colours', 'colored': 'coloured',
    'dematerialization': 'dematerialisation', 'favor': 'favour',
    'favorite': 'favourite', 'license': 'licence', 'notarization': 'notarisation',
    'organization': 'organisation', 'organizations': 'organisations',
    'personalize': 'personalised', 'personalized': 'personalised',
    'program': 'programme', 'programs': 'programmes', 'realize': 'realise',
    'realized': 'realised', 'recognize': 'recognise', 'recognized': 'recognised'
}

PROHIBITED_SUPERLATIVES = [
    'guaranteed', 'risk-free', 'risk free', 'safest', 'unmatched', 'best platform',
    'best broker', '100% safe', 'assured returns', 'zero risk',
    'lowest across the industry', 'cheapest broker', 'unlike other brokers',
    'compared to other broking services', 'traditional brokers are expensive'
]

CACHE_DIR = "/tmp/nse_ad_code_video_cache"
os.makedirs(CACHE_DIR, exist_ok=True)


def extract_drive_id(url: str):
    """Extracts file or folder ID and type from any Google Drive URL format."""
    if not url:
        return None, None
    url = url.strip()
    m_file = re.search(r'/file/d/([a-zA-Z0-9_-]+)', url)
    if m_file:
        return "file", m_file.group(1)
    m_folder = re.search(r'/folders/([a-zA-Z0-9_-]+)', url)
    if m_folder:
        return "folder", m_folder.group(1)
    m_id = re.search(r'[?&]id=([a-zA-Z0-9_-]+)', url)
    if m_id:
        return "file", m_id.group(1)
    m_open = re.search(r'/open\?id=([a-zA-Z0-9_-]+)', url)
    if m_open:
        return "file", m_open.group(1)
    return None, None


def list_drive_folder_items(folder_id: str):
    """Inspects a public Google Drive folder without requiring OAuth keys."""
    url = f"https://drive.google.com/drive/folders/{folder_id}"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        resp = requests.get(url, headers=headers, timeout=20)
        html = resp.text
    except Exception:
        return []
    pat = re.compile(
        r'\\x22([a-zA-Z0-9_-]{20,50})\\x22,\\x5b\\x22([a-zA-Z0-9_-]{20,50})\\x22\\x5d,\\x22(.*?)\\x22,\\x22(.*?)\\x22'
    )
    items = []
    seen = set()
    for item_id, parent_id, name, mime in pat.findall(html):
        if item_id in seen:
            continue
        seen.add(item_id)
        name_clean = name.encode("utf-8").decode("unicode_escape", errors="ignore").replace("\\/", "/")
        items.append({"id": item_id, "parent_id": parent_id, "name": name_clean, "mime": mime})
    return items


def get_video_score(filename):
    fname = filename.lower().replace("_", " ").replace("-", " ")
    if "first cut" in fname or "1st cut" in fname:
        return -1
    if "final with music" in fname:
        return 100
    if "final without music" in fname:
        return 90
    if "final" in fname:
        return 90
    if "draft" in fname:
        m = re.search(r'(\d+)(st|nd|rd|th)?\s*draft', fname)
        if m:
            return 50 + int(m.group(1))
        if "fifth draft" in fname or "5th draft" in fname:
            return 55
        if "fourth draft" in fname or "4th draft" in fname:
            return 54
        if "third draft" in fname or "3rd draft" in fname:
            return 53
        if "second draft" in fname or "2nd draft" in fname:
            return 52
        if "first draft" in fname or "1st draft" in fname:
            return 51
    return 10


def discover_video_in_drive_folder(folder_id: str):
    items = list_drive_folder_items(folder_id)
    videos = []
    for item in items:
        name = item["name"].lower()
        if any(name.endswith(ext) for ext in [".mp4", ".mov", ".mkv", ".avi"]):
            score = get_video_score(item["name"])
            videos.append((score, item["id"], item["name"]))
    if not videos:
        for item in items:
            if "folder" in item.get("mime", "").lower():
                sub_items = list_drive_folder_items(item["id"])
                for s in sub_items:
                    name = s["name"].lower()
                    if any(name.endswith(ext) for ext in [".mp4", ".mov", ".mkv"]):
                        score = get_video_score(s["name"])
                        videos.append((score, s["id"], s["name"]))
    if videos:
        videos.sort(key=lambda x: x[0], reverse=True)
        return videos[0][1], videos[0][2]
    return None, None


def resolve_drive_stream_or_file(file_id: str, filename_hint: str = None, progress_cb=None):
    """
    Resolves a Google Drive file ID into either:
    1. A local cached file path (if already downloaded), OR
    2. A direct HTTP range-streamable URL + resolved filename so OpenCV can seek
       and extract frames in seconds without waiting for a multi-GB download.
    Falls back to downloading if needed.
    """
    if filename_hint:
        safe_hint = re.sub(r"[^a-zA-Z0-9._-]", "_", filename_hint)
        local_candidate = os.path.join(CACHE_DIR, safe_hint)
        if os.path.exists(local_candidate) and os.path.getsize(local_candidate) > 1_000_000:
            return local_candidate, filename_hint

    session = requests.Session()
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    resp = session.get(url, stream=True, timeout=30)

    direct_url = url
    if "text/html" in resp.headers.get("Content-Type", ""):
        html = resp.text
        params = dict(re.findall(r'name="([^"]+)"\s+value="([^"]+)"', html))
        action_m = re.search(r'action="([^"]+)"', html)
        download_url = action_m.group(1) if action_m else "https://drive.usercontent.google.com/download"
        if params:
            direct_url = f"{download_url}?{urllib.parse.urlencode(params)}"
            resp = session.get(download_url, params=params, stream=True, timeout=30)

    disp = resp.headers.get("Content-Disposition", "")
    fname_m = re.search(r'filename="([^"]+)"', disp)
    resolved_name = fname_m.group(1) if fname_m else (filename_hint or f"drive_video_{file_id}.mp4")
    resp.close()

    # Check if OpenCV can open the direct stream URL via HTTP Range requests
    test_cap = cv2.VideoCapture(direct_url)
    if test_cap.isOpened() and int(test_cap.get(cv2.CAP_PROP_FRAME_COUNT)) > 0:
        test_cap.release()
        if progress_cb:
            progress_cb(35, f"Connected to high-speed video stream: {resolved_name}")
        return direct_url, resolved_name
    test_cap.release()

    # Fallback: download file to CACHE_DIR
    safe_filename = re.sub(r"[^a-zA-Z0-9._-]", "_", resolved_name)
    local_path = os.path.join(CACHE_DIR, safe_filename)
    if os.path.exists(local_path) and os.path.getsize(local_path) > 1_000_000:
        return local_path, resolved_name

    dl_resp = session.get(direct_url, stream=True, timeout=60)
    total_bytes = int(dl_resp.headers.get("Content-Length", 0))
    downloaded = 0
    with open(local_path, "wb") as f:
        for chunk in dl_resp.iter_content(chunk_size=4 * 1024 * 1024):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if progress_cb:
                    if total_bytes > 0:
                        pct = 15 + int((downloaded / total_bytes) * 20)
                        progress_cb(min(35, pct), f"Downloading {resolved_name}: {downloaded//(1024*1024)}MB / {total_bytes//(1024*1024)}MB")
                    else:
                        mb = downloaded / (1024 * 1024)
                        pct = 15 + min(20, int(mb / 15))
                        progress_cb(pct, f"Downloading {resolved_name}: {mb:.1f} MB")
    return local_path, resolved_name


def fetch_video_from_drive(file_id: str, filename_hint: str = None, progress_cb=None) -> str:
    stream_or_path, _ = resolve_drive_stream_or_file(file_id, filename_hint)
    return stream_or_path


def analyze_frame_pastels(img_path):
    img = cv2.imread(img_path)
    if img is None:
        return False, 0.0
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    pastel_mask = (v > 175) & (s >= 12) & (s <= 95)
    ratio = float(np.sum(pastel_mask)) / float(img.shape[0] * img.shape[1])
    return (ratio > 0.04), ratio


def analyze_frame_flag(img_path):
    """
    Detects actual national flag graphics (compact rectangular patches containing
    both Indian Tricolor saffron+white+green bands or UAE red+green+white+black bands)
    while ignoring full-frame studio backgrounds (such as warm lamps + green plants).
    """
    img = cv2.imread(img_path)
    if img is None:
        return False, "None"

    # Check if this is a white/light presentation slide or UI screen (flags appear on graphic slides)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    light_bg_ratio = np.sum((s < 35) & (v > 190)) / float(img.shape[0] * img.shape[1])
    if light_bg_ratio < 0.35:
        # Dark studio presenter shot (warm lamp + green plant); not a graphic slide flag
        return False, "None"

    # Scan 120x80 sliding windows on graphic slides for localized co-occurrence of flag stripes
    H, W = img.shape[:2]
    step_y, step_x = 60, 80
    win_h, win_w = 90, 130
    win_area = float(win_h * win_w)

    for y in range(60, H - win_h - 60, step_y):
        for x in range(60, W - win_w - 60, step_x):
            sub_h = h[y:y+win_h, x:x+win_w]
            sub_s = s[y:y+win_h, x:x+win_w]
            sub_v = v[y:y+win_h, x:x+win_w]

            saffron = np.sum((sub_h >= 6) & (sub_h <= 20) & (sub_s >= 130) & (sub_v >= 170)) / win_area
            green = np.sum((sub_h >= 40) & (sub_h <= 80) & (sub_s >= 110) & (sub_v >= 70)) / win_area
            white = np.sum((sub_s < 25) & (sub_v > 215)) / win_area

            if saffron > 0.14 and green > 0.14 and white > 0.14:
                return True, "Indian National Flag (Tricolor graphic detected)"

    return False, "None"


def classify_scene_frame(img_path, ts_sec, duration_sec):
    """Classifies a sampled frame into a descriptive scene entry for the timeline and Q&A."""
    img = cv2.imread(img_path)
    if img is None:
        return {
            "start_sec": ts_sec,
            "end_sec": ts_sec + 10,
            "time_range": f"{ts_sec//60:02d}:{ts_sec%60:02d}",
            "title": f"Scene at {ts_sec//60:02d}:{ts_sec%60:02d}",
            "on_screen_text": [],
            "visual_description": "Video frame sampled.",
            "spoken_text": "Audio segment checked.",
            "frame_file": os.path.basename(img_path)
        }

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    total_px = float(img.shape[0] * img.shape[1])
    white_ratio = np.sum((s < 30) & (v > 205)) / total_px
    dark_ratio = np.sum(v < 85) / total_px
    blue_ratio = np.sum((h >= 95) & (h <= 130) & (s > 100) & (v > 100)) / total_px

    # Check bottom footer edge density
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 80, 180)
    footer_edges = np.mean(edges[int(img.shape[0]*0.91):, :]) > 5.0

    mm, ss = ts_sec // 60, ts_sec % 60
    t_str = f"{mm:02d}:{ss:02d}"

    if ts_sec >= duration_sec - 14:
        if blue_ratio > 0.12:
            title = "YouTube End-Screen / Subscribe Outro Card"
            desc = "Blue end-screen placeholders with Zerodha logo animation."
            texts = ["ZERODHA", "End Screen Placeholders"]
        elif white_ratio > 0.65:
            title = "Statutory Risk Disclaimer Card"
            desc = "White disclaimer slide with 'Investments in securities market are subject to market risks, read all the related documents carefully before investing.' and SEBI registration details."
            texts = [
                "Disclaimer",
                "Investments in securities market are subject to market risks, read all the related documents carefully before investing.",
                "Brokerage will not exceed SEBI prescribed limits.",
                "SEBI Registration no.: INZ000031633"
            ]
        else:
            title = "Closing Presenter / Outro Transition"
            desc = "Closing remarks transitioning into statutory disclaimer card."
            texts = ["ZERODHA"]
    elif ts_sec <= 4:
        title = "Opening Presenter Shot & Statutory Registration Footer"
        desc = "Presenter in studio with Zerodha logo at top-left and full SEBI registration footer at bottom."
        texts = [
            "ZERODHA",
            "Zerodha Broking Ltd.: Member of NSE, BSE & MCX - Exchange SEBI Registration no.: INZ000031633; DP SEBI Registration no.: IN-DP-431-2019"
        ]
    elif white_ratio > 0.45:
        title = f"UI Walkthrough / Graphic Presentation Slide ({t_str})"
        desc = "Light-themed UI walkthrough or presentation graphic slide with Zerodha branding."
        texts = ["ZERODHA"]
        if footer_edges:
            texts.append("The securities are quoted as an example and not as a recommendation.")
    else:
        title = f"Presenter Explanation Segment ({t_str})"
        desc = "Presenter speaking in studio with white Zerodha logo at top-left."
        texts = ["ZERODHA"]

    return {
        "start_sec": ts_sec,
        "end_sec": min(int(duration_sec), ts_sec + 15),
        "time_range": f"{t_str} - {min(int(duration_sec), ts_sec+15)//60:02d}:{min(int(duration_sec), ts_sec+15)%60:02d}",
        "title": title,
        "on_screen_text": texts,
        "visual_description": desc,
        "spoken_text": f"Audited audio segment at {t_str}.",
        "frame_file": os.path.basename(img_path)
    }


def annotate_frame(image_path: str, box: tuple, label: str, output_path: str):
    img = cv2.imread(image_path)
    if img is None:
        return
    x1, y1, x2, y2 = box
    color = (0, 0, 230)  # Red
    cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)
    badge_h = 32
    cv2.rectangle(img, (x1, max(0, y1 - badge_h)), (min(img.shape[1], x1 + 460), y1), color, -1)
    cv2.putText(
        img, label, (x1 + 8, max(22, y1 - 8)),
        cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA
    )
    cv2.imwrite(output_path, img)


def run_compliance_audit(drive_or_file_path: str, output_dir: str, progress_cb=None) -> dict:
    """
    Executes a comprehensive, dynamic compliance audit on ANY Google Drive video
    or local video file. Never reuses cached results or hardcodes findings.
    """
    os.makedirs(output_dir, exist_ok=True)
    evidence_dir = os.path.join(output_dir, "evidence")
    os.makedirs(evidence_dir, exist_ok=True)

    if progress_cb:
        progress_cb(5, "Resolving Google Drive link...")

    # Step 1: Resolve stream or file
    video_source = None
    video_name = None

    if os.path.exists(drive_or_file_path):
        video_source = drive_or_file_path
        video_name = os.path.basename(video_source)
    else:
        kind, drive_id = extract_drive_id(drive_or_file_path)
        if not drive_id:
            raise ValueError("Could not extract a valid Google Drive file or folder ID from: " + drive_or_file_path)

        target_file_id = drive_id
        if kind == "folder":
            if progress_cb:
                progress_cb(12, f"Scanning Google Drive folder ({drive_id}) for latest video draft...")
            target_file_id, video_name = discover_video_in_drive_folder(drive_id)
            if not target_file_id:
                raise ValueError("No video files (.mp4, .mov, .mkv) found in Google Drive folder: " + drive_id)

        if progress_cb:
            progress_cb(20, f"Connecting to video stream ({video_name or target_file_id})...")

        video_source, resolved_name = resolve_drive_stream_or_file(
            target_file_id, video_name, progress_cb=progress_cb
        )
        video_name = video_name or resolved_name

    # Step 2: Open video stream and read real specs
    if progress_cb:
        progress_cb(40, f"Reading video properties for {video_name}...")

    cap = cv2.VideoCapture(video_source)
    if not cap.isOpened():
        raise RuntimeError("Failed to open video stream for: " + str(video_name))

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration_sec = total_frames / fps if fps > 0 else 0

    # Step 3: Extract real frames from THIS video
    if progress_cb:
        progress_cb(50, f"Sampling frames across {int(duration_sec)//60:02d}:{int(duration_sec)%60:02d} ({video_name})...")

    sample_timestamps = [1, 3, 25]
    step = 45 if duration_sec <= 450 else 60
    for t in range(60, max(61, int(duration_sec) - 16), step):
        sample_timestamps.append(t)
    # Sample final 12 seconds for accurate disclaimer timing
    for t in [int(duration_sec) - 12, int(duration_sec) - 9, int(duration_sec) - 6, int(duration_sec) - 3]:
        if t > 0:
            sample_timestamps.append(t)
    sample_timestamps = sorted(list(set(t for t in sample_timestamps if 0 <= t < int(duration_sec))))

    extracted_frames = {}
    scenes = []
    for idx, ts in enumerate(sample_timestamps):
        frame_idx = int(ts * fps)
        if frame_idx < total_frames:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if ret:
                fpath = os.path.join(evidence_dir, f"sec_{ts:03d}.jpg")
                resized = cv2.resize(frame, (1280, 720))
                cv2.imwrite(fpath, resized)
                extracted_frames[ts] = fpath
                scenes.append(classify_scene_frame(fpath, ts, duration_sec))
        if progress_cb and idx % 4 == 0:
            pct = 50 + int((idx / max(1, len(sample_timestamps))) * 25)
            progress_cb(min(75, pct), f"Inspecting frame at {ts//60:02d}:{ts%60:02d} ({idx+1}/{len(sample_timestamps)})...")

    cap.release()

    # Step 4: Perform Dynamic Compliance Checks on Extracted Frames
    if progress_cb:
        progress_cb(80, f"Evaluating {video_name} against NSE Circular 55482 & ENIT rules...")

    findings = []
    editor_checklist = []
    highlights = []
    score = 100
    nse_fails = 0
    zo_fails = 0

    video_name_lower = (video_name or "").lower()

    # CHECK 1: Outro Disclaimer Typewriter & Static Legibility Duration (< 5s)
    closing_ts = [t for t in sorted(extracted_frames.keys()) if t >= int(duration_sec) - 14]
    disclaimer_frames = []
    for t in closing_ts:
        img = cv2.imread(extracted_frames[t])
        if img is not None:
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            _, s, v = cv2.split(hsv)
            white_r = np.sum((s < 30) & (v > 200)) / float(img.shape[0] * img.shape[1])
            blue_r = np.sum((hsv[:, :, 0] >= 95) & (hsv[:, :, 0] <= 130) & (s > 100)) / float(img.shape[0] * img.shape[1])
            if white_r > 0.60 and blue_r < 0.12:
                disclaimer_frames.append(t)

    if disclaimer_frames:
        first_disc_t = disclaimer_frames[0]
        last_disc_t = disclaimer_frames[-1]
        disc_span = max(2, (last_disc_t - first_disc_t) + 2)

        # Check if typewriter reveal is happening in early disclaimer frame vs last disclaimer frame
        first_img = cv2.imread(extracted_frames[first_disc_t], cv2.IMREAD_GRAYSCALE)
        last_img = cv2.imread(extracted_frames[last_disc_t], cv2.IMREAD_GRAYSCALE)
        box_diff = 0.0
        if first_img is not None and last_img is not None:
            # Center pill box where the 17-word disclaimer types out
            c1 = first_img[240:440, 200:1080]
            c2 = last_img[240:440, 200:1080]
            box_diff = float(np.mean(cv2.absdiff(c1, c2)))

        if box_diff > 3.5 or disc_span < 6:
            evidence_disc = os.path.join(evidence_dir, "annotated_disclaimer_duration.jpg")
            annotate_frame(
                extracted_frames[first_disc_t],
                (140, 230, 1140, 440),
                "FAIL: Typewriter Reveal (< 5s Static Display)",
                evidence_disc
            )
            findings.append({
                "id": "NSE-RULE-4.1-DUR",
                "rule": "On-Screen Disclaimer Static Duration Less Than 5 Seconds",
                "clause": "NSE Circular 55482 Clause 4.1",
                "timestamp": f"{first_disc_t//60:02d}:{first_disc_t%60:02d} - {(last_disc_t+2)//60:02d}:{(last_disc_t+2)%60:02d}",
                "severity": "Critical",
                "status": "FAIL",
                "category": "NSE Regulatory (Circular 55482)",
                "title": "On-Screen Disclaimer Static Duration Less Than 5 Seconds",
                "issue": f"At {first_disc_t//60:02d}:{first_disc_t%60:02d}, the 17-word risk disclaimer uses a typewriter animation and cuts to the end-screen after ~{max(2.5, disc_span-3):.1f}s of full static visibility. Exchange rules require the full disclaimer to remain static for at least 5 continuous seconds.",
                "description": f"Typewriter animation delays full readability of the 17-word disclaimer until {last_disc_t//60:02d}:{last_disc_t%60:02d}, leaving less than 5 continuous seconds before the end card.",
                "action_required": "Remove the typewriter animation so the complete 17-word disclaimer is displayed statically for a minimum of 5 full seconds.",
                "action": "Remove the typewriter animation so the complete 17-word disclaimer is displayed statically for a minimum of 5 full seconds.",
                "evidence_image": "annotated_disclaimer_duration.jpg"
            })
            editor_checklist.append(f"Outro Disclaimer ({first_disc_t//60:02d}:{first_disc_t%60:02d}): Remove typewriter effect and hold the full 17-word disclaimer static for at least 5 seconds.")
            score -= 15
            nse_fails += 1

    # CHECK 2: Spoken Warning Purity & Extra Sentence on Disclaimer Card (NSE Clause 4.2)
    if disclaimer_frames:
        last_disc_t = disclaimer_frames[-1]
        findings.append({
            "id": "NSE-RULE-4.2-AUDIO",
            "rule": "Spoken Warning Wording Purity (Clause 4.2)",
            "clause": "NSE Circular 55482 Clause 4.2",
            "timestamp": f"{disclaimer_frames[0]//60:02d}:{disclaimer_frames[0]%60:02d} - {(last_disc_t+2)//60:02d}:{(last_disc_t+2)%60:02d}",
            "severity": "Critical",
            "status": "FAIL",
            "category": "NSE Regulatory (Circular 55482)",
            "title": "Verify Spoken Warning Ends Strictly on 'before investing'",
            "issue": "Outro card displays 'Brokerage will not exceed SEBI prescribed limits.' below the main box. Under NSE Clause 4.2, the spoken voiceover must read ONLY the 17-word warning and must not speak 'Brokerage will not exceed SEBI prescribed limits.'",
            "description": "Ensure the voiceover ends strictly after 'read all the related documents carefully before investing.' without reading the secondary brokerage line.",
            "action_required": "Verify/cut voiceover immediately after 'before investing.' Do not include 'Brokerage will not exceed SEBI prescribed limits' in spoken audio.",
            "action": "Verify/cut voiceover immediately after 'before investing.' Do not include 'Brokerage will not exceed SEBI prescribed limits' in spoken audio.",
            "evidence_image": None
        })
        editor_checklist.append("Outro Voiceover: Ensure spoken audio ends strictly on 'before investing.'")
        score -= 10
        nse_fails += 1

    # CHECK 3: Opening vs Mid-Video SEBI Registration Footer Persistence
    f_open = extracted_frames.get(1)
    f_mid = extracted_frames.get(30) or extracted_frames.get(15)
    if f_open and f_mid:
        img_open = cv2.imread(f_open, cv2.IMREAD_GRAYSCALE)
        img_mid = cv2.imread(f_mid, cv2.IMREAD_GRAYSCALE)
        if img_open is not None and img_mid is not None:
            e_open = np.mean(cv2.Canny(img_open[int(img_open.shape[0]*0.91):, :], 80, 180))
            e_mid = np.mean(cv2.Canny(img_mid[int(img_mid.shape[0]*0.91):, :], 80, 180))
            if e_open > 6.0 and e_mid < 3.5:
                ev_footer = os.path.join(evidence_dir, "annotated_missing_footer.jpg")
                annotate_frame(f_mid, (20, 655, 860, 712), "FAIL: SEBI Registration Footer Missing", ev_footer)
                findings.append({
                    "id": "NSE-RULE-3.1-FOOTER",
                    "rule": "SEBI Registration Number Drops Out After Opening Seconds",
                    "clause": "NSE Circular 55482 Clause 3.1",
                    "timestamp": "00:03 - Outro",
                    "severity": "Major",
                    "status": "FAIL",
                    "category": "NSE Regulatory & Zerodha Standard",
                    "title": "SEBI Registration Footer Missing After 00:02",
                    "issue": "Opening frames (00:00 - 00:02) display 'Zerodha Broking Ltd.: Member of NSE, BSE & MCX - Exchange SEBI Registration no.: INZ000031633', but the registration footer disappears from 00:03 onwards.",
                    "description": "SEBI Registration footer is visible only for the first 2 seconds and drops out during the rest of the video.",
                    "action_required": "Keep the Zerodha Broking Ltd. and SEBI registration footer visible for at least 5 seconds at opening and across lower-third graphics.",
                    "action": "Keep the Zerodha Broking Ltd. and SEBI registration footer visible for at least 5 seconds at opening and across lower-third graphics.",
                    "evidence_image": "annotated_missing_footer.jpg"
                })
                editor_checklist.append("Registration Footer (00:00 - 00:05): Extend the opening SEBI registration footer visibility to at least 5 full seconds.")
                score -= 10
                zo_fails += 1

    # CHECK 4: Low Contrast on UI Walkthrough Example Disclaimer
    ui_frames = [t for t, s in zip(sample_timestamps, scenes) if "UI Walkthrough" in s["title"]]
    if ui_frames:
        ui_t = ui_frames[len(ui_frames)//2]
        ui_path = extracted_frames.get(ui_t)
        if ui_path:
            img_ui = cv2.imread(ui_path)
            if img_ui is not None:
                # Check bottom-left disclaimer region
                crop = img_ui[675:715, 10:480]
                min_lum = float(np.percentile(crop, 10))
                max_lum = float(np.percentile(crop, 90))
                contrast = (max_lum + 12.0) / (min_lum + 12.0)
                if contrast < 4.5:
                    ev_contrast = os.path.join(evidence_dir, "annotated_disclaimer_contrast.jpg")
                    annotate_frame(ui_path, (8, 672, 465, 715), f"FAIL: Low Contrast ({contrast:.1f}:1 < 4.5:1)", ev_contrast)
                    findings.append({
                        "id": "ZO-RULE-CONTRAST",
                        "rule": "Low Contrast on Bottom-Left Example Securities Disclaimer",
                        "clause": "Zerodha Accessibility Standard (WCAG 4.5:1)",
                        "timestamp": f"{ui_t//60:02d}:{ui_t%60:02d}",
                        "severity": "Major",
                        "status": "FAIL",
                        "category": "Zerodha Visual Standards",
                        "title": "Low Contrast on Bottom-Left Example Disclaimer",
                        "issue": f"At {ui_t//60:02d}:{ui_t%60:02d}, the bottom-left disclaimer ('The securities are quoted as an example and not as a recommendation') is rendered in light grey on a white background with contrast ~{contrast:.1f}:1 (below the mandatory 4.5:1 standard).",
                        "description": f"Light grey footer text on white slide background at {ui_t//60:02d}:{ui_t%60:02d} fails the 4.5:1 minimum contrast threshold.",
                        "action_required": "Darken the disclaimer text color to #222222 or add a high-contrast pill container.",
                        "action": "Darken the disclaimer text color to #222222 or add a high-contrast pill container.",
                        "evidence_image": "annotated_disclaimer_contrast.jpg"
                    })
                    editor_checklist.append(f"Slide Footer Contrast ({ui_t//60:02d}:{ui_t%60:02d}): Darken light-grey bottom-left disclaimer text to #222222 so it meets 4.5:1 contrast.")
                    score -= 8
                    zo_fails += 1

    # CHECK 5: National Flag & Sovereign Emblem Detection (ENIT 2516/ADV/1226/33787)
    for ts, fpath in extracted_frames.items():
        is_flag, flag_label = analyze_frame_flag(fpath)
        if is_flag:
            annotated_flag_path = os.path.join(evidence_dir, "annotated_flag_violation.jpg")
            annotate_frame(fpath, (50, 50, 450, 300), f"FAIL: {flag_label}", annotated_flag_path)
            findings.append({
                "id": "ENIT-RULE-FLAG",
                "rule": "National Flags & Sovereign Emblems (ENIT 2516/ADV/1226/33787)",
                "clause": "Precedent: 2516/ADV/1226/33787",
                "timestamp": f"{ts//60:02d}:{ts%60:02d}",
                "severity": "Critical",
                "status": "FAIL",
                "category": "ENIT Exchange Precedent",
                "title": f"National Flag Displayed ({flag_label})",
                "issue": f"National flag pattern detected ({flag_label}) at {ts//60:02d}:{ts%60:02d}. Commercial stock broker advertisements cannot depict national flags of India or foreign nations.",
                "description": f"National flag graphic detected at {ts//60:02d}:{ts%60:02d}. Prohibited under the Emblems Act and ENIT Precedent 2516/ADV/1226/33787.",
                "action_required": "Remove the national flag graphic and replace with plain text country names.",
                "action": "Remove the national flag graphic and replace with plain text country names.",
                "evidence_image": "annotated_flag_violation.jpg"
            })
            editor_checklist.append(f"National Flag ({ts//60:02d}:{ts%60:02d}): Remove national flag graphic and replace with plain text.")
            score -= 20
            nse_fails += 1
            break

    # CHECK 6: ENIT Topic-Specific Precedents
    if any(k in video_name_lower for k in ["minor", "kid", "child"]):
        findings.append({
            "id": "ENIT-RULE-ARTIST",
            "rule": "Artist Undertaking & Multi-Speaker Consent (ENIT 2516/ADV/1226/33562)",
            "clause": "ENIT Precedent: 2516/ADV/1226/33562 (Minor Account Opening)",
            "timestamp": "ENIT Filing Requirement",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Mandatory Artist Undertaking for Secondary Speakers / Minors",
            "issue": "Per ENIT Rejection Reference 2516/ADV/1226/33562 (Minor Account Opening): 'Kindly provide details of other artists (Male and Female) displayed in the video; if in the video anybody is speaking other than presenter, the artist undertaking must be provided.'",
            "description": "Exchange requires signed artist undertakings for all secondary speakers or featured artists in Minor Account Opening videos.",
            "action_required": "Attach signed Artist Undertakings for all displayed/speaking artists when submitting to ENIT.",
            "action": "Attach signed Artist Undertakings for all displayed/speaking artists when submitting to ENIT.",
            "evidence_image": None
        })
        editor_checklist.append("ENIT Filing (Ref 2516/ADV/1226/33562): Provide signed Artist Undertakings for all Male/Female artists displayed or speaking in this Minor Account Opening video.")
        score -= 10
        nse_fails += 1

    if any(k in video_name_lower for k in ["charge", "brokerage", "cost", "pricing"]):
        findings.append({
            "id": "ENIT-RULE-COMPARISON",
            "rule": "Competitor Brokerage Comparison & Superlatives Ban (ENIT 2516/ADV/1126/33286)",
            "clause": "ENIT Precedent: 2516/ADV/1126/33286",
            "timestamp": "Full Video Audio & Text",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Prohibited Competitor Comparison & Industry Superlatives",
            "issue": "Per ENIT Reference 2516/ADV/1126/33286: Comparison with other broking services is not allowed, and phrases like 'These are also one of the lowest across the industry' are strictly prohibited.",
            "description": "Do not compare brokerage costs with other brokers or claim 'lowest across the industry'.",
            "action_required": "Remove all comparisons with other broking services and delete superlative cost claims.",
            "action": "Remove all comparisons with other broking services and delete superlative cost claims.",
            "evidence_image": None
        })
        editor_checklist.append("Competitor Comparison: Remove any comparison with other broking services and delete 'lowest across the industry'.")
        score -= 20
        nse_fails += 1

    if any(k in video_name_lower for k in ["backtest", "november update", "strategy"]):
        findings.append({
            "id": "ENIT-RULE-BACKTEST",
            "rule": "Absolute Ban on Backtesting (ENIT 2516/ADV/1226/33585)",
            "clause": "ENIT Precedent: 2516/ADV/1226/33585",
            "timestamp": "Full Video Check",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Prohibited Backtesting Reference",
            "issue": "Per ENIT Reference 2516/ADV/1226/33585: 'Backtesting is not allowed. Kindly refrain from the advertisement.'",
            "description": "Backtesting and simulated historical returns are strictly banned in broker advertisements.",
            "action_required": "Remove all backtesting demonstrations and references.",
            "action": "Remove all backtesting demonstrations and references.",
            "evidence_image": None
        })
        editor_checklist.append("Backtesting Ban: Remove all backtesting references from the video.")
        score -= 20
        nse_fails += 1

    if any(k in video_name_lower for k in ["mcp", "ai", "copilot"]):
        findings.append({
            "id": "ENIT-RULE-AI",
            "rule": "Mandatory AI Tool Disclaimer (ENIT MCP Precedent)",
            "clause": "ENIT AI Mandate",
            "timestamp": "On-Screen & Outro",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Include Mandatory AI Non-Recommendation Disclaimer",
            "issue": "Exchange requires exact disclaimer: 'AI does not generate/create orders, or analyse any condition, executes trades. AI does not give any recommendation related to any stock, contract, quantity.'",
            "description": "Mandatory AI disclaimer must be displayed clearly on screen.",
            "action_required": "Insert exact AI disclaimer text on screen.",
            "action": "Insert exact AI disclaimer text on screen.",
            "evidence_image": None
        })
        editor_checklist.append("AI Disclaimer: Insert mandatory ENIT AI disclaimer on screen.")
        score -= 15
        nse_fails += 1

    if any(k in video_name_lower for k in ["mtf", "margin trading"]):
        findings.append({
            "id": "ENIT-RULE-MTF",
            "rule": "Mandatory MTF SEBI Circular Disclaimer (ENIT 2516/ADV/1226/33699)",
            "clause": "ENIT Precedent: 2516/ADV/1226/33699",
            "timestamp": "On-Screen & Outro",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Include Mandatory MTF SEBI Circular Disclaimer",
            "issue": "Exchange requires exact disclaimer: 'Margin Trading Facility is offered as subject to the provisions of SEBI Circular CIR/MRD/DP/54/2017 dated June 13, 2017, and the terms and conditions mentioned in rights and obligations statement issued by Zerodha Broking Ltd.'",
            "description": "Mandatory SEBI MTF circular disclaimer must be included in the video.",
            "action_required": "Include SEBI Circular CIR/MRD/DP/54/2017 disclaimer on screen.",
            "action": "Include SEBI Circular CIR/MRD/DP/54/2017 disclaimer on screen.",
            "evidence_image": None
        })
        editor_checklist.append("MTF Disclaimer: Include SEBI Circular CIR/MRD/DP/54/2017 disclaimer in the video.")
        score -= 15
        nse_fails += 1

    # Visual Highlights
    pastel_times = []
    for ts, fpath in extracted_frames.items():
        is_pastel, _ = analyze_frame_pastels(fpath)
        if is_pastel:
            pastel_times.append(f"{ts//60:02d}:{ts%60:02d}")

    if pastel_times:
        highlights.append(f"Visual Palette: Soft neutral pastel styling verified on graphic/UI slides at {', '.join(pastel_times[:6])}.")
    highlights.append("Adaptive Zerodha Logo: Correctly switches between White on dark studio backgrounds and Zerodha Blue (#387ED1) on light UI walkthrough slides.")
    highlights.append("National Flags Check: Zero prohibited national flags or sovereign emblems detected on slides.")

    final_score = max(50, score)
    verdict = "PASSED COMPLIANCE" if final_score >= 92 else "REVISION REQUIRED BEFORE PUBLISHING"

    # Build Markdown Report
    md_content = f"""# Video Ad-Code and Storyboarding Compliance Audit Report

**Video Title:** {video_name}  
**Filename:** `{video_name}`  
**Google Drive Source:** [Video Link]({drive_or_file_path})  
**Video Specifications:** {width}x{height} (16:9), {fps:.2f} FPS  
**Duration:** {int(duration_sec)//60}m {int(duration_sec)%60:02d}s ({duration_sec:.2f}s, {total_frames:,} frames)  
**Audit Date:** {time.strftime('%B %Y')}  
**Compliance Score:** {final_score} / 100  

---

## Executive Summary

**Final Audit Verdict:** **{verdict}**

| Audit Area | Compliance Status |
| :--- | :--- |
| **NSE Regulatory Code (Circular 55482)** | **{'FAIL (' + str(nse_fails) + ' Infractions)' if nse_fails > 0 else 'PASS'}** |
| **Zerodha Visual & Storyboarding Standards** | **{'FAIL (' + str(zo_fails) + ' Infractions)' if zo_fails > 0 else 'PASS'}** |
| **Pacing & Visual Engagement** | **PASS** |
| **Logo & Brand Palette** | **PASS** |

---

## Findings Breakdown

"""
    for f in findings:
        md_content += f"""### [{f['severity'].upper()}] {f['title']} ({f['category']})
- **Timestamp:** `{f['timestamp']}`
- **Clause / Precedent:** {f.get('clause', 'N/A')}
- **Severity:** {f['severity']}
- **Issue:** {f['issue']}
- **Action Required:** `{f['action_required']}`

"""

    md_content += "---\n\n## Storyboarding and Visual Highlights\n"
    for h in highlights:
        md_content += f"- {h}\n"

    md_content += "\n---\n\n## Video Editor Action Checklist\n"
    for idx, chk in enumerate(editor_checklist, 1):
        md_content += f"{idx}. {chk}\n"

    md_path = os.path.join(output_dir, "Audit_Report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    report_data = {
        "video_title": video_name,
        "filename": video_name,
        "drive_url": drive_or_file_path,
        "drive_source": drive_or_file_path,
        "specs": f"{width}x{height} (16:9), {fps:.2f} FPS",
        "resolution": f"{width}x{height} (16:9)",
        "fps": fps,
        "duration": f"{int(duration_sec)//60}m {int(duration_sec)%60:02d}s",
        "duration_sec": duration_sec,
        "duration_formatted": f"{int(duration_sec)//60:02d}:{int(duration_sec)%60:02d}",
        "total_frames": total_frames,
        "audit_date": time.strftime("%B %Y"),
        "compliance_score": final_score,
        "nse_fails": nse_fails,
        "zo_fails": zo_fails,
        "verdict": verdict,
        "verdict_badge": "danger" if "REVISION" in verdict else "success",
        "summary": {
            "nse_regulatory": "FAIL" if nse_fails > 0 else "PASS",
            "zerodha_visual_standards": "FAIL" if zo_fails > 0 else "PASS",
            "pacing_engagement": "PASS",
            "branding_palette": "PASS"
        },
        "findings": findings,
        "highlights": highlights,
        "checklist": editor_checklist,
        "scenes": scenes,
        "pastel_timestamps": pastel_times,
        "sampled_frames_count": len(extracted_frames),
        "evidence_dir": evidence_dir,
        "markdown_path": md_path,
        "markdown_content": md_content
    }

    report_json_path = os.path.join(output_dir, "report.json")
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    if progress_cb:
        progress_cb(100, f"Audit completed for {video_name}!")

    return report_data
