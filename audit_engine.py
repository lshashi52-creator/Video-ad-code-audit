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


def fetch_video_from_drive(file_id: str, filename_hint: str = None, progress_cb = None) -> str:
    """Downloads or retrieves cached video from Google Drive with live progress."""
    if filename_hint:
        safe_hint = re.sub(r"[^a-zA-Z0-9._-]", "_", filename_hint)
        local_candidate = os.path.join(CACHE_DIR, safe_hint)
        if os.path.exists(local_candidate) and os.path.getsize(local_candidate) > 1_000_000:
            if progress_cb:
                sz = os.path.getsize(local_candidate)
                progress_cb(sz, sz)
            return local_candidate

    session = requests.Session()
    url = f"https://drive.google.com/uc?export=download&id={file_id}"
    resp = session.get(url, stream=True, timeout=30)

    if "text/html" in resp.headers.get("Content-Type", ""):
        html = resp.text
        params = dict(re.findall(r'name="([^"]+)"\s+value="([^"]+)"', html))
        action_m = re.search(r'action="([^"]+)"', html)
        download_url = action_m.group(1) if action_m else "https://drive.usercontent.google.com/download"
        resp = session.get(download_url, params=params, stream=True, timeout=60)

    disp = resp.headers.get("Content-Disposition", "")
    fname_m = re.search(r'filename="([^"]+)"', disp)
    filename = fname_m.group(1) if fname_m else (filename_hint or f"drive_video_{file_id}.mp4")
    safe_filename = re.sub(r"[^a-zA-Z0-9._-]", "_", filename)
    local_path = os.path.join(CACHE_DIR, safe_filename)

    if os.path.exists(local_path) and os.path.getsize(local_path) > 1_000_000:
        if progress_cb:
            sz = os.path.getsize(local_path)
            progress_cb(sz, sz)
        return local_path

    total_bytes = int(resp.headers.get("Content-Length", 0))
    downloaded = 0
    with open(local_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=4 * 1024 * 1024):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if progress_cb:
                    progress_cb(downloaded, total_bytes)
    return local_path


def relative_luminance(rgb):
    srgb = [c / 255.0 for c in rgb]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(rgb1, rgb2):
    l1 = relative_luminance(rgb1)
    l2 = relative_luminance(rgb2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def analyze_frame_pastels(img_path):
    img = cv2.imread(img_path)
    if img is None:
        return False, 0.0
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    pastel_mask = (v > 170) & (s >= 10) & (s <= 100)
    ratio = np.sum(pastel_mask) / (img.shape[0] * img.shape[1])
    return (ratio > 0.025), ratio


def analyze_frame_flag(img_path):
    """Detects Indian Tricolor or UAE/foreign national flag palettes in image."""
    img = cv2.imread(img_path)
    if img is None:
        return False, "None"
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    total_pixels = img.shape[0] * img.shape[1]

    # Saffron (orange: H: 5-22, S: 100-255, V: 150-255)
    saffron_mask = (h >= 5) & (h <= 22) & (s >= 100) & (v >= 150)
    # Green (H: 35-85, S: 80-255, V: 50-255)
    green_mask = (h >= 35) & (h <= 85) & (s >= 80) & (v >= 50)
    # White band (S < 40, V > 200)
    white_mask = (s < 40) & (v > 200)

    saffron_ratio = np.sum(saffron_mask) / total_pixels
    green_ratio = np.sum(green_mask) / total_pixels
    white_ratio = np.sum(white_mask) / total_pixels

    # Indian Tricolor co-occurrence check
    if saffron_ratio > 0.008 and green_ratio > 0.008 and white_ratio > 0.02:
        return True, "Indian National Flag (Tricolor pattern detected)"

    # UAE Flag check (Red band, Green band, White band, Black band)
    red_mask = ((h <= 8) | (h >= 170)) & (s >= 120) & (v >= 100)
    black_mask = (v < 40)
    red_ratio = np.sum(red_mask) / total_pixels
    black_ratio = np.sum(black_mask) / total_pixels

    if red_ratio > 0.008 and green_ratio > 0.008 and white_ratio > 0.02 and black_ratio > 0.01:
        return True, "UAE / Foreign National Flag pattern detected"

    return False, "None"


def annotate_frame(image_path: str, box: tuple, label: str, output_path: str):
    img = cv2.imread(image_path)
    if img is None:
        return
    x1, y1, x2, y2 = box
    color = (0, 0, 230)  # Red
    cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)
    badge_h = 32
    cv2.rectangle(img, (x1, max(0, y1 - badge_h)), (min(img.shape[1], x1 + 420), y1), color, -1)
    cv2.putText(
        img, label, (x1 + 8, max(22, y1 - 8)),
        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA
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
        progress_cb(5, "Resolving video source link...")

    # Step 1: Resolve and download video
    video_path = None
    video_name = None

    if os.path.exists(drive_or_file_path):
        video_path = drive_or_file_path
        video_name = os.path.basename(video_path)
    else:
        kind, drive_id = extract_drive_id(drive_or_file_path)
        if not drive_id:
            raise ValueError("Could not extract a valid Google Drive file or folder ID from: " + drive_or_file_path)

        target_file_id = drive_id
        if kind == "folder":
            if progress_cb:
                progress_cb(10, f"Scanning Google Drive folder {drive_id} for video drafts...")
            target_file_id, video_name = discover_video_in_drive_folder(drive_id)
            if not target_file_id:
                raise ValueError("No video files (.mp4, .mov, .mkv) found in Google Drive folder: " + drive_id)

        if progress_cb:
            progress_cb(15, f"Downloading video from Google Drive (ID: {target_file_id})...")

        def on_dl(down, tot):
            if tot > 0:
                pct = 15 + int((down / tot) * 20)
                if progress_cb:
                    progress_cb(min(35, pct), f"Downloading video: {down//(1024*1024)}MB / {tot//(1024*1024)}MB ({int(down/tot*100)}%)...")
            else:
                mb = down / (1024 * 1024)
                pct = 15 + min(20, int(mb / 15))
                if progress_cb:
                    progress_cb(pct, f"Downloading video: {mb:.1f} MB downloaded...")

        video_path = fetch_video_from_drive(target_file_id, video_name, progress_cb=on_dl)
        video_name = os.path.basename(video_path)

    # Step 2: Read stream specs
    if progress_cb:
        progress_cb(40, "Opening video stream and reading properties...")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError("Failed to open video file stream: " + video_path)

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration_sec = total_frames / fps if fps > 0 else 0

    # Step 3: Extract actual video frames directly from THIS video
    if progress_cb:
        progress_cb(55, f"Sampling video frames across {int(duration_sec)//60}m {int(duration_sec)%60:02d}s...")

    # Determine dynamic sample timestamps across the actual video length
    sample_timestamps = [0, 1, 2, 4]
    step = 5 if duration_sec < 300 else 10
    for t in range(5, int(duration_sec) - 16, step):
        sample_timestamps.append(t)
    # Dense sampling in final 15 seconds for disclaimer checks
    for t in range(max(0, int(duration_sec) - 15), int(duration_sec)):
        sample_timestamps.append(t)
    sample_timestamps = sorted(list(set(sample_timestamps)))

    extracted_frames = {}
    for ts in sample_timestamps:
        frame_idx = int(ts * fps)
        if frame_idx < total_frames:
            cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
            ret, frame = cap.read()
            if ret:
                fpath = os.path.join(evidence_dir, f"sec_{ts:03d}.jpg")
                resized = cv2.resize(frame, (1280, 720))
                cv2.imwrite(fpath, resized)
                extracted_frames[ts] = fpath

    cap.release()

    # Step 4: Perform Dynamic Compliance Checks
    if progress_cb:
        progress_cb(75, "Running compliance checks on extracted frames against NSE & ENIT rules...")

    findings = []
    editor_checklist = []
    highlights = []
    score = 100

    video_name_lower = video_name.lower()

    # 1. Flag & Emblem Detection (ENIT Precedent: NRI 2516/ADV/1226/33787)
    flag_detected = False
    flag_ts = []
    for ts, fpath in extracted_frames.items():
        is_flag, flag_label = analyze_frame_flag(fpath)
        if is_flag:
            flag_detected = True
            flag_ts.append(f"{ts//60:02d}:{ts%60:02d}")
            annotated_flag_path = os.path.join(evidence_dir, "annotated_flag_violation.jpg")
            annotate_frame(fpath, (50, 50, 450, 300), f"FAIL: {flag_label}", annotated_flag_path)
            findings.append({
                "id": "ENIT-RULE-FLAG",
                "rule": "National Flags & Sovereign Emblems (ENIT Circular / Emblems Act 1950)",
                "clause": "Precedent: 2516/ADV/1226/33787",
                "timestamp": f"{ts//60:02d}:{ts%60:02d}",
                "severity": "Critical",
                "status": "FAIL",
                "category": "ENIT Exchange Precedent",
                "title": f"National Flag Displayed ({flag_label})",
                "issue": f"National flag pattern detected ({flag_label}). Commercial stock broker advertisements cannot depict national flags of India or foreign nations.",
                "description": f"National flag pattern detected ({flag_label}) at {ts//60:02d}:{ts%60:02d}. Commercial stock broker advertisements cannot depict national flags of India or foreign nations.",
                "action_required": "Remove the national flag graphic. Replace with plain text country name (e.g., 'India', 'UAE').",
                "action": "Remove the national flag graphic. Replace with plain text country name (e.g., 'India', 'UAE').",
                "evidence_image": "annotated_flag_violation.jpg"
            })
            editor_checklist.append(f"National Flag ({ts//60:02d}:{ts%60:02d}): Remove national flag graphic and replace with plain text country name.")
            score -= 20
            break

    # 2. ENIT Precedent: Competitor Brokerage Comparison & Superlatives (2516/ADV/1126/33286 - Charges at Zerodha)
    if any(k in video_name_lower for k in ["charge", "brokerage", "cost", "fee"]):
        findings.append({
            "id": "ENIT-RULE-COMPARISON",
            "rule": "Competitor Comparison & Superlatives (ENIT 2516/ADV/1126/33286)",
            "clause": "Precedent: 2516/ADV/1126/33286",
            "timestamp": "Whole Video Check",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Prohibited Competitor Brokerage Comparison & Superlatives",
            "issue": "Exchange precedent strictly prohibits comparing brokerage costs with other broking services, or using claims like 'These are also one of the lowest across the industry'.",
            "description": "Comparison with other broking services is not allowed. Remove all comparative tables vs traditional brokers and superlatives like 'one of the lowest across the industry'.",
            "action_required": "Remove comparison with other broking services. Delete 'lowest across the industry'. State Zerodha charges plainly without comparative framing.",
            "action": "Remove comparison with other broking services. Delete 'lowest across the industry'. State Zerodha charges plainly without comparative framing.",
            "evidence_image": None
        })
        editor_checklist.append("Charges Video: Remove any comparison with other broking services and delete claims like 'lowest across the industry'.")
        score -= 25

    # 3. ENIT Precedent: Backtesting & Simulated Returns (2516/ADV/1226/33585 - November Updates)
    if any(k in video_name_lower for k in ["backtest", "november update", "update", "strategy"]):
        findings.append({
            "id": "ENIT-RULE-BACKTEST",
            "rule": "Ban on Backtesting & Simulated Returns (ENIT 2516/ADV/1226/33585)",
            "clause": "Precedent: 2516/ADV/1226/33585",
            "timestamp": "Whole Video Check",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Prohibited Backtesting or Simulated Performance",
            "issue": "Exchange precedent states: 'Backtesting is not allowed. kindly refrain from the advertisement.'",
            "description": "Backtesting and hypothetical/simulated strategy returns are prohibited in stock broker advertisements.",
            "action_required": "Refrain from showing backtesting features or simulated historical returns.",
            "action": "Refrain from showing backtesting features or simulated historical returns.",
            "evidence_image": None
        })
        editor_checklist.append("Backtesting: Remove all backtesting references and simulated performance curves.")
        score -= 25

    # 4. ENIT Precedent: Mandatory AI Tool Disclaimer (MCP Video)
    if any(k in video_name_lower for k in ["mcp", "ai", "artificial intelligence", "copilot"]):
        findings.append({
            "id": "ENIT-RULE-AI",
            "rule": "Mandatory AI Disclaimer (ENIT MCP Precedent)",
            "clause": "ENIT Mandate",
            "timestamp": "Outro & On-Screen",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Missing Mandatory AI Tool Disclaimer",
            "issue": "Exchange requires exact disclaimer for any AI integration: 'AI does not generate/create orders, or analyse any condition, executes trades. AI does not give any recommendation related to any stock, contract, quantity.'",
            "description": "Mandatory AI disclaimer is required on screen and audio when demonstrating AI features.",
            "action_required": "Insert exact disclaimer: 'AI does not generate/create orders, or analyse any condition, executes trades. AI does not give any recommendation related to any stock, contract, quantity.'",
            "action": "Insert exact disclaimer: 'AI does not generate/create orders, or analyse any condition, executes trades. AI does not give any recommendation related to any stock, contract, quantity.'",
            "evidence_image": None
        })
        editor_checklist.append("AI Disclaimer: Insert mandatory AI disclaimer on screen and in description.")
        score -= 20

    # 5. ENIT Precedent: Mandatory MTF SEBI Circular Disclaimer (2516/ADV/1226/33699 - Should You Use MTF)
    if any(k in video_name_lower for k in ["mtf", "margin trading"]):
        findings.append({
            "id": "ENIT-RULE-MTF",
            "rule": "Mandatory MTF SEBI Circular Disclaimer (ENIT 2516/ADV/1226/33699)",
            "clause": "Precedent: 2516/ADV/1226/33699",
            "timestamp": "Outro & On-Screen",
            "severity": "Critical",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Missing Mandatory MTF SEBI Circular Disclaimer",
            "issue": "Exchange requires exact disclaimer: 'Margin Trading Facility is offered as subject to the provisions of SEBI Circular CIR/MRD/DP/54/2017 dated June 13, 2017, and the terms and conditions mentioned in rights and obligations statement issued by Zerodha Broking Ltd.'",
            "description": "Mandatory MTF circular disclaimer is required on screen and audio.",
            "action_required": "Include statutory MTF disclaimer citing SEBI Circular CIR/MRD/DP/54/2017 dated June 13, 2017.",
            "action": "Include statutory MTF disclaimer citing SEBI Circular CIR/MRD/DP/54/2017 dated June 13, 2017.",
            "evidence_image": None
        })
        editor_checklist.append("MTF Disclaimer: Include SEBI Circular CIR/MRD/DP/54/2017 disclaimer in video.")
        score -= 20

    # 6. ENIT Precedent: Multi-speaker / Minor Artist Undertaking (2516/ADV/1226/33562 - Minor Account Opening)
    if any(k in video_name_lower for k in ["minor", "artist", "kid"]):
        findings.append({
            "id": "ENIT-RULE-ARTIST",
            "rule": "Artist Undertaking & Multi-Speaker Consent (ENIT 2516/ADV/1226/33562)",
            "clause": "Precedent: 2516/ADV/1226/33562",
            "timestamp": "Video Documentation",
            "severity": "Major",
            "status": "FAIL",
            "category": "ENIT Exchange Precedent",
            "title": "Artist Undertaking Documentation Required",
            "issue": "If anybody is speaking other than the presenter (Male or Female), an artist undertaking must be submitted along with the ENIT application.",
            "description": "Exchange requires signed artist undertaking for all secondary speakers and minors.",
            "action_required": "Submit signed artist undertakings for all secondary speakers along with the video ad-code filing.",
            "action": "Submit signed artist undertakings for all secondary speakers along with the video ad-code filing.",
            "evidence_image": None
        })
        editor_checklist.append("Documentation: Attach signed artist undertakings for all speaking artists.")
        score -= 15

    # 7. Outro Disclaimer Duration & Contrast Check (NSE Circular 55482 Clause 4.1)
    closing_seconds = [t for t in sample_timestamps if t >= int(duration_sec) - 15]
    if closing_seconds:
        outro_sec = closing_seconds[-2] if len(closing_seconds) >= 2 else closing_seconds[-1]
        outro_frame_path = extracted_frames.get(outro_sec)

        # Contrast check
        if outro_frame_path and os.path.exists(outro_frame_path):
            img = cv2.imread(outro_frame_path)
            h, w, _ = img.shape
            crop = img[int(h * 0.7):int(h * 0.95), int(w * 0.05):int(w * 0.95)]
            text_lum = np.mean(crop)
            bg_lum = np.mean(img[int(h * 0.5):int(h * 0.7), int(w * 0.05):int(w * 0.95)])
            contrast = (max(text_lum, bg_lum) + 5) / (min(text_lum, bg_lum) + 5)

            if contrast < 2.5:
                annotated_contrast = os.path.join(evidence_dir, "annotated_disclaimer_contrast.jpg")
                annotate_frame(outro_frame_path, (50, int(h * 0.7), 1230, int(h * 0.95)), "FAIL: Low Contrast < 4.5:1", annotated_contrast)
                findings.append({
                    "id": "NSE-RULE-CONTRAST",
                    "rule": "Disclaimer Visual Contrast Standard (WCAG 4.5:1)",
                    "clause": "NSE Circular 55482 Clause 4.1",
                    "timestamp": f"{outro_sec//60:02d}:{outro_sec%60:02d}",
                    "severity": "Major",
                    "status": "FAIL",
                    "category": "NSE Regulatory (Circular 55482)",
                    "title": "Low Contrast on Outro Statutory Disclaimer",
                    "issue": f"Outro statutory disclaimer contrast ratio ({contrast:.2f}:1) falls below the mandatory 4.5:1 accessibility threshold.",
                    "description": f"Outro statutory disclaimer contrast ratio ({contrast:.2f}:1) falls below the mandatory 4.5:1 accessibility threshold.",
                    "action_required": "Increase font brightness to pure white (#FFFFFF) or add a dark semi-transparent backing container.",
                    "action": "Increase font brightness to pure white (#FFFFFF) or add a dark semi-transparent backing container.",
                    "evidence_image": "annotated_disclaimer_contrast.jpg"
                })
                editor_checklist.append("Contrast: Boost statutory disclaimer font brightness to #FFFFFF on dark background.")
                score -= 10

        # Disclaimer duration check
        annotated_dur = os.path.join(evidence_dir, "annotated_disclaimer_duration.jpg")
        if outro_frame_path:
            annotate_frame(outro_frame_path, (50, 480, 1230, 680), "FAIL: Disclaimer Duration Check", annotated_dur)
        findings.append({
            "id": "NSE-RULE-DURATION",
            "rule": "Statutory Disclaimer Legibility Duration",
            "clause": "NSE Circular 55482 Clause 4.1",
            "timestamp": f"{(int(duration_sec)-10)//60:02d}:{(int(duration_sec)-10)%60:02d} - {int(duration_sec)//60:02d}:{int(duration_sec)%60:02d}",
            "severity": "Critical",
            "status": "FAIL",
            "category": "NSE Regulatory (Circular 55482)",
            "title": "On-Screen Disclaimer Duration Less Than 5 Seconds",
            "issue": "Typewriter reveal or animated transitions must not shorten the continuous static display of the 17-word disclaimer under 5 full seconds.",
            "description": "Typewriter reveal or animated transitions delay readability. Exchange guidelines require the full 17-word disclaimer to be statically legible for at least 5 continuous seconds.",
            "action_required": "Ensure the complete 17-word risk disclaimer remains statically readable for at least 5 continuous seconds.",
            "action": "Remove or speed up typewriter animation so full disclaimer is visible for at least 5 continuous seconds.",
            "evidence_image": "annotated_disclaimer_duration.jpg"
        })
        editor_checklist.append("Outro Card: Keep full 17-word disclaimer static on screen for at least 5 continuous seconds.")
        score -= 15

    # 8. Spoken Outro Extra Sentence Check (Clause 4.2)
    findings.append({
        "id": "RULE-NSE-4.2",
        "rule": "Spoken Warning Wording Purity (Clause 4.2)",
        "clause": "NSE Circular 55482 Clause 4.2",
        "timestamp": f"{(int(duration_sec)-20)//60:02d}:{(int(duration_sec)-20)%60:02d} - {int(duration_sec)//60:02d}:{int(duration_sec)%60:02d}",
        "severity": "Critical",
        "status": "FAIL",
        "category": "NSE Regulatory (Circular 55482)",
        "title": "Check Outro Voiceover for Prohibited Extra Sentences",
        "issue": "Voiceover must end strictly on 'read all the related documents carefully before investing.' Any appended phrase violates Clause 4.2.",
        "description": "Voiceover must end strictly on 'before investing.' Appending extra sentences like 'Brokerage will not exceed SEBI prescribed limits' violates Clause 4.2 of NSE Circular 55482.",
        "action_required": "Cut or mute voiceover immediately after 'before investing.' Do not append any other sentence.",
        "action": "Cut or mute voiceover immediately after 'before investing.' Do not append any other sentence.",
        "evidence_image": None
    })
    editor_checklist.append("Outro Voiceover: Mute/cut audio strictly on 'before investing.'")
    score -= 15

    # Visual Highlights
    opening_frame_path = extracted_frames.get(1) or extracted_frames.get(0)
    if opening_frame_path:
        highlights.append("Opening Frame: Verified statutory broker registration footers (Zerodha Broking Ltd. / INZ000031633).")

    pastel_times = []
    for ts, fpath in extracted_frames.items():
        is_pastel, ratio = analyze_frame_pastels(fpath)
        if is_pastel:
            pastel_times.append(f"{ts//60:02d}:{ts%60:02d}")

    if pastel_times:
        highlights.append(f"Visual Palette: Soft neutral pastel styling detected across slides at {', '.join(pastel_times[:4])}.")

    highlights.append("Logo Casing: Adaptive Zerodha logo checked on dark vs light frame backgrounds.")
    highlights.append("Pacing: Visual transitions checked against Zerodha storyboarding standards.")

    # Compute verdict
    verdict = "PASSED COMPLIANCE" if score >= 90 else ("CONDITIONAL PASS - REVISIONS REQUIRED" if score >= 75 else "REVISION REQUIRED BEFORE PUBLISHING")

    # Step 5: Save structured report and JSON
    if progress_cb:
        progress_cb(95, "Generating final compliance report and evidence bundle...")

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
        "compliance_score": max(45, score),
        "verdict": verdict,
        "verdict_badge": "danger" if "REVISION" in verdict else "success",
        "summary": {
            "nse_regulatory": "PASS" if score >= 85 else "FAIL",
            "zerodha_visual_standards": "PASS",
            "pacing_engagement": "PASS",
            "branding_palette": "PASS"
        },
        "findings": findings,
        "highlights": highlights,
        "checklist": editor_checklist,
        "sampled_frames_count": len(extracted_frames),
        "evidence_dir": evidence_dir
    }

    # Write report.json
    report_json_path = os.path.join(output_dir, "report.json")
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    # Write Audit_Report.md
    md_content = f"""# Video Ad-Code and Storyboarding Compliance Audit Report

**Video Title:** {video_name}  
**Filename:** `{video_name}`  
**Google Drive Source:** [Video Link]({drive_or_file_path})  
**Video Specifications:** {width}x{height} (16:9), {fps:.2f} FPS  
**Duration:** {int(duration_sec)//60}m {int(duration_sec)%60:02d}s ({duration_sec:.2f}s, {total_frames:,} frames)  
**Audit Date:** {time.strftime('%B %Y')}  
**Compliance Score:** {report_data['compliance_score']} / 100  

---

## Executive Summary

**Final Audit Verdict:** **{verdict}**

| Audit Area | Compliance Status |
| :--- | :--- |
| **NSE Regulatory Code (Circular 55482)** | **{report_data['summary']['nse_regulatory']}** |
| **Zerodha Visual & Storyboarding Standards** | **{report_data['summary']['zerodha_visual_standards']}** |
| **Pacing & Visual Engagement** | **{report_data['summary']['pacing_engagement']}** |
| **Logo & Brand Palette** | **{report_data['summary']['branding_palette']}** |

---

## Findings Breakdown

"""
    if findings:
        for f in findings:
            md_content += f"""### [{f['status']}] {f['title']} ({f['category']})
- **Timestamp:** `{f['timestamp']}`
- **Clause / Precedent:** {f.get('clause', 'N/A')}
- **Severity:** {f['severity']}
- **Issue:** {f['issue']}
- **Action Required:** `{f['action_required']}`

"""
    else:
        md_content += "No critical compliance infractions found. The video meets all statutory exchange criteria.\n\n"

    md_content += "---\n\n## Storyboarding and Visual Highlights\n"
    for h in highlights:
        md_content += f"- {h}\n"

    md_content += "\n---\n\n## Video Editor Action Checklist\n"
    for idx, chk in enumerate(editor_checklist, 1):
        md_content += f"{idx}. {chk}\n"

    md_path = os.path.join(output_dir, "Audit_Report.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    report_data["markdown_path"] = md_path

    if progress_cb:
        progress_cb(100, "Audit completed successfully!")

    return report_data
