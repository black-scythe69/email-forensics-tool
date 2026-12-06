# Scope and Threat Model

## Purpose
Analyze a single raw email (.eml) and produce an explainable assessment of
(a) whether it is fraudulent and (b) where its transmission path probably
originated, at the level of infrastructure.

## What the tool does
- Parses raw emails, including headers, body, URLs, and attachment hashes
- Evaluates SPF, DKIM, and DMARC results and sender-field alignment
- Reconstructs the relay path from Received headers and identifies the
  earliest reliable hop
- Geolocates hop IPs (country, city, ASN, hosting type) with a confidence
  score, and abstains when the origin cannot be resolved
- Gathers domain intelligence (age, DNS records, lookalike detection)
- Classifies message content as phishing or legitimate
- Links related emails into campaigns via shared infrastructure
- Produces a forensic report with an integrity-protected evidence log

## What the tool claims
- Infrastructure-level origin estimates with an explicit confidence score
- Every verdict comes with the signals that produced it

## What the tool does NOT claim
- It does not identify, name, or locate individual people
- Geolocation indicates where a mail server or network egress point appears
  to be, not where the sender is physically located
- It is not a replacement for a mail gateway or a legal forensic examination

## Known limitations (to be expanded during the project)
- Webmail providers often hide the client IP; the tool must report
  "origin unresolvable" in these cases
- Received headers below the first trusted hop can be forged
- IP geolocation is approximate and frequently wrong below country level
- SPF cannot be faithfully re-validated after the fact, because the
  connecting IP and DNS state at receipt time are unknown
- Public phishing corpora differ from real-world traffic; results may
  not transfer

## Out of scope
- Real-time mail-server integration and inline blocking
- Attachment detonation or dynamic malware analysis
- Attribution to individuals or legal conclusions
- Fetching URLs found in malicious emails

## Data handling
- Only public corpora and self-generated emails are used
- Personal data is masked in all published outputs
- Raw corpora and ground-truth emails are never committed to the repository