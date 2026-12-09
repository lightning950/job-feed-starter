from jobfeed.feed import load, search
from pathlib import Path

SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
    },
    {
        "id": "2",
        "title": "Backend Engineer",
        "company": "Orbit Retail",
        "city": "Pune",
        "experience": "3-5 years",
        "posted_on": "2026-11-20",
    },
    {
        "id": "3",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "Remote",
        "experience": "Fresher",
        "posted_on": "2026-11-25",
    },
    {
        "id": "4",
        "title": "Junior Analyst",
        "company": "Kite Finance",
        "city": "Bengaluru",
        "experience": "1-3 years",
        "posted_on": "2026-11-15",
    },
]


def test_search_no_filters():
    res = search(SAMPLE_JOBS)
    assert [j["id"] for j in res] == ["3", "4", "1"]


def test_search_city_alias_and_case():
    assert [j["id"] for j in search(SAMPLE_JOBS, city="bangalore")] == ["4", "1"]
    assert [j["id"] for j in search(SAMPLE_JOBS, city="Bengaluru")] == ["4", "1"]
    assert [j["id"] for j in search(SAMPLE_JOBS, city=" BENGALURU ")] == ["4", "1"]
    assert [j["id"] for j in search(SAMPLE_JOBS, city="remote")] == ["3"]


def test_search_blank_city():
    assert search(SAMPLE_JOBS, city=None) == search(SAMPLE_JOBS)
    assert search(SAMPLE_JOBS, city="") == search(SAMPLE_JOBS)
    assert search(SAMPLE_JOBS, city="   ") == search(SAMPLE_JOBS)


def test_search_role_substring_case_and_whitespace():
    res = search(SAMPLE_JOBS, role_contains="  ANALYST ")
    assert [j["id"] for j in res] == ["4", "1"]
    assert search(SAMPLE_JOBS, role_contains="   ") == search(SAMPLE_JOBS)


def test_search_no_match_returns_empty():
    assert search(SAMPLE_JOBS, city="Hyderabad") == []
    assert search(SAMPLE_JOBS, role_contains="DevOps") == []


def test_search_fresher_only_false_returns_more():
    fresher = search(SAMPLE_JOBS, fresher_only=True)
    all_jobs = search(SAMPLE_JOBS, fresher_only=False)
    assert len(all_jobs) > len(fresher)
    assert [j["id"] for j in all_jobs] == ["3", "2", "4", "1"]


def test_search_sorted_newest_first_and_stable_ties():
    jobs = [
        {"id": "a", "title": "Dev", "company": "C1", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-10"},
        {"id": "b", "title": "Dev", "company": "C2", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-20"},
        {"id": "c", "title": "Dev", "company": "C3", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-10"},
    ]
    res = search(jobs)
    assert [j["id"] for j in res] == ["b", "a", "c"]


def test_search_does_not_mutate_input():
    original = [dict(j) for j in SAMPLE_JOBS]
    res = search(original, fresher_only=False)
    res[0]["title"] = "Mutated"
    assert original == SAMPLE_JOBS


def test_search_empty_input_list():
    assert search([]) == []


def test_search_missing_posted_on_sorts_last():
    jobs = [
        {"id": "no_key", "title": "Dev", "company": "C1", "city": "Pune", "experience": "Fresher"},
        {"id": "empty", "title": "Dev", "company": "C2", "city": "Pune", "experience": "Fresher", "posted_on": ""},
        {"id": "dated", "title": "Dev", "company": "C3", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-01"},
    ]
    res = search(jobs)
    assert [j["id"] for j in res] == ["dated", "no_key", "empty"]


def test_search_real_dataset_sanity():
    d = load(Path(__file__).parent.parent / "data" / "jobs.json")
    assert len(search(d, "Pune", "analyst")) == 1
    assert len(search(d, "bangalore")) == 23
    assert len(search(d, "Bengaluru")) == 23
    assert len(search(d, fresher_only=False)) == 231
    assert len(search(d)) == 164


def test_min_years_word_boundary_and_numeric():
    from jobfeed.feed import min_years
    assert min_years("International (5+ years)") == 5
    assert min_years("Interns welcome") == 0
    assert min_years(0) == 0
    assert min_years("") is None


def test_missing_city_and_internal_whitespace():
    from jobfeed.feed import dedupe
    jobs = [
        {"id": "1", "title": "Data   Analyst", "company": "Acme  Labs", "experience": "Fresher", "posted_on": "2026-11-01"},
        {"id": "2", "title": "Data Analyst", "company": "Acme Labs", "city": "Navi  Mumbai", "experience": "Fresher", "posted_on": "2026-11-02"},
        {"id": "3", "title": "Data   Analyst", "company": "Acme  Labs", "city": "navi mumbai", "experience": "Fresher", "posted_on": "2026-11-03"},
    ]
    assert len(dedupe(jobs)) == 2
    res = search(jobs, city="Mumbai", role_contains="data   analyst")
    assert [j["id"] for j in res] == ["2"]
    assert search(jobs, city="")[1]["city"] == ""


def test_load_utf8_json(tmp_path):
    p = tmp_path / "utf8_jobs.json"
    p.write_text('[{"title": "Analyst — ₹10L"}]', encoding="utf-8")
    assert load(p) == [{"title": "Analyst — ₹10L"}]
