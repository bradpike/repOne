from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_project_flow_generate_prototype() -> None:
    create_res = client.post(
        "/projects",
        json={
            "name": "Missing Dishwasher Clip",
            "description": "Need a replacement rack clip",
            "target_printer": "Bambu Lab P1S",
        },
    )
    assert create_res.status_code == 200
    project_id = create_res.json()["id"]

    img_res = client.post(
        f"/projects/{project_id}/inputs",
        json={"input_type": "image", "content": "front-angle.jpg"},
    )
    assert img_res.status_code == 200

    dim_res = client.post(
        f"/projects/{project_id}/inputs",
        json={"input_type": "dimensions", "content": "overall width is 21.4mm"},
    )
    assert dim_res.status_code == 200

    interview_res = client.post(
        f"/projects/{project_id}/interview",
        json={
            "where_it_goes": "Top dishwasher rack",
            "what_it_does": "Locks rack wheel axle in place",
            "critical_surfaces": "Clip channel and axle hole",
        },
    )
    assert interview_res.status_code == 200

    preview_res = client.get(f"/projects/{project_id}/preview")
    assert preview_res.status_code == 200
    assert preview_res.json()["confidence"] in {"medium", "high"}

    gen_res = client.post(f"/projects/{project_id}/generate", json={"quality": "prototype"})
    assert gen_res.status_code == 200
    payload = gen_res.json()

    assert payload["quality"] == "prototype"
    assert len(payload["artifacts"]) == 2
    assert {item["file_format"] for item in payload["artifacts"]} == {"stl", "3mf"}
    assert "PLA" in payload["material_recommendation"]
