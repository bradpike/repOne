from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_project_flow_generate_prototype_and_tweak_loop() -> None:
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

    client.post(
        f"/projects/{project_id}/inputs",
        json={"input_type": "image", "content": "front-angle.jpg"},
    )
    client.post(
        f"/projects/{project_id}/inputs",
        json={"input_type": "dimensions", "content": "overall width is 21.4mm"},
    )
    client.post(
        f"/projects/{project_id}/interview",
        json={
            "where_it_goes": "Top dishwasher rack",
            "what_it_does": "Locks rack wheel axle in place",
            "critical_surfaces": "Clip channel and axle hole",
        },
    )

    preview_res = client.get(f"/projects/{project_id}/preview")
    assert preview_res.status_code == 200
    assert preview_res.json()["confidence"] in {"medium", "high"}

    gen_res = client.post(f"/projects/{project_id}/generate", json={"quality": "prototype"})
    assert gen_res.status_code == 200
    payload = gen_res.json()

    assert payload["quality"] == "prototype"
    assert payload["version"] == 1
    assert len(payload["artifacts"]) == 2
    assert {item["file_format"] for item in payload["artifacts"]} == {"stl", "3mf"}
    assert "PLA" in payload["material_recommendation"]

    tweak_res = client.post(
        f"/projects/{project_id}/tweak",
        json={
            "previous_version": 1,
            "fit_assessment": "too_tight",
            "user_notes": "Needs force to snap in",
        },
    )
    assert tweak_res.status_code == 200
    tweak_payload = tweak_res.json()
    assert tweak_payload["next_version"] == 2
    assert tweak_payload["recommended_quality"] == "prototype"
    assert tweak_payload["suggestions"][0]["parameter"] == "clearance_offset"


def test_tweak_requires_generation_first() -> None:
    create_res = client.post(
        "/projects",
        json={"name": "Spacer", "description": "Simple spacer"},
    )
    project_id = create_res.json()["id"]

    tweak_res = client.post(
        f"/projects/{project_id}/tweak",
        json={"previous_version": 1, "fit_assessment": "too_loose", "user_notes": "Wobbly"},
    )
    assert tweak_res.status_code == 400
    assert "Generate a model before requesting tweaks" in tweak_res.json()["detail"]
