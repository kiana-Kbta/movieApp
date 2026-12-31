def test_home_page_works(client):
    response = client.get("/")
    assert response.status_code == 200


def test_watchlist_needs_login(client):
    response = client.get("/watchlist")
    assert response.status_code == 401
