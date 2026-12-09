"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    if not city:
        return ""
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None or experience == "":
        return None
    if isinstance(experience, (int, float)):
        return int(experience)
    e = str(experience).lower()
    if re.search(r"\b(fresher|freshers|intern|interns|internship|internships)\b", e):
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            " ".join((j.get("company") or "").split()).lower(),
            " ".join((j.get("title") or "").split()).lower(),
            normalize_city(j.get("city")),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter deduplicated jobs by fresher status, city, and role, newest first."""
    base = fresher_feed(jobs) if fresher_only else [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    target_city = normalize_city(city)
    query = " ".join((role_contains or "").split()).lower()
    filtered = [
        j for j in base
        if (not target_city or j["city"] == target_city)
        and (not query or query in " ".join((j.get("title") or "").split()).lower())
    ]
    return sorted(filtered, key=lambda j: str(j.get("posted_on") or "").strip(), reverse=True)
