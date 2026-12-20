import io

import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


@pytest.fixture
def auth_client():
    user = User.objects.create_user(username="tester", password="pass12345")
    client = APIClient()
    client.force_authenticate(user=user)
    return client


def make_csv(content):
    f = io.BytesIO(content.encode())
    f.name = "sales.csv"
    return f


def test_upload_valid_csv(auth_client):
    csv = make_csv(
        "date,region,product,quantity,amount,currency\n"
        "2026-01-05,north,Laptop,2,1200,USD\n"
    )
    res = auth_client.post("/api/upload/", {"file": csv}, format="multipart")
    assert res.status_code == 201
    assert res.data["rows"] == 1


def test_upload_rejects_non_csv(auth_client):
    f = io.BytesIO(b"hello")
    f.name = "notes.txt"
    res = auth_client.post("/api/upload/", {"file": f}, format="multipart")
    assert res.status_code == 400


def test_upload_missing_columns(auth_client):
    csv = make_csv("date,region\n2026-01-05,north\n")
    res = auth_client.post("/api/upload/", {"file": csv}, format="multipart")
    assert res.status_code == 400
    assert "Missing columns" in res.data["error"]


def test_summary_returns_total(auth_client):
    csv = make_csv(
        "date,region,product,quantity,amount,currency\n"
        "2026-01-05,north,Laptop,2,100,USD\n"
        "2026-01-06,south,Phone,1,200,USD\n"
    )
    auth_client.post("/api/upload/", {"file": csv}, format="multipart")
    res = auth_client.get("/api/analysis/summary/")
    assert res.data["total_sales"] == 300
    assert res.data["total_orders"] == 2


def test_requires_auth():
    res = APIClient().get("/api/analysis/summary/")
    assert res.status_code == 401
