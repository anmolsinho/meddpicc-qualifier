# MEDDPICC Deal Qualifier

A command-line tool that scores enterprise sales opportunities against the
**MEDDPICC** framework using the Anthropic Claude API. Paste in call notes
or a deal summary and get back a conservative, evidence-based qualification:
a 0–3 score per element, the supporting evidence, the gap, the next action,
plus an overall verdict, the top risk, and the single highest-leverage move.

Built to run deal reviews the way a skeptical VP of Sales would — optimism
is not evidence.

## Why I built this

I sell agentic AI into the enterprise and qualify deals with MEDDPICC daily.
This is a small, practical example of wiring the Claude API into a real sales
workflow: structured output, a strict system prompt that enforces a scoring
rubric, and defensive JSON parsing.

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # your key, never commit it
```

## Usage

```bash
# From a notes file
python qualify.py --file deals/sample_deal_1.txt

# Inline
python qualify.py --text "Met with the VP of Claims, who owns a $9M budget..."

# Save the structured JSON
python qualify.py --file deals/sample_deal_1.txt --json-out out.json
```

## Example

`deals/sample_deal_1.txt` is a **strong-but-flawed** deal (clear metric and
pain, champion present, but the economic buyer is unmet and the process is
vague). `deals/sample_deal_2.txt` is a classic **happy-ears** deal that the
tool should grade harshly. Run both to see the rubric discriminate.

## How it works

- A strict system prompt defines the 0–3 rubric and forces JSON-only output.
- The eight MEDDPICC elements are scored independently, then summed (max 24).
- Output is parsed and rendered as a readable terminal report.

## Notes

All deal data in `deals/` is **synthetic and fictional** — no real customers,
notes, or credentials. The API key is read from the environment and never
stored.

## Possible extensions

- Batch-score a folder of deals and rank a pipeline by qualification health.
- Diff two qualifications of the same deal over time to track progression.
- Wire into a CRM export instead of flat files.
