from copy import deepcopy

from jobfeed.feed import available_cities, normalize_city, min_years, is_fresher, is_internship, dedupe, fresher_feed, search

def test_city_aliases_ignore_case():
    assert normalize_city("bangalore") == "Bengaluru"
    assert normalize_city("Bangalore") == "Bengaluru"
    assert normalize_city("PUNE") == "Pune"

def test_min_years_takes_the_lowest_number():
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1
    assert min_years("5+ years") == 5

def test_dedupe_ignores_case_and_tracking_params():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme Labs", "title": "DATA ANALYST", "city": "pune", "url": "https://x/1?utm_source=feed"}
    assert len(dedupe([a, b])) == 1


def test_experience_formats_and_invalid_values():
    assert [min_years(s) for s in ("Fresher", "Internship", "0-2 yrs", "1-3 years",
                                   "5+ years", "2+ years", "0 to 1 year")] == [0, 0, 0, 1, 5, 2, 0]
    assert min_years("  FRESHERS WELCOME  ") == 0
    assert min_years("experience not specified") is None
    assert min_years("level 3 opportunity") is None
    assert min_years(4) is None
    assert min_years(None) is None


def test_city_normalization_trims_whitespace_and_preserves_other_names():
    assert normalize_city("  BENGALORE ") == "Bengaluru"
    assert normalize_city("  nEw   york ") == "New York"
    assert normalize_city("  PUNE  ") == "Pune"


def test_dedupe_ignores_extra_whitespace_and_preserves_first():
    first = {"company": " Acme  Labs ", "title": "Data Analyst", "city": "Pune", "tag": 1}
    later = {"company": "acme labs", "title": " DATA   ANALYST ", "city": " PUNE ", "tag": 2}
    assert dedupe([first, later]) == [first]
    assert dedupe([None, {}, {"company": "A", "title": "B"}]) == []


def test_fresher_eligibility_and_input_immutability():
    jobs = [
        {"company": "A", "title": "Zero", "city": "pune", "experience": "0-2 yrs"},
        {"company": "B", "title": "One", "city": "Delhi", "experience": "1-3 years"},
        {"company": "C", "title": "Senior", "city": "Pune", "experience": "2+ years"},
        {"company": "D", "title": "Intern", "city": "BANGALORE", "experience": "Internship"},
        {"company": "E", "title": "Unknown", "city": "Pune", "experience": "TBD"},
    ]
    original = deepcopy(jobs)
    result = fresher_feed(jobs)
    assert [job["title"] for job in result] == ["Zero", "One", "Intern"]
    assert result[2]["city"] == "Bengaluru"
    assert jobs == original


def test_empty_and_malformed_jobs_are_safe():
    assert dedupe([]) == []
    assert fresher_feed([None, {}, {"company": "A", "title": "B", "city": "Pune"}]) == []


def test_search_filters_normalized_city_and_role_and_sorts_newest_first():
    jobs = [
        {"company": "A", "title": "Data Analyst", "city": "pune", "experience": "Fresher", "posted_on": "2026-01-01"},
        {"company": "B", "title": "Senior Data Analyst", "city": "PUNE", "experience": "3+ years", "posted_on": "2026-03-01"},
        {"company": "C", "title": "Data Engineer", "city": "Pune", "experience": "Internship", "posted_on": "2026-02-01"},
        {"company": "D", "title": "Data Analyst", "city": "Delhi", "experience": "Fresher", "posted_on": "2026-04-01"},
    ]
    default_results = search(jobs, city="  PUNE ", role_contains="ANALYST")
    assert [job["company"] for job in default_results] == ["A"]
    all_results = search(jobs, city="pune", role_contains="analyst", fresher_only=False)
    assert [job["company"] for job in all_results] == ["B", "A"]


def test_internship_eligibility_uses_source_fields():
    assert is_internship({"title": "Software Engineer", "experience": "Internship"})
    assert is_internship({"title": "Design Intern", "experience": "0-1 years"})
    assert not is_internship({"title": "Data Analyst", "experience": "Fresher"})


def test_available_cities_are_normalized_and_unique():
    assert available_cities([
        {"city": "bangalore"}, {"city": "Bengaluru"}, {"city": "PUNE"}, {}, None,
    ]) == ["Bengaluru", "Pune"]
