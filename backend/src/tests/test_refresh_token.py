from fastapi import Request, Response

from fastapi.testclient import TestClient
from app.api.routes.login import router
import pytest




def register_and_login(client: TestClient, email: str = "test@example.com", password: str = "testpassword") :
    client.post("/api/v1/auth/create-user", json={"email": email, "password": password})
    response = client.post("/api/v1/login/access-token", data={"username": email, "password": password})


    return response 


def test_login_set_refresh_cookie(client: TestClient):
    r = register_and_login(client)
    assert r.status_code == 200
    assert "access_token" in r.json()
    assert r.cookies.get("refresh_token") is not None

def test_refresh_rotates_token(client: TestClient):
   login_res = register_and_login(client)
   old_token = login_res.cookies.get("refresh_token")
   refresh_res = client.post("/api/v1/login/refresh")
   assert refresh_res.status_code == 200
   assert "access_token" in refresh_res.json()
   new_token = refresh_res.cookies.get("refresh_token")
   assert new_token is not None
   assert new_token != old_token

def test_refresh_reuse_detection_revokes_family(client: TestClient):
    login_res = register_and_login(client)
    token_1 = login_res.cookies.get("refresh_token")
    r1 = client.post("/api/v1/login/refresh")
    token_2 = r1.cookies.get("refresh_token")
    assert r1.status_code == 200
    assert token_1 is not None
    assert token_2 is not None
    client.cookies.set("refresh_token", token_1)
    assert client.post("/api/v1/login/refresh").status_code == 401
    client.cookies.set("refresh_token", token_2)
    assert client.post("/api/v1/login/refresh").status_code == 401

def test_logout_revokes_refresh_token(client: TestClient):
    login_res = register_and_login(client)
    refresh_token = login_res.cookies.get("refresh_token")
    client.cookies.set("refresh_token", refresh_token)
    logout_res = client.post("/api/v1/auth/logout")
    assert logout_res.status_code == 200
    assert logout_res.cookies.get("refresh_token") is None
    assert client.post("/api/v1/login/refresh").status_code == 401