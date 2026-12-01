"""Reproduce the FR-02 lockout deviation on a clean local EShop backend (stdlib only)."""

import argparse
import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

BASE = "http://127.0.0.1:3000/api"
OPENER = build_opener(ProxyHandler({}))
EMAIL, GOOD, BAD = "fr02-repro@hw05.example.test", "Repro#2026a", "Wrong#2026a"


def post(path, body):
    request = Request(BASE + path, data=json.dumps(body).encode(), method="POST",
                      headers={"Content-Type": "application/json"})
    try:
        with OPENER.open(request, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    started, steps = time.monotonic(), []

    def row():
        with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
            return db.execute("SELECT login_attempts, locked_until FROM users WHERE email = ?", (EMAIL,)).fetchone()

    def login(note, password):
        status, body = post("/login", {"email": EMAIL, "password": password})
        time.sleep(0.3)
        attempts, locked = row()
        step = {"t_s": round(time.monotonic() - started, 1), "step": note, "http": status,
                "error": body.get("error"), "login_attempts": attempts, "locked_until": locked}
        steps.append(step)
        print(f"{step['t_s']:>6.1f}s  {note:<34} HTTP {status}  attempts={attempts}  locked_until={locked}", flush=True)
        return status

    print("FR-02 repro | EShop 85af3ba | spec: +1 per failure, lock after 3 failures for 30 s\n", flush=True)
    if post("/register", {"name": "FR02 Repro", "email": EMAIL, "password": GOOD})[0] != 200:
        raise SystemExit("Registration failed. Use a clean backend.")
    login("correct password (control)", GOOD)
    login("wrong password #1", BAD)
    login("wrong password #2", BAD)
    locked_at = time.monotonic()
    login("correct password right after #2", GOOD)
    locked_until = datetime.fromisoformat(steps[2]["locked_until"].replace("Z", "+00:00"))
    for delay, note in ((35, "correct password, spec lock over"), (178, "correct password, before 180 s"),
                        (182, "correct password, after 180 s")):
        time.sleep(max(0, delay - (time.monotonic() - locked_at)))
        login(note, GOOD)
    result = {"sut": "85af3ba875c88283615e22cb108f13e2fccaf0e9", "finished_utc": datetime.now(timezone.utc).isoformat(),
              "locked_until_utc": locked_until.isoformat(), "steps": steps}
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("\nSaved", args.output.name, flush=True)


if __name__ == "__main__":
    main()
