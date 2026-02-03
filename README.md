# Mini DMN Compiler, Interpreter, and Mermaid Generator

This project implements a simplified Decision Model and Notation (DMN) system for converting clinical manual text into deterministic decision logic.

The program:
- Extracts a DMN-style ruleset from a manual excerpt using Google Gemini
- Generates a decision graph and Mermaid flowchart
- Runs patient data through the ruleset, returning outcomes, matched rules, and execution paths
- Includes a small automated test for interpreter correctness

---

## Requirements

- Python 3.9+
- Google Gemini API access

---

## Install Dependencies

```bash
pip install google-generativeai
```

---

## Google Gemini API Key

This project uses Google Gemini to extract rules from manual text.

Before running the program, you must provide your own API key.

You may do **either** of the following:

- **Option 1:**  
  Replace **line 101** in `dmn_engine.py` with your API key.

- **Option 2:**  
  Set your API key as an environment variable named `GOOGLE_API_KEY`.

---

## How to Run

Run the main program:

```bash
python dmn_engine.py
```

This will:
- Generate `generated_ruleset.json`
- Generate `flowchart.mmd`
- Print interpreter results for sample patients to the console

---

## Run the Automated Test

```bash
python test_interpreter.py
```

Expected output:

```text
All interpreter tests passed.
```

The test validates:
- Rule ordering
- First-match semantics
- Default fall-through behavior

---

## Interpreter Output Format

Example output for one patient:

```json
{
  "patient_id": "P3",
  "outcome": "PNEUMONIA",
  "matched_rule": "R3",
  "path": ["R1", "R2", "R3"]
}
```

---
