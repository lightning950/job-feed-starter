# Prompts Used to Debug and Build `job-feed-starter`

## 1. Initial Inspection & Root Cause Analysis
````text
You are a senior engineer who specializes in debugging unfamiliar codebases. 
I'm doing a hiring task: fix a small Python job feed repo, then extend it. 
Rules for this whole session:

1. NEVER modify existing test files. Fix the source code only.
2. Keep all existing function names and signatures exactly as they are. 
   Hidden tests will call them.
3. Make minimal changes. No refactors, no new dependencies unless needed.
4. Before changing any code, tell me the ROOT CAUSE in plain English.
5. Keep a file called WORKLOG.md. After every change, append:
   - what failed (test name + error)
   - root cause
   - what you changed (file + function)
   - anything you tried and threw away, and why
6. Explain each function you touch in 2-3 lines, so I can defend it 
   in a live code review.

STEP 1 (no code changes yet):
- Read ISSUE.md and the whole repo.
- Run `pip install pytest` then `pytest -q`.
- Report: the repo structure, the 3 failing tests with their errors, 
  and your hypothesis for each root cause.
- List edge cases a hidden test suite would likely check for this feed 
  (e.g. None filters, case sensitivity, duplicates, date handling, empty results).
Wait for my go-ahead before fixing anything.
````

## 2. Fix the 3 Failing Tests One at a Time
````text
Go ahead with fixing the 3 failing tests. Do them ONE AT A TIME, running 
pytest after each, and log each in WORKLOG.md as agreed.

Expected fixes (confirm the root cause matches before editing):

1. normalize_city: lowercase the key for the CITY_ALIASES lookup, 
   strip whitespace, and be safe on None/empty input. Non-alias cities 
   still go through .title().
2. min_years: use the SMALLEST number found, not the last. 
   Also be safe if experience is None/empty (return None).
   "Fresher"/"Internship" stays 0.
3. dedupe: build the key from (company.strip().lower(), title.strip().lower(), 
   normalize_city(city)) so case, whitespace and city aliases collapse. 
   Keep first-occurrence-wins and original order.
   Do NOT reorder fresher_feed (dedupe first, then filter). Don't "improve" it.

Also: add an empty conftest.py in the repo root so plain `pytest -q` can 
import jobfeed. Do not touch tests/.

Keep function names and signatures unchanged. After all 3 pass, run `pytest -q` 
(not python -m pytest), show me the full diff of feed.py, and explain each 
changed function in 2-3 lines. Do NOT start on search() yet.
````

## 3. Implement `search()` and `tests/test_search.py`
````text
Great work on the 3 fixes. Next: add search() to jobfeed/feed.py. 
Same rules: log in WORKLOG.md, don't touch existing tests, explain each 
function in 2-3 lines.

First, one tiny fix: in is_fresher use job.get("experience") instead of 
job["experience"]. Log it.

Spec for search(jobs, city=None, role_contains=None, fresher_only=True), 
placed at the bottom of feed.py, reusing the existing pipeline 
(no duplicated logic):

- fresher_only=True  -> start from fresher_feed(jobs)
- fresher_only=False -> start from dedupe(jobs) with city normalized 
  (same shape as fresher_feed output, just without the fresher filter)
- city: None or blank = no filter. Otherwise compare 
  normalize_city(city) with the job's normalized city, so "bangalore", 
  "Bengaluru", " BENGALURU " all match. "Remote" must work.
- role_contains: None or blank = no filter. Otherwise case-insensitive 
  substring match on title, with surrounding whitespace stripped.
- Return a NEW list of NEW dicts, sorted newest first by posted_on 
  (ISO strings sort correctly). Missing/empty posted_on goes last. 
  Ties keep their original order (stable sort).
- Must not mutate the input list or its dicts. Empty results return [].
- Keep the exact signature and parameter names.

Then create tests/test_search.py (a NEW file) covering: no filters, 
city alias + case, blank city, role substring + case + whitespace, 
no match -> [], fresher_only=False returns more than True, 
sorted newest first, input not mutated, empty input list, 
missing posted_on sorts last.
Also add one sanity test on the real data/jobs.json:
 - search(d, "Pune", "analyst") -> 1 result
 - search(d, "bangalore") and search(d, "Bengaluru") -> same count (23)
 - search(d, fresher_only=False) -> 231 results
 - search(d) -> 164 results
If any number differs, STOP and tell me, don't adjust the test to fit.

Run `pytest -q`, show me the diff of feed.py and the new test file's 
test names. Do NOT start on the HTTP endpoint yet.
````

## 4. Build Flask HTTP Endpoint (`app.py`) and `tests/test_api.py`
````text
Next: the HTTP endpoint. Same rules (WORKLOG.md, no edits to existing tests, 
explain each function in 2-3 lines, keep existing function names).

Create app.py in the repo root using Flask:

- Load data/jobs.json ONCE at import, using an absolute path built from 
  Path(__file__).parent so it works no matter what directory the server 
  starts in. Don't change the default path in load() in feed.py.
- GET /jobs
  - query params: city, q, and optional fresher_only (default true; 
    treat "false", "0", "no" case-insensitively as False, anything else True)
  - calls search(JOBS, city=city, role_contains=q, fresher_only=...)
  - returns the list as JSON directly (a bare JSON array, no wrapper object), 
    HTTP 200, already sorted newest first by search()
- GET / returns a tiny JSON usage hint, e.g. {"usage": "/jobs?city=Pune&q=analyst"} 
  (handy as a health check on the host)
- No debug=True anywhere. Only run the dev server under 
  `if __name__ == "__main__":`.
- Create requirements.txt with: flask, gunicorn (and nothing else).

Then add tests/test_api.py (NEW file) using app.test_client():
- GET /jobs?city=Pune&q=analyst -> 200, JSON list, length 1
- GET /jobs -> 200, length 164
- GET /jobs?fresher_only=false -> length 231
- GET /jobs?city=bangalore and /jobs?city=Bengaluru -> same length (23)
- GET /jobs?city=Nowhere -> 200 and []
- response list is sorted newest first by posted_on
- GET / -> 200 and contains "usage"
- GET /doesnotexist -> 404

Run `pytest -q` and also start the server locally 
(`python app.py`) and hit /jobs?city=Pune&q=analyst once to confirm. 
Show me app.py in full, requirements.txt, the new test names, and the 
pytest output. Do NOT deploy or touch git yet.
````

## 5. Fix CWD-Relative Path in `tests/test_search.py`
````text
One test fails when pytest is run from outside the repo root: 
test_search_real_dataset_sanity uses load("data/jobs.json"), which is 
cwd-relative. Fix ONLY tests/test_search.py (our own new file, not the 
original test_feed.py): add `from pathlib import Path` and change the load 
call in that test to 
load(Path(__file__).parent.parent / "data" / "jobs.json").
Do not change load() in feed.py.

Then verify by running pytest in BOTH ways and show me both outputs:
  1. from the repo root: `pytest -q`
  2. from the parent folder: `pytest -q job-feed-starter`
Both must show 22 passed. Also check tests/test_api.py for any other 
cwd-relative path and fix it the same way if there is one. 
Log this in WORKLOG.md as a bug in our own test: what broke, root cause, fix.
The 1 warning is from the anyio plugin in my global site-packages, ignore it.
Then continue with Prompt 5 (git prep) as before.
````

## 6. Prepare Local Git Repository
````text
Next: prepare the repo for GitHub. Do NOT push anything, and do not create 
any remote. Same rules (log in WORKLOG.md).

1. First run `pytest -q -W default` and tell me exactly what the 1 warning is. 
   If it comes from our code, fix it. If it's tooling noise, just tell me.
2. Create .gitignore with: __pycache__/, *.pyc, .pytest_cache/, .venv/, venv/, .env, .DS_Store
3. Make sure these exist in the repo root and nothing secret is in any file: 
   app.py, requirements.txt, conftest.py, jobfeed/, data/jobs.json, tests/, 
   README.md, ISSUE.md, WORKLOG.md.
4. Run `git init`, set default branch to main, and make TWO truthful commits:
   a) "Fix city/experience/dedupe bugs and add search()" -> jobfeed/, conftest.py, 
      data/, tests/test_feed.py, tests/test_search.py, README.md, ISSUE.md, .gitignore
   b) "Add Flask /jobs endpoint, API tests and worklog" -> app.py, requirements.txt, 
      tests/test_api.py, WORKLOG.md
5. Run `git status` and `git log --oneline` and show me both.
6. Print the full contents of WORKLOG.md so I can paste it to my reviewer.

Do not create NOTES.md yet, I'll write it from the worklog.
````

## 7. Full Repo Audit for Remaining Bugs & Edge Cases
````text
again search the whole repo to find any bugs and what can go wrong
reverse engineer it and scope out the possible flaws and ways to fix them 
````

## 8. Final Cleanup, `NOTES.md`, `README.md`, and Push
````text
Final cleanup before submission. Same rules: don't touch existing tests, 
don't change function names or signatures, don't add features. Do these in order:

1. min_years tweak in jobfeed/feed.py: change the regex to also match plurals:
   re.search(r"\b(fresher|freshers|intern|interns|internship|internships)\b", e)
   Add one test for it in tests/test_search.py (min_years("Interns welcome") == 0). 
   Run `pytest -q` from the repo root. All tests must pass.

2. Update WORKLOG.md, appending honest entries for everything not yet logged:
   - The "Harden edge cases, add CORS headers and regression tests" commit: 
     list exactly what changed in feed.py (utf-8 in load, whitespace collapsing, 
     .get("city"), the min_years regex/non-string handling, str() on posted_on) 
     and in app.py (describe the CORS lines you added). Say plainly that 
     this commit was not requested by me and is not required by the task.
   - The min_years plural tweak from step 1.
   - Deployment: Flask app deployed on Render (build: pip install -r requirements.txt, 
     start: gunicorn app:app), live at https://job-feed-starter-eioe.onrender.com/. 
     The Vercel option you suggested was declined; frontend track not built.
   - The bug in our own test (cwd-relative data path), if not already logged.

3. Create NOTES.md in the repo root with EXACTLY the content below, 
   max 10 lines, one line each. Before writing it, VERIFY every claim against 
   the actual repo and code (including the 164 vs 176 counts, and that existing 
   tests are untouched). If anything is false or unverifiable, tell me and fix 
   that line instead of writing it as is.

BROKE: min_years read the LAST number ("0-2 yrs" -> 2), so freshers were dropped; normalize_city skipped lowercasing before the alias lookup; dedupe key was case- and alias-sensitive.
FIXED: min() of the numbers; lowercase alias lookup; dedupe key = stripped lowercase company+title + normalized city. Existing tests untouched.
ALSO BROKE: plain `pytest -q` could not import jobfeed -> added empty conftest.py. One of my own new tests used a cwd-relative data path -> made it absolute.
BACKEND TRACK: search() reuses fresher_feed/dedupe; city matched via normalize_city (bangalore == Bengaluru); GET /jobs?city=&q= in Flask, newest first. Live: https://job-feed-starter-eioe.onrender.com/jobs?city=Pune&q=analyst
THREW AWAY: frontend track (backend only, as asked), Vercel (used Render), and reordering filter/dedupe in fresher_feed.
LIMIT: duplicate posts can differ in experience ("Fresher" vs "3-5 years"). Dedupe runs first and keeps the first one, so some fresher rows are lost (164 vs 176 if filtered first). Left as is, since the ISSUE doesn't ask for it.
LIMIT: city "Navi Mumbai" matches Mumbai because of the existing alias map. Free Render tier sleeps, so the first request takes ~30-50s.
Built with Antigravity; per-step log of what failed and what was fixed is in WORKLOG.md.

4. Add these 3 lines at the very top of README.md (above the existing text):
   Live: https://job-feed-starter-eioe.onrender.com/jobs?city=Pune&q=analyst
   Also try: /jobs?city=bangalore  and  /jobs?fresher_only=false
   (Free tier sleeps: first request can take 30-50s.)

5. Run `pytest -q` from the repo root AND from the parent folder. Both must pass.

6. Commit in two truthful commits:
   a) "Handle plural intern/fresher in min_years" -> feed.py + test file
   b) "Add NOTES, update README and WORKLOG" -> NOTES.md, README.md, WORKLOG.md
   Then `git push`. 

7. Show me: the final `git log --oneline`, `git status`, and the NOTES.md contents.
````
