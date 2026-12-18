"""End-to-end FastAPI integration test: case -> upload -> image analysis -> PDF report."""

import io
from PIL import Image
from fastapi.testclient import TestClient

from app.main import app


def test_end_to_end_image_investigation():
    with TestClient(app) as client:
        # 1. Health check
        r_health = client.get("/health")
        assert r_health.status_code == 200

        # 2. Create case
        r_case = client.post(
            "/api/cases",
            json={"title": "Test Forensic Case", "investigator": "Pytest"},
        )
        assert r_case.status_code == 200
        case_id = r_case.json()["id"]

        # 3. Upload synthetic PNG
        img = Image.new("RGB", (128, 128), color=(120, 180, 220))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)

        r_up = client.post(
            "/api/evidence/upload",
            data={"case_id": case_id},
            files={"file": ("sample.png", buf.getvalue(), "image/png")},
        )
        assert r_up.status_code == 200
        ev_id = r_up.json()["id"]
        assert len(r_up.json()["sha256_hash"]) == 64

        # 4. Run image analysis
        r_ana = client.post(f"/api/analyze/image/{ev_id}")
        assert r_ana.status_code == 200
        job_data = r_ana.json()
        assert job_data["status"] in ("completed", "inconclusive"), f"Job failed: {job_data.get('error_message')}"
        assert len(job_data["model_runs"]) == 3

        # 5. Generate & download PDF report
        r_rep = client.post(f"/api/reports/{case_id}")
        assert r_rep.status_code == 200
        r_dl = client.get(f"/api/reports/{case_id}")
        assert r_dl.status_code == 200
        assert r_dl.headers["content-type"] == "application/pdf"
