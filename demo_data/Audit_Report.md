# Video Ad-Code and Storyboarding Compliance Audit Report

**Video Title:** NRI_online_english_5th_draft_without_music.mp4  
**Filename:** `NRI_online_english_5th_draft_without_music.mp4`  
**Google Drive Source:** [Google Drive Link](https://drive.google.com/file/d/1lH4sN9TsiSUDGCN5ey4TvWnnujAUj_RV/view)  
**Video Specifications:** 3840x2160 (16:9), 25.00 FPS  
**Duration:** 9m 36s (576.52s, 14,413 frames)  
**Audit Date:** December 2026  

---

## Executive Summary

**Final Audit Verdict:** **REVISION REQUIRED BEFORE PUBLISHING**

| Audit Area | Compliance Status |
| :--- | :--- |
| **NSE Regulatory Code (Circular 55482)** | **FAIL (Revisions Required)** |
| **Zerodha Visual & Storyboarding Standards** | **FAIL (Revisions Required)** |
| **Pacing & Visual Engagement** | **PASS** |
| **Logo & Brand Palette** | **PASS** |

---

## Findings Breakdown

### [FAIL] Extra Sentence in Spoken Warning (NSE Regulatory (Circular 55482))
- **Timestamp:** 09:10 - 09:36
- **Severity:** Critical
- **Issue:** Voiceover states 'Investments in securities market are subject to market risks, read all the related documents carefully before investing. Brokerage will not exceed SEBI prescribed limits.' Appending any extra sentence violates Clause 4.2 of NSE Circular 55482.
- **Action Required:** Mute or cut audio immediately after 'before investing.' Delete 'Brokerage will not exceed SEBI prescribed limits'.

### [FAIL] On-Screen Disclaimer Duration Less Than 5 Seconds (NSE Regulatory (Circular 55482))
- **Timestamp:** 09:26 - 09:32
- **Severity:** Critical
- **Issue:** Typewriter reveal animation delays full readability until ~2.5 seconds before the card cuts away. Exchange guidelines require the full 17-word disclaimer to be statically legible for at least 5 continuous seconds.
- **Action Required:** Remove or speed up the typewriter animation so the complete text is visible for at least 5 continuous seconds.

### [FAIL] SEBI Registration Number Missing in Mid-Video Footer (NSE Regulatory & Zerodha Standard)
- **Timestamp:** 00:05 - Outro
- **Severity:** Major
- **Issue:** Opening 4 seconds show full registration details (INZ000031633 / IN-DP-431-2019), but SEBI registration drops out from mid-video lower thirds.
- **Action Required:** Ensure Zerodha Broking Ltd. and SEBI registration number (INZ000031633) remain visible across slide lower thirds.

### [FAIL] American English Spelling on Screen (Zerodha Typography Standard)
- **Timestamp:** 05:00
- **Severity:** Major
- **Issue:** Graphic card uses American English spellings: 'Document notarization may not be required' and 'Authorized notary'. Zerodha strictly uses British English.
- **Action Required:** Change 'notarization' to 'notarisation' and 'Authorized' to 'Authorised'.

### [FAIL] Lowercase Brand Name 'zerodha' (Zerodha Brand Standard)
- **Timestamp:** 00:30
- **Severity:** Minor
- **Issue:** Lower-third presenter badge displays 'at zerodha' with lowercase 'z'. Company name must always be capitalised as 'Zerodha'.
- **Action Required:** Change 'at zerodha' to 'at Zerodha'.

### [FAIL] Low Contrast on Securities Example Disclaimer (Zerodha Accessibility & Contrast Standard)
- **Timestamp:** 02:00 - 02:35
- **Severity:** Major
- **Issue:** Disclaimer overlay 'The securities are quoted as an example and not as a recommendation' is placed as dark text over dark drop shadow with contrast under 1.5:1 (failing WCAG 4.5:1).
- **Action Required:** Add a semi-transparent light pill background or use pure white font (#FFFFFF) with subtle drop shadow.

### [FAIL] Acronym and Title Casing Inconsistencies (Zerodha Typography Standard)
- **Timestamp:** 02:00 & 06:00
- **Severity:** Minor
- **Issue:** Header at 02:00 displays 'NON-PIS' in all-caps (should be 'Non-PIS'). Breadcrumb at 06:00 displays 'Fatca' in title case (should be all-caps 'FATCA').
- **Action Required:** Change 'NON-PIS' to 'Non-PIS', and change 'Fatca' to 'FATCA'.

---

## Storyboarding and Visual Polish Highlights
- Adaptive Zerodha Logo: Correctly switches between White on dark presenter frames and Zerodha Blue (#387ED1) on light graphic backgrounds.
- Color Neutrality: Visuals adhere to neutral pastels without artificial green vs red competition.
- Storyboarding Pacing: Visual transitions, account type comparisons, and verification step diagrams are clear and well-timed.
- Zero Prohibited Superlatives: No forbidden claims ('guaranteed returns', 'risk-free', 'safest') were detected in spoken audio.

---

## Video Editor Action Checklist
1. Outro Voiceover: Mute/cut 'Brokerage will not exceed SEBI prescribed limits.' Audio must end strictly on 'before investing.'
2. Outro Card: Keep full 17-word disclaimer static on screen for at least 5 continuous seconds without slow typewriter reveal.
3. Footer Bar: Keep Zerodha Broking Ltd. and SEBI registration number (INZ000031633) visible across slide footers.
4. Spelling (05:00): Change 'notarization' to 'notarisation' and 'Authorized' to 'Authorised'.
5. Branding (00:30): Change 'at zerodha' to 'at Zerodha'.
6. Contrast (02:00): Add a light background pill or pure white text for 'The securities are quoted as an example and not as a recommendation.'
7. Casing: Change 'NON-PIS' to 'Non-PIS' (02:00) and 'Fatca' to 'FATCA' (06:00).
