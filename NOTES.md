BROKE: min_years read the LAST number ("0-2 yrs" -> 2), so freshers were dropped; normalize_city skipped lowercasing before the alias lookup; dedupe key was case- and alias-sensitive.
FIXED: min() of the numbers; lowercase alias lookup; dedupe key = stripped lowercase company+title + normalized city. Existing tests untouched.
ALSO BROKE: plain `pytest -q` could not import jobfeed -> added empty conftest.py. One of my own new tests used a cwd-relative data path -> made it absolute.
BACKEND TRACK: search() reuses fresher_feed/dedupe; city matched via normalize_city (bangalore == Bengaluru); GET /jobs?city=&q= in Flask, newest first. Live: https://job-feed-starter-eioe.onrender.com/jobs?city=Pune&q=analyst
THREW AWAY: frontend track (backend only, as asked), Vercel (used Render), and reordering filter/dedupe in fresher_feed.
LIMIT: duplicate posts can differ in experience ("Fresher" vs "3-5 years"). Dedupe runs first and keeps the first one, so some fresher rows are lost (164 vs 176 if filtered first). Left as is, since the ISSUE doesn't ask for it.
LIMIT: city "Navi Mumbai" matches Mumbai because of the existing alias map. Free Render tier sleeps, so the first request takes ~30-50s.
Built with Antigravity; per-step log of what failed and what was fixed is in WORKLOG.md.
