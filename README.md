# DeepShield — Multimodal AI Digital Forensics & Deepfake Investigation Platform

**Investigate. Analyze. Verify. Preserve.**

DeepShield is a Python-based digital media forensics platform that preserves original evidence with SHA-256 integrity verification, extracts metadata and C2PA provenance indicators, runs multimodal forensic detectors (image, video, audio), fuses results via **Evidence-Aware Multimodal Fusion (EAMF)**, and generates reproducible PDF investigation reports.

## Quick Start

1. **Activate virtual environment & install dependencies**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Run the FastAPI backend**
   ```powershell
   uvicorn app.main:app --reload
   ```
   Interactive API docs: `http://127.0.0.1:8000/docs`

3. **Run the Streamlit Investigator Dashboard** (in a second terminal)
   ```powershell
   streamlit run app/frontend/dashboard.py
   ```

4. **Run the test suite**
   ```powershell
   pytest -v
   ```
