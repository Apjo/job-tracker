import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_root_happy_path(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_list_companies_happy_path(client):
    create_response = client.post(
        "/companies/",
        json={"name": "Example Inc", "website": "https://example.com"},
    )

    assert create_response.status_code == 200
    company = create_response.json()
    assert company == {
        "id": company["id"],
        "name": "Example Inc",
        "website": "https://example.com",
    }

    list_response = client.get("/companies/")

    assert list_response.status_code == 200
    assert list_response.json() == [company]


def test_create_application_happy_path(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()

    response = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "status": "APPLIED",
            "applied_date": "2026-12-01",
            "notes": "Prepare for interview",
            "company_id": company["id"],
        },
    )

    assert response.status_code == 200
    application = response.json()
    assert application["role"] == "Backend Engineer"
    assert application["status"] == "APPLIED"
    assert application["company_id"] == company["id"]
    assert application["company"]["name"] == "Example Inc"


def test_get_application_happy_path(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    response = client.get(f"/applications/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]
    assert response.json()["status"] == "APPLIED"


def test_patch_application_happy_path(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    response = client.patch(
        f"/applications/{created['id']}",
        json={"role": "Senior Backend Engineer", "status": "PHONE_SCREEN"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "Senior Backend Engineer"
    assert response.json()["status"] == "PHONE_SCREEN"
    assert response.json()["applied_date"] == "2026-12-01"


def test_delete_application_happy_path(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    response = client.delete(f"/applications/{created['id']}")

    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert client.get(f"/applications/{created['id']}").status_code == 404


def test_stats_happy_path_empty_database(client):
    response = client.get("/stats/")

    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "by_status": {},
        "most_recent_activity": None,
        "activity_type": None,
        "activity_date": None,
        "recent_activity": [],
    }


def test_create_application_validation_error(client):
    response = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "status": "NOT_A_STATUS",
            "applied_date": "2026-12-01",
            "company_id": 1,
        },
    )

    assert response.status_code == 422
    assert "detail" in response.json()


def test_create_company_missing_required_field_error(client):
    response = client.post("/companies/", json={"website": "https://example.com"})

    assert response.status_code == 422
    assert "detail" in response.json()


def test_get_application_not_found_error(client):
    response = client.get("/applications/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Application not found"}


def test_patch_application_not_found_error(client):
    response = client.patch("/applications/999", json={"status": "OFFER"})

    assert response.status_code == 404
    assert response.json() == {"detail": "Application not found"}


def test_delete_application_not_found_error(client):
    response = client.delete("/applications/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Application not found"}


def test_application_id_validation_error(client):
    response = client.get("/applications/not-an-integer")

    assert response.status_code == 422
    assert "detail" in response.json()


def test_applications_desc_should_return_newest_applied_date_first(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()

    older = client.post(
        "/applications/",
        json={
            "role": "Older application",
            "applied_date": "2026-01-01",
            "company_id": company["id"],
        },
    ).json()
    newer = client.post(
        "/applications/",
        json={
            "role": "Newer application",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    response = client.get("/applications/?sort_by=applied_date&direction=desc")

    assert response.status_code == 200
    applications = response.json()
    assert applications[0]["id"] == newer["id"], (
        f"Expected newest application {newer['id']} first, but got "
        f"{applications[0]['id']} ({applications[0]['role']}). "
        f"Oldest ID was {older['id']}."
    )


def test_archived_application_is_hidden_and_can_be_restored(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    assert created["archived"] is False

    archived = client.patch(
        f"/applications/{created['id']}", json={"archived": True}
    )
    assert archived.status_code == 200
    assert archived.json()["archived"] is True
    assert client.get("/applications/").json() == []

    included = client.get("/applications/?include_archived=true")
    assert [item["id"] for item in included.json()] == [created["id"]]

    unarchived = client.patch(
        f"/applications/{created['id']}", json={"archived": False}
    )
    assert unarchived.status_code == 200
    assert unarchived.json()["archived"] is False
    assert [item["id"] for item in client.get("/applications/").json()] == [
        created["id"]
    ]


def test_archived_applications_are_included_in_stats(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Backend Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()
    archived_response = client.patch(
        f"/applications/{created['id']}", json={"archived": True}
    )
    assert archived_response.json()["archived"] is True

    stats = client.get("/stats/").json()

    assert stats["total"] == 1
    assert stats["by_status"] == {"APPLIED": 1}


def test_dashboard_most_recent_activity_includes_archived_applications(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Archived Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    archived = client.patch(
        f"/applications/{created['id']}", json={"archived": True}
    )
    assert archived.status_code == 200

    stats = client.get("/stats/").json()

    assert stats["most_recent_activity"] is not None
    assert stats["most_recent_activity"]["id"] == created["id"]


def test_dashboard_most_recent_activity_reports_archive_type(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    created = client.post(
        "/applications/",
        json={
            "role": "Archived Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()

    client.patch(f"/applications/{created['id']}", json={"archived": True})
    stats = client.get("/stats/").json()

    assert stats["most_recent_activity"] is not None
    assert stats["most_recent_activity"]["id"] == created["id"]
    assert stats["activity_type"] == "ARCHIVED"
    assert stats["activity_date"] is not None


def test_dashboard_recent_activity_feed_is_sorted_newest_first(client):
    company = client.post("/companies/", json={"name": "Example Inc"}).json()
    first = client.post(
        "/applications/",
        json={
            "role": "First Engineer",
            "applied_date": "2026-12-01",
            "company_id": company["id"],
        },
    ).json()
    second = client.post(
        "/applications/",
        json={
            "role": "Second Engineer",
            "applied_date": "2026-12-02",
            "company_id": company["id"],
        },
    ).json()

    client.patch(f"/applications/{first['id']}", json={"archived": True})

    stats = client.get("/stats/").json()

    assert [item["activity_type"] for item in stats["recent_activity"][:2]] == [
        "ARCHIVED",
        "CREATED",
    ]
    assert stats["recent_activity"][0]["application"]["id"] == first["id"]
    assert stats["recent_activity"][1]["application"]["id"] == second["id"]
