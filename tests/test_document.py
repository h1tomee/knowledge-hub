from app.core.config import settings


async def upload(client, headers, name="goy.txt", content=b"hello"):
    return await client.post(
        "/documents",
        files = {"file": (name, content, "application/octet-stream")},
        headers=headers,
    )


async def test_upload_success(client, auth_headers, upload_dir):
    response = await upload(client, auth_headers)

    assert response.status_code == 201
    data = response.json()
    assert data["filename"] == "goy.txt"
    assert data["status"] == "uploaded"

    saved = list(upload_dir.rglob("*.txt"))
    assert len(saved) == 1
    assert saved[0].read_bytes() == b"hello"


async def test_upload_without_token(client):
    response = await client.post(
        "/documents", files={"file": ("note.txt", b"hello", "text/plain")}
    )

    assert response.status_code == 401


async def test_upload_wrong_extension(client, auth_headers):
    response = await upload(client, auth_headers, name= "virus.exe")

    assert response.status_code == 400


async def test_upload_too_large(client, auth_headers, monkeypatch):
    monkeypatch.setattr(settings, "max_upload_mb", 0)

    response = await upload(client, auth_headers)

    assert response.status_code == 413


async def test_list_shows_only_own_documents(client, auth_headers, other_headers):
    await upload(client, auth_headers)

    own = await client.get("/documents", headers=auth_headers)
    foreign = await client.get("/documents", headers=other_headers)

    assert len(own.json()) == 1
    assert (foreign.json()) == []


async def test_download_own_document(client, auth_headers):
    document_id = (await upload(client, auth_headers)).json()["id"]

    response = await client.get(
        f"/documents/{document_id}/download", headers = auth_headers
    )

    assert response.status_code == 200
    assert response.content == b"hello"


async def test_download_foreign_document(client, auth_headers, other_headers):
    document_id = (await upload(client, auth_headers)).json()["id"]

    response = await client.get(
        f"/documents/{document_id}/download", headers = other_headers
    )

    assert response.status_code == 404


async def test_delete_foreign_document(client, auth_headers, other_headers):
    document_id = (await upload(client, auth_headers)).json()["id"]

    response = await client.delete(
        f"/documents/{document_id}", headers= other_headers
    )

    assert response.status_code == 404
    still_there = await client.get(
        f"/documents/{document_id}", headers= auth_headers
    )
    assert len(still_there.json()) == 1


async def test_delete_own_document(client, auth_headers, upload_dir):
    document_id = (await upload(client, auth_headers)).json()["id"]

    response = await client.delete(
        f"/documents/{document_id}", headers = auth_headers
    )

    assert response.status_code == 204
    nothing_there = await client.get(
        "/documents", headers=auth_headers
    )
    assert nothing_there.json() == []
    assert list(upload_dir.rglob("*.txt")) == []