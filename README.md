# Zerodha Video Ad-Code & Storyboarding Compliance Engine

An automated compliance auditing web tool and interactive video Q&A assistant built with Python and Streamlit. Validates video drafts against:
1. **NSE Stock Broker Advertising Code (Circular 55482)**
2. **Zerodha 13-Point Storyboarding and Visual Guidelines**

---

## Features

- **Automated Compliance Checks:**
  - Mandatory SEBI registration details and registered office address
  - Prohibited superlative words ('guaranteed', 'risk-free', 'best platform', etc.)
  - Statutory 17-word spoken and on-screen risk disclaimers
  - Contrast ratio verification (WCAG 4.5:1 / 80% contrast threshold)
  - Minimum 5-second hold duration on full disclaimer cards
  - British English vs American English spelling validation
  - Brand name capitalization ('Zerodha', 'Kite', 'Coin', 'Console')
- **Interactive Video Q&A Assistant:**
  - Ask questions about any on-screen text, lower-thirds, or badges (e.g. *"Are the words 'Available 24X7' shown on screen?"*).
  - Flags and national emblem detection (e.g. *"Have we used any Indian or country flags?"*).
  - Pastel color palette and background slide detection.
  - Timestamp queries (e.g. *"What is on screen at 07:11?"*).
  - Frame preview with visual evidence.
- **Granular Timeline Index:**
  - 34 structured scene segments covering 00:00 to 09:36.
  - Searchable by spoken keywords or on-screen text.
- **One-Click Reports:**
  - Export executive audit report in Markdown (`.md`) and structured findings in JSON (`.json`).

---

## Running Locally

```bash
# Clone the repository
git clone https://github.com/lshashi52-creator/video-ad-code-audit.git
cd video-ad-code-audit

# Install requirements
pip install -r requirements.txt

# Launch the Streamlit application
streamlit run app.py
```

---

## Deployment

Refer to [DEPLOY_STREAMLIT.md](file:///home/shashidhara.l/projects/video-ad-code-audit/DEPLOY_STREAMLIT.md) for instructions on deploying to Streamlit Community Cloud.
