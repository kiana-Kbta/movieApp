import pytest


@pytest.fixture(autouse=True)
def no_poster_search(monkeypatch):
    monkeypatch.setattr("main.get_poster_url", lambda title: None)


def create_user(client, name):
    email = f"{name}@example.com"
    user = client.post("/register", json={
        "username": name, "email": email, "password": "secret123",
    }).json()
    token = client.post("/login", data={
        "username": email, "password": "secret123",
    }).json()["access_token"]
    return user["id"], {"Authorization": f"Bearer {token}"}


def add_show(client, headers, score):
    return client.post("/series", headers=headers, json={
        "title": "Dark",
        "score": score,
        "finished": False,
        "lastSeasonWatched": 1,
        "lastEpisodeWatched": 2,
        "comment": "",
    })


def test_private_watchlist_is_hidden(client):
    alice_id, alice = create_user(client, "alice")
    _, bob = create_user(client, "bob")
    add_show(client, alice, score=9)

    response = client.get(f"/users/{alice_id}/watchlist", headers=bob)
    assert response.status_code == 404


def test_public_watchlist_is_visible(client):
    alice_id, alice = create_user(client, "alice")
    _, bob = create_user(client, "bob")
    add_show(client, alice, score=9)
    client.patch("/profile", headers=alice, json={"isPublic": True})

    response = client.get(f"/users/{alice_id}/watchlist", headers=bob)
    assert response.status_code == 200
    assert response.json()[0]["seriesName"] == "Dark"


def test_user_cannot_change_another_users_watchlist(client):
    _, alice = create_user(client, "alice")
    _, bob = create_user(client, "bob")
    add_show(client, alice, score=9)

    # Bob saves the same show with another score, then deletes it
    add_show(client, bob, score=2)
    series_id = client.get("/watchlist", headers=bob).json()[0]["seriesId"]
    response = client.delete(f"/watchlist/{series_id}", headers=bob)
    assert response.status_code == 200

    # Alice's show is still there, with her own score
    shows = client.get("/watchlist", headers=alice).json()
    assert len(shows) == 1
    assert shows[0]["seriesScore"] == 9
