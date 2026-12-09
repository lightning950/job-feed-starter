from app import app


client = app.test_client()


def test_jobs_city_and_role_filter():
    res = client.get("/jobs?city=Pune&q=analyst")
    assert res.status_code == 200
    data = res.get_json()
    assert isinstance(data, list)
    assert len(data) == 1


def test_jobs_default_fresher_count():
    res = client.get("/jobs")
    assert res.status_code == 200
    assert len(res.get_json()) == 164


def test_jobs_fresher_only_false():
    res = client.get("/jobs?fresher_only=false")
    assert res.status_code == 200
    assert len(res.get_json()) == 231


def test_jobs_city_alias_same_length():
    a = client.get("/jobs?city=bangalore").get_json()
    b = client.get("/jobs?city=Bengaluru").get_json()
    assert len(a) == len(b) == 23


def test_jobs_unknown_city_returns_empty():
    res = client.get("/jobs?city=Nowhere")
    assert res.status_code == 200
    assert res.get_json() == []


def test_jobs_sorted_newest_first():
    data = client.get("/jobs").get_json()
    dates = [j.get("posted_on") or "" for j in data]
    assert dates == sorted(dates, reverse=True)


def test_root_usage_hint():
    res = client.get("/")
    assert res.status_code == 200
    assert "usage" in res.get_json()


def test_not_found_returns_404():
    res = client.get("/doesnotexist")
    assert res.status_code == 404


def test_cors_header_present():
    res = client.get("/jobs")
    assert res.headers.get("Access-Control-Allow-Origin") == "*"
