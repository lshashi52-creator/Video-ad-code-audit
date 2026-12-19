# Deploying Video Ad-Code Audit App on Streamlit Community Cloud

Follow these step-by-step instructions to deploy your Video Ad-Code & Storyboarding Compliance Engine to Streamlit Community Cloud for 24/7 global access, with a permanent URL like `https://video-ad-code-audit.streamlit.app`.

---

### Step 1: Create a GitHub Repository

1. Open your browser and go to [github.com/new](https://github.com/new).
2. Set the repository name: `video-ad-code-audit` (or `zerodha-video-compliance-audit`).
3. Set visibility to **Public** (required for free Streamlit Community Cloud tier) or **Private** (if your Streamlit account is connected with private repo access).
4. Do NOT check "Add a README file" or ".gitignore" (we have already created them).
5. Click **Create repository**.

---

### Step 2: Push Your Local Repository to GitHub

In your terminal, navigate to the project directory and push the branch:

```bash
cd /home/shashidhara.l/projects/video-ad-code-audit
git remote add origin git@github.com:lshashi52-creator/video-ad-code-audit.git
git push -u origin main
```

*(Note: If you use HTTPS instead of SSH, use `https://github.com/lshashi52-creator/video-ad-code-audit.git`)*

---

### Step 3: Deploy to Streamlit Community Cloud (Free & 24/7)

1. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with your GitHub account (`lshashi52-creator`).
2. Click **Create app** (or **New app**).
3. Fill in the deployment fields:
   - **Repository:** `lshashi52-creator/video-ad-code-audit`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Under **Advanced settings** (optional):
   - Python version: `3.10` or `3.11`
   - Custom App URL: enter your preferred subdomain, for example `zerodha-video-ad-code-audit` (produces `https://zerodha-video-ad-code-audit.streamlit.app`).
5. Click **Deploy!**

---

### Step 4: What You Get 24/7

- **Permanent Web URL:** Always accessible to you and your team on any device (laptop, phone, tablet) without local servers or port forwarding.
- **Interactive Video Q&A Assistant:** Real-time answers to queries about on-screen graphics, statutory disclaimers, timestamps, and country emblems with visual frame evidence.
- **Full Compliance Audit:** Instant checks against NSE Circular 55482 and Zerodha 13-Point Visual/Storyboarding Standards.
- **Pre-Audited Demo Mode:** Reviewers can immediately explore the NRI Account Opening 5th Draft audit findings and timeline without waiting for large video downloads.
