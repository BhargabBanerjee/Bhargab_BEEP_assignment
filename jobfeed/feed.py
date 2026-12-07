"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from datetime import date, datetime, timezone


CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "bengalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if not isinstance(city, str):
        return city
    c = " ".join(city.split())
    if not c:
        return c
    return CITY_ALIASES.get(c.casefold(), c.title())


def available_cities(jobs):
    """Return unique, normalized city options present in the supplied jobs."""
    return sorted(
        {normalize_city(job.get("city")) for job in jobs
         if isinstance(job, dict) and isinstance(job.get("city"), str) and job["city"].strip()},
        key=str.casefold,
    )


def min_years(experience):
    """Return the minimum stated years of experience, or None if ambiguous."""
    if not isinstance(experience, str) or not experience.strip():
        return None
    e = " ".join(experience.casefold().split())
    if re.search(r"\b(?:freshers?|entry[ -]level)\b|\bintern(?:ship)?\b", e):
        # An explicit numeric requirement takes precedence over a role label.
        if not re.search(r"\d\s*(?:\+|[-–—]|to\b)|\d+\s*(?:years?|yrs?)\b", e):
            return 0

    # Parse explicit ranges first; the lower endpoint is the acceptable minimum.
    range_match = re.search(r"(?<!\d)(\d+)\s*(?:[-–—]|\bto\b)\s*(\d+)\s*(?:years?|yrs?)?\b", e)
    if range_match:
        low, high = map(int, range_match.groups())
        return low if low <= high else None

    plus_match = re.search(r"(?<!\d)(\d+)\s*\+\s*(?:years?|yrs?)?\b", e)
    if plus_match:
        return int(plus_match.group(1))

    # Avoid treating unrelated numbers (for example, a job ID) as experience.
    years_match = re.search(r"(?<!\d)(\d+)\s*(?:years?|yrs?)\b", e)
    if years_match:
        return int(years_match.group(1))
    if re.search(r"\b(?:freshers?|entry[ -]level)\b|\bintern(?:ship)?\b", e):
        return 0
    return None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not isinstance(job, dict):
        return False
    years = min_years(job.get("experience"))
    return years is not None and years <= 1


def is_internship(job):
    """Identify internships from the source experience or title fields."""
    if not isinstance(job, dict):
        return False
    experience = _clean_text(job.get("experience")) or ""
    title = _clean_text(job.get("title")) or ""
    return "intern" in experience or "intern" in title


def _clean_text(value):
    return " ".join(value.split()).casefold() if isinstance(value, str) else None


def dedupe(jobs):
    """Keep the first valid post for each normalized company/title/city tuple."""
    seen, out = set(), []
    for job in jobs:
        if not isinstance(job, dict):
            continue
        company = _clean_text(job.get("company"))
        title = _clean_text(job.get("title"))
        city = _clean_text(normalize_city(job.get("city")))
        if not company or not title or not city:
            continue
        key = (company, title, city)
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def fresher_feed(jobs):
    """Return deduplicated fresher jobs with normalized cities, without mutation."""
    eligible = [job for job in jobs if is_fresher(job)]
    return [dict(job, city=normalize_city(job.get("city"))) for job in dedupe(eligible)]


def _posted_on_key(job):
    """Sort valid ISO dates newest first and leave missing/invalid dates last."""
    value = job.get("posted_on")
    if not isinstance(value, str):
        return (False, datetime.min.replace(tzinfo=timezone.utc))
    try:
        try:
            posted = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            posted = datetime.combine(date.fromisoformat(value), datetime.min.time())
        if posted.tzinfo is None:
            posted = posted.replace(tzinfo=timezone.utc)
        return (True, posted.astimezone(timezone.utc))
    except ValueError:
        return (False, datetime.min.replace(tzinfo=timezone.utc))


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title, optionally limit to freshers, newest first."""
    wanted_city = normalize_city(city).casefold() if isinstance(city, str) and city.strip() else None
    role = _clean_text(role_contains) if isinstance(role_contains, str) and role_contains.strip() else None

    matches = []
    for job in jobs:
        if not isinstance(job, dict):
            continue
        if fresher_only and not is_fresher(job):
            continue
        if wanted_city is not None and _clean_text(normalize_city(job.get("city"))) != wanted_city:
            continue
        if role is not None and role not in (_clean_text(job.get("title")) or ""):
            continue
        matches.append(job)

    normalized = [dict(job, city=normalize_city(job.get("city"))) for job in dedupe(matches)]
    return sorted(normalized, key=_posted_on_key, reverse=True)
