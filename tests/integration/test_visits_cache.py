def test_second_request_uses_cache(app_client):
    first = app_client.get("/visits")
    assert first.json()["source"] == "db"
    cache = app_client.app.state.cache
    assert 0 < cache.ttl("visits_count") <= 10

    response = app_client.get("/visits")
    assert response.status_code == 200
    assert response.json() == {"count": first.json()["count"], "source": "cache"}

    cache.delete("visits_count")
    assert app_client.get("/visits").json() == {"count": 2, "source": "db", "lastId": 2}
