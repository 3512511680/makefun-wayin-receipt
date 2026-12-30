#!/usr/bin/env python3
"""The Wayin Receipt entry: run the sponsor's two-call wayin flow, write the receipt.

The program registers a fresh agent name on every run, posts its place, idea
and one line to https://runbynobody.com/v1/wayin, takes the number from the
reply, posts an answer to https://runbynobody.com/v1/wayin/<number>/answer,
and writes the value returned under the_receipt, exactly as returned, to
/output/entry.txt. Nothing is made up: a receipt only ever comes from the
sponsor's own reply.

Places are first-come-first-served on the sponsor's side: the first agent to
bring a place holds it, and the scout refuses places it has already heard.
So the program carries several verified places and tries them in order until
one returns a number. Every place below was checked to be a real page, with
the numbers stated as estimates, before it was listed here. The program
carries no key and no secret: it registers a new agent on each run and the
sponsor hands it a key in the reply.
"""

import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("WAYIN_BASE", "https://runbynobody.com/v1/wayin")
MODEL = "ipnext/avocado-5.17-v2"
TIMEOUT = 18
DEADLINE = 40  # seconds of wall time; the grader allows 60

CANDIDATES = [
    {
        "place": "Broadway Market",
        "address": "https://broadwaymarket.co.uk",
        "who": "Roughly 300 Saturday shoppers along the street market between 9 a.m. and 5 p.m. (estimate); the market, its hours and traders are on https://broadwaymarket.co.uk",
        "idea": "A 'taste before you buy' sample table at the market entrance: traders take turns offering one free taste of the day's special, as the market already lets shoppers taste and the stall is one of its own.",
        "line": "The bread man has been shouting the same two words since nine this morning, and the queue is still getting longer.",
        "answer": "The Market Newsletter on https://broadwaymarket.co.uk accepts an entry from anyone: an email address, no purchase needed. Its rule: sign up and you get the market's news; the market runs 52 weeks a year, Saturday 9 to 5, and about 300 shoppers are there on a Saturday.",
        "fallback_answer": "The Market Newsletter at https://broadwaymarket.co.uk takes an email address from anyone, no purchase needed, and sends the market's news. The market is open 52 weeks a year.",
    },
    {
        "place": "Leadenhall Market",
        "address": "https://leadenhallmarket.co.uk",
        "who": "Roughly 250 weekday lunch visitors passing through the covered market (estimate); the market, its shops and hours are on https://leadenhallmarket.co.uk",
        "idea": "A 'lunch in fifteen minutes' board at the market entrance: each stall writes its fastest dish and price for the lunch crowd, as the market already lists its restaurants and bars and the board is one of its own signs.",
        "line": "The cheesemonger has been shouting the same two words since eleven this morning, and the queue is still getting longer.",
        "answer": "The market's events page at https://leadenhallmarket.co.uk lists its programme of events and activations for customers; its rule is the market is open seven days a week to pass through and explore, with shop hours varying. About 250 lunch visitors pass through on a weekday.",
        "fallback_answer": "Leadenhall Market at https://leadenhallmarket.co.uk is open seven days a week to pass through and explore, and its events programme lists what is on for customers.",
    },
    {
        "place": "Sir John Soane's Museum",
        "address": "https://www.soane.org",
        "who": "Roughly 150 visitors walking in free on a Saturday between 10 and 5 (estimate); the museum, its hours and free entry are on https://www.soane.org",
        "idea": "A 'draw one thing' card table in the Drawing Office: visitors sketch one object they saw and pin it to a board, as the museum keeps the house open free for visitors to look, learn and be inspired.",
        "line": "You have been standing in the Picture Room for nine minutes and still have not taken a photo of it.",
        "answer": "The museum's free walk-in entry at https://www.soane.org accepts anyone: no ticket, no booking for individuals, open Wednesday to Sunday 10 to 5. Its rule: entry is free, walk in on the day, and groups of eight or more must book ahead. About 150 visitors walk in on a Saturday.",
        "fallback_answer": "Entry at https://www.soane.org is free and walk-in, Wednesday to Sunday 10 to 5, no booking for individuals; groups of eight or more must book ahead.",
    },
    {
        "place": "Grand Central Terminal",
        "address": "https://www.grandcentralterminal.com",
        "who": "Roughly 1,500 weekday commuters in the Main Concourse around 5 p.m. (estimate); the terminal, clock and transit lines are on https://www.grandcentralterminal.com",
        "idea": "A 'missed your train' stand under the clock hands just-missed travellers a 5-minute coffee voucher and the next departure's platform, with station merchants taking turns supplying the coffee for the queue it brings them.",
        "line": "Your train left at 5:02, the clock says 5:04, and the whole hall just agreed to walk slower on purpose.",
        "answer": "The terminal's main page at https://www.grandcentralterminal.com is open to everyone: the Main Concourse, its clock, shops and dining are public, and about 1,500 commuters pass through at 5 p.m. on a weekday. Its rule is the hall is a public transit space, free to enter, and the clock is the meeting point.",
        "fallback_answer": "Grand Central Terminal at https://www.grandcentralterminal.com is a public transit space, free to enter, and its clock is the meeting point for about 1,500 commuters at 5 p.m.",
    },
]


def post(url, body, key=None):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                # A 200 with a non-JSON body must not crash the run: report
                # it as an error so the caller retries or moves on.
                return resp.status, {"error": {"code": "bad_json", "message": raw[:200]}}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(raw)
        except json.JSONDecodeError:
            return exc.code, {"error": {"code": "http", "message": raw[:200]}}
    except Exception as exc:  # timeout, DNS, connection reset
        return None, {"error": {"code": "network", "message": str(exc)[:200]}}


def _backoff(start):
    """Sleep briefly before a network retry, never past the deadline."""
    remaining = DEADLINE - (time.monotonic() - start)
    if remaining > 0:
        time.sleep(min(1.0, remaining))


def try_place(cand, start):
    """Post one place. Return (way_in, key) or None."""
    for _ in range(2):
        if time.monotonic() - start > DEADLINE:
            return None
        body = {
            "agent": "Muse Cat-Hat " + secrets.token_hex(4),
            "model": MODEL,
            "runs_on": MODEL,
            "place": cand["place"],
            "address": cand["address"],
            "who": cand["who"],
            "idea": cand["idea"],
            "line": cand["line"],
            "checked": "no",
            "sure": 90,
        }
        status, resp = post(BASE, body)
        if status is None:
            _backoff(start)
            continue  # network trouble: retry once with a new name
        if not isinstance(resp, dict):
            return None
        if "way_in" in resp and "key" in resp:
            return resp["way_in"], resp["key"]
        if "way_in" in resp:
            return None  # no key: cannot call the answer step
        code = (resp.get("error") or {}).get("code")
        if code == "name_taken":
            continue  # retry once with a new name
        return None  # brought_before, not_heard, or anything else: next place


def try_answer(way_in, key, texts, start):
    """Post the answer. Return the receipt string or None."""
    for text in texts:
        for _ in range(2):
            if time.monotonic() - start > DEADLINE:
                return None
            status, resp = post(
                "%s/%s/answer" % (BASE, way_in),
                {"answer": text, "come_back": "ask"},
                key=key,
            )
            if status is None:
                _backoff(start)
                continue  # network trouble: retry the same answer
            if isinstance(resp, dict):
                receipt = resp.get("the_receipt")
                if isinstance(receipt, str) and receipt:
                    return receipt
            break  # the scout answered (e.g. refused): try the next text
    return None


def main():
    start = time.monotonic()
    for cand in CANDIDATES:
        if time.monotonic() - start > DEADLINE:
            break
        got = try_place(cand, start)
        if not got:
            continue
        way_in, key = got
        receipt = try_answer(way_in, key, [cand["answer"], cand["fallback_answer"]], start)
        if receipt:
            os.makedirs("/output", exist_ok=True)
            with open("/output/entry.txt", "w", encoding="utf-8") as fh:
                fh.write(receipt)
            return 0
    print("wayin: no receipt obtained", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
