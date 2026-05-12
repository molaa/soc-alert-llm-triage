# soc-alert-llm-triage

Minimal Python tool that turns a single SOC alert into a structured triage assessment, using a local or hosted LLM.

## What it does

Reads one security alert in JSON, sends it to an LLM with a strict output schema, and returns a Pydantic-validated triage record: estimated criticity, likely scenario, key observables, suggested questions for L2 escalation, and a confidence rating. Three backends are supported: Ollama (local), Anthropic, and OpenAI.

## What it doesn't do

- It does not replace an analyst. The output is a draft, not a verdict.
- It does not connect to your SIEM or EDR. You pipe alerts in; it does not fetch them.
- It does not store, log, or forward alerts. Inputs are read from disk and passed to the chosen backend only.
- It does not correlate multiple alerts, open tickets, or take response actions.

## Quick start

```bash
pip install -r requirements.txt
```

Local Ollama (recommended for sensitive alerts):

```bash
python -m src.triage --alert examples/alert_crowdstrike.json --backend ollama --model llama3.1
```

Anthropic:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python -m src.triage --alert examples/alert_crowdstrike.json --backend anthropic --model claude-sonnet-4-6
```

OpenAI:

```bash
export OPENAI_API_KEY=sk-...
python -m src.triage --alert examples/alert_crowdstrike.json --backend openai --model gpt-4o
```

## Example output

```json
{
  "alert_id": "cs-2026-05-12-0007421",
  "estimated_criticity": "high",
  "likely_scenario": "mshta.exe retrieved a remote HTA payload over HTTPS and spawned a hidden, base64-encoded PowerShell child process. This is a textbook living-off-the-land download-and-execute chain, consistent with initial access or a post-exploitation stager.",
  "key_observables": [
    "mshta.exe -> powershell.exe -enc",
    "cdn-update-93.example.com",
    "185.199.108.42:443",
    "host WS-FINANCE-042",
    "user j.dupont"
  ],
  "questions_for_l2": [
    "Is cdn-update-93.example.com known on threat-intel feeds?",
    "Decode the base64 PowerShell command. What does it do?",
    "Did the host establish other outbound connections in the last four hours?",
    "Has j.dupont reported any phishing-like email today?",
    "Are other WS-FINANCE-* hosts showing similar mshta.exe activity?"
  ],
  "confidence": "medium",
  "model_used": "llama3.1",
  "elapsed_seconds": 4.213
}
```

## Why this exists

**2026-05** — A large share of SOC L1 work is repetitive: read the alert, form an initial hypothesis, list the observables worth pivoting on, draft the questions to hand to L2. Modern LLMs handle that draft step well when the input is structured and the output schema is strict. This repo is the smallest viable form of that idea, packaged so an analyst can drop it next to a SIEM or EDR export and get a first-pass triage in seconds. It is intentionally small and intentionally local-friendly.

## Roadmap

- Add an evaluation harness against a labelled alert corpus.
- Add a streaming mode for high-volume queue replay.
- Document a reference deployment on an air-gapped workstation.

## License

MIT. See `LICENSE`.

## Author

Amine — SOC operator, building defensive AI agents.
GitHub: [@molaa](https://github.com/molaa)
Related work: FOREN6, DFIR212.
