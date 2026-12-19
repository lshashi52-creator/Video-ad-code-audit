# -*- coding: utf-8 -*-
"""
Zerodha Video Ad-Code & Storyboarding Compliance Engine
Implements automated validation against:
1. NSE Circular 55482 (Stock Broker Advertising Code)
2. Zerodha 13-Point Storyboarding and Visual Guidelines
"""

import os
import re
import cv2
import time
import json
import shutil
import urllib.parse
import requests
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ALLOWED_ABBREVIATIONS = {'IPO', 'CDS', 'F&O', 'SDLs', 'PIS', 'OTP', 'ABC', 'MCP', 'NRML', 'SWP', 'SGBs', 'NSDL', 'NFO', 'PDF', 'GOI', 'AMO', 'MIS', 'FDs', 'MTF', 'SEBI', 'RBI', 'NRI', 'MCX', 'ETF', 'SIP', 'G-Sec', 'NPS', 'ETFs', 'BFO', 'MTM', 'POA', 'T-Bills', 'CAS', 'HUF', 'ISIN', 'NSE', 'NRE', 'BCD', 'IPOs', 'SLB', 'NRO', 'G-Secs', 'YTM', 'AMC', 'CNC', 'ICCL', 'AI', 'SDL', 'STP', 'API', 'SGB', 'GTT', 'ID', 'SME', 'PAN', 'CDSL', 'ATO', 'FAQs', 'FATCA', 'CLI', 'VWAP', 'NCDEX', 'NAV', 'SIF', 'P&L', 'NCL', 'UPI', 'FD', 'DDPI', 'TFC', 'SIFs', 'FAQ', 'XYZ', 'BSE', 'TPIN', 'ELSS', 'T-Bill'}

AMERICAN_TO_BRITISH = {'notarization': 'notarisation', 'authorized': 'authorised', 'authorize': 'authorise', 'authorization': 'authorisation', 'color': 'colour', 'colors': 'colours', 'colored': 'coloured', 'analyze': 'analyse', 'analyzed': 'analysed', 'analyzing': 'analysing', 'aluminum': 'aluminium', 'canceled': 'cancelled', 'canceling': 'cancelling', 'center': 'centre', 'program': 'programme', 'personalize': 'personalise', 'organization': 'organisation', 'recognize': 'recognise', 'defense': 'defence'}

PROHIBITED_SUPERLATIVES = ['guaranteed', 'guarantee', 'safest', 'risk-free', 'risk free', '100% safe', 'no risk', 'best broker', 'highest returns', 'assured returns', 'zero risk']

def extract_drive_id(url_or_path: str):
    m_file = re.search(r"/file/d/([a-zA-Z0-9_-]+)", url_or_path)
    if m_file:
        return ("file", m_file.group(1))
    m_folder = re.search(r"/folders/([a-zA-Z0-9_-]+)", url_or_path)
    if m_folder:
        return ("folder", m_folder.group(1))
    m_id = re.search(r"[?&]id=([a-zA-Z0-9_-]+)", url_or_path)
    if m_id:
        return ("file", m_id.group(1))
    return (None, None)


def discover_video_in_drive_folder(folder_id: str) -> tuple:
    items = list_drive_folder_items(folder_id)
    videos = []
    for item in items:
        name = item["name"].lower()
        if any(name.endswith(ext) for ext in [".mp4", ".mov", ".mkv", ".avi"]):
            score = get_video_score(item["name"])
            videos.append((score, item["id"], item["name"]))
    if not videos:
        # Check subfolders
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
    if filename_hint:
        safe_hint = re.sub(r"[^a-zA-Z0-9._-]", "_", filename_hint)
        local_candidate = os.path.join(CACHE_DIR, safe_hint)
        if os.path.exists(local_candidate) and os.path.getsize(local_candidate) > 1_000_000:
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


def annotate_frame(image_path: str, box: tuple, label: str, output_path: str):
    """Draws clear red bounding box and high-visibility text badge."""
    img = cv2.imread(image_path)
    if img is None:
        return
    x1, y1, x2, y2 = box
    color = (0, 0, 230)  # Red
    cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)

    # Badge background
    badge_h = 32
    cv2.rectangle(img, (x1, max(0, y1 - badge_h)), (min(img.shape[1], x1 + 360), y1), color, -1)
    cv2.putText(
        img, label, (x1 + 8, max(22, y1 - 8)),
        cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA
    )
    cv2.imwrite(output_path, img)


def analyze_frame_pastels(img_path):
    """Detects presence of pastel colors in image using HSV color space."""
    img = cv2.imread(img_path)
    if img is None:
        return False, 0.0
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    # Pastels: High value (brightness > 170), light-to-medium saturation (10 <= S <= 100)
    pastel_mask = (v > 170) & (s >= 10) & (s <= 100)
    ratio = np.sum(pastel_mask) / (img.shape[0] * img.shape[1])
    return (ratio > 0.025), ratio


def analyze_frame_flag(img_path):
    """Checks for Indian flag tricolor or national flags in image."""
    img = cv2.imread(img_path)
    if img is None:
        return False
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    # Saffron range: H 10-25, S > 100, V > 140
    saffron_mask = (hsv[:,:,0] >= 10) & (hsv[:,:,0] <= 25) & (hsv[:,:,1] > 100) & (hsv[:,:,2] > 140)
    # Green range: H 35-85, S > 70, V > 60
    green_mask = (hsv[:,:,0] >= 35) & (hsv[:,:,0] <= 85) & (hsv[:,:,1] > 70) & (hsv[:,:,2] > 60)
    # White range: S < 30, V > 200
    white_mask = (hsv[:,:,1] < 30) & (hsv[:,:,2] > 200)

    total_pixels = img.shape[0] * img.shape[1]
    has_saffron = (np.sum(saffron_mask) / total_pixels) > 0.012
    has_green = (np.sum(green_mask) / total_pixels) > 0.012
    has_white = (np.sum(white_mask) / total_pixels) > 0.04
    return bool(has_saffron and has_green and has_white)


