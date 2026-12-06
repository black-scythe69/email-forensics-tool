# Email Forensics Tool

Forensic analysis of raw emails: authentication checks, relay-path
reconstruction, infrastructure geolocation with calibrated confidence, and
explainable phishing-risk scoring.

> **Status:** early development (Phase 0). Nothing below is implemented yet.

## What it does
Given a raw `.eml` file, the tool will:
1. Parse headers, body, URLs, and attachment hashes
2. Evaluate SPF / DKIM / DMARC and sender alignment
3. Reconstruct the SMTP relay path and find the earliest reliable hop
4. Geolocate hop IPs (country, ASN, hosting type) with a confidence score,
   and abstain when the origin can't be resolved
5. Analyze sender domains (age, DNS, lookalikes)
6. Score content with an NLP classifier
7. Combine signals into an explainable risk score
8. Link related emails into campaigns and export an evidence-logged report

Inspired by Smart India Hackathon 2026, problem statement SIH26106.

## Design principles
- **Honest confidence over false precision.** The tool says "unknown" when
  the evidence doesn't support an answer.
- **Infrastructure, not identity.** It never claims to identify a person.
- **Everything is measured.** Results are evaluated on held-out corpora and
  a red-team suite of forged emails.

## Installation
```bash
git clone <repo-url>
cd email-forensics-tool
python -m venv .venv
# Windows (PowerShell): .venv\Scripts\Activate.ps1
# Linux/macOS:          source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Geolocation requires the free MaxMind GeoLite2 City and ASN databases.
Create a free MaxMind account, download them, and place the `.mmdb` files
in `data/geoip/`. They are not distributed with this repository.

## Usage
_To be added._

## Evaluation
_Results will be added after Phases 4, 6, and 9. No numbers are claimed
until they are measured._

## Limitations
See [docs/SCOPE.md](docs/SCOPE.md).

## Ethics and safety
- Uses only public corpora and self-generated emails
- Never fetches URLs or opens attachments from malicious samples
- Intended for defensive and educational use

## Roadmap
See [docs/OBJECTIVES.md](docs/OBJECTIVES.md).

## License
_To be decided._