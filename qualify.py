#!/usr/bin/env python3
"""
MEDDPICC Deal Qualifier
-----------------------
Feeds a free-text deal/call summary to Claude and returns a structured
MEDDPICC qualification: a score (0-3) per element, the supporting
evidence, the gaps, and the single highest-leverage next action.

Usage:
    export ANTHROPIC_API_KEY=sk-ant-...
    python qualify.py --file deals/sample_deal_1.txt
    python qualify.py --text "Met with the VP of Ops at ..."

Output: prints a readable report to stdout and (optionally) writes JSON.
"""

import argparse
import json
import os
import sys

from anthropic import Anthropic

MODEL = "claude-sonnet-4-6"

ELEMENTS = [
    "Metrics",
    "Economic Buyer",
    "Decision Criteria",
    "Decision Process",
    "Paper Process",
    "Identify Pain",
    "Champion",
    "Competition",
]

SYSTEM_PROMPT = """You are a rigorous enterprise sales deal inspector trained on MEDDPICC.
You qualify deals the way a skeptical VP of Sales runs a deal review: you do not
give credit for things that are merely implied, and you flag wishful thinking.

For each of the eight MEDDPICC elements, score 0-3:
  0 = no evidence at all
  1 = weak / inferred / single unverified mention
  2 = solid evidence but with a meaningful gap
  3 = strong, multi-signal, verified

Be conservative. A rep's optimism is not evidence. "They seemed excited" is a 1, not a 3.

Return ONLY valid JSON, no markdown fences, no preamble, in exactly this shape:
{
  "elements": [
    {"name": "Metrics", "score": 0, "evidence": "...", "gap": "...", "next_action": "..."}
  ],
  "total_score": 0,
  "max_score": 24,
  "verdict": "one-line honest read on whether this deal is real",
  "top_risk": "the single biggest reason this deal slips or dies",
  "highest_leverage_action": "the one thing the rep should do next"
}

The "elements" array must contain all eight elements in MEDDPICC order:
Metrics, Economic Buyer, Decision Criteria, Decision Process, Paper Process,
Identify Pain, Champion, Competition."""

USER_TEMPLATE = """Qualify the following deal using MEDDPICC. Be brutally honest and conservative.

DEAL SUMMARY / CALL NOTES:
---
{deal_text}
---

Return only the JSON object specified."""


def call_claude(deal_text: str) -> dict:
    client = Anthropic()  # reads ANTHROPIC_API_KEY from env
    resp = client.messages.create(
        model=MODEL,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": USER_TEMPLATE.format(deal_text=deal_text)}],
    )
    raw = "".join(block.text for block in resp.content if block.type == "text").strip()
    # Defensive: strip accidental code fences
    if raw.startswith("```"):
        raw = raw.strip("`")
        raw = raw[raw.find("{"):]
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        sys.stderr.write(f"Could not parse model output as JSON:\n{raw}\n")
        raise e


def bar(score: int) -> str:
    return "#" * score + "." * (3 - score)


def print_report(data: dict) -> None:
    print("\n" + "=" * 60)
    print("  MEDDPICC QUALIFICATION REPORT")
    print("=" * 60)
    for el in data["elements"]:
        print(f"\n[{bar(el['score'])}] {el['name']}  ({el['score']}/3)")
        print(f"   Evidence : {el['evidence']}")
        print(f"   Gap      : {el['gap']}")
        print(f"   Next     : {el['next_action']}")
    print("\n" + "-" * 60)
    print(f"  TOTAL: {data['total_score']}/{data['max_score']}")
    print(f"  VERDICT: {data['verdict']}")
    print(f"  TOP RISK: {data['top_risk']}")
    print(f"  DO THIS NEXT: {data['highest_leverage_action']}")
    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(description="MEDDPICC Deal Qualifier")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--file", help="path to a text file with deal notes")
    src.add_argument("--text", help="deal notes passed inline")
    parser.add_argument("--json-out", help="optional path to write raw JSON")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ERROR: set ANTHROPIC_API_KEY in your environment first.")

    deal_text = open(args.file).read() if args.file else args.text
    data = call_claude(deal_text)
    print_report(data)

    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Wrote JSON to {args.json_out}")


if __name__ == "__main__":
    main()
