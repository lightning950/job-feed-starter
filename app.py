from pathlib import Path
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load(Path(__file__).parent / "data" / "jobs.json")


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    return response


@app.get("/")
def index():
    return jsonify({"usage": "/jobs?city=Pune&q=analyst"})


@app.get("/jobs")
def jobs():
    city = request.args.get("city")
    q = request.args.get("q")
    raw_fresher = request.args.get("fresher_only", "true")
    fresher_only = raw_fresher.strip().lower() not in {"false", "0", "no"}
    return jsonify(search(JOBS, city=city, role_contains=q, fresher_only=fresher_only))


if __name__ == "__main__":
    app.run()
