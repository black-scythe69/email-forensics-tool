# Project Log

Dated notes: what was done, what was found, what went wrong. Findings are
stated with their sample sizes. Nothing here is a final result.

## Phase 0: Foundations

### 2026-12-06
- Scoped the project from SIH 2026 problem statement SIH26106. Wrote
  SCOPE.md: infrastructure-level origin estimates only, never identification
  of individuals.
- First controlled test email (Gmail web to Outlook.com). Raw message saved
  from the receiving account.
- Finding: Gmail does not expose the sender's client IP. The earliest
  reliable hop is Google's outbound server. The `-0800` offset in Google's
  Received stamp is server time, not a location signal. The `Date` header's
  offset is set by the client and is a weak, forgeable hint.

### 2026-12-07
- Further controlled sends from a laptop on a phone hotspot: Yahoo web,
  Zoho web, Zoho via SMTP (Python smtplib script).
- Yahoo web: no client IP in headers; `Date` generated server-side (+0000),
  so no timezone hint. Hop hostname contains a country code that does not
  match the sender's location, which is a geolocation trap.
- Zoho web: client IP recorded in the earliest Received header in
  bare-bracket form (`from [ip] by ... with HTTP`). No `X-Originating-IP`.
  Parser must read it from the Received line.
- Zoho SMTP: no client IP recorded. Same account, recipient, laptop and
  network as the Zoho web send, only the submission method differed
  (single trial each). `Date` is client-set here.
- Geolocation of the one exposed IP (web lookup, IP2Location): classified as
  a mobile ISP, placed in the wrong region (country correct, region wrong,
  error on the order of 100 km). Consistent with carrier-grade NAT. Single
  sample, one network type.
- Collected friends' Gmail messages as real-world samples; sender locations
  unconfirmed so they are not used as ground truth. Observation: two
  different senders share the same Google outbound hop IP, so that hop
  carries no information about the sender.
- A Google Drive notification email was identified as system-generated and
  moved out of ground truth. Useful as an abstention test case.

### 2026-12-07 to 2026-12-08: corpora
- Phishing Pot (cloned, commit: <paste output of
  `git -C data\raw\phishing_pot rev-parse HEAD`>). 12,862 .eml files parsed,
  0 errors. Received hops: 99% of files have 4 or more. Authentication-Results
  99%, Received-SPF 99%, DKIM-Signature 55%. 24 samples have 0 or 1 hops (kept
  as parser edge cases). Files were anonymized by contributors (addresses
  replaced), so DKIM cannot be re-verified on them; stored receiver verdicts
  only.
- SpamAssassin ham (20030228 easy_ham, easy_ham_2, hard_ham): 4,150 messages,
  0 errors. Authentication-Results, Received-SPF and DKIM-Signature: 0%.
  69% of messages have 6 or more Received hops.
- Dataset shift finding: "has Authentication-Results" alone separates the two
  corpora with about 99.8% accuracy (16,974 of 17,012 files, computed from the
  counts above). Any classifier given header features would learn the year of
  collection, not phishing. Decision: train the text classifier on text and URL
  features only.
- No public modern legitimate-email corpus with raw headers was found. Public
  modern datasets (MeAJOR, the Oslo dataset) are text-oriented. Decision:
  modern legitimate mail, if used, stays local and uncommitted.

### 2026-12-08
- College Wi-Fi send (Zoho web): client IP again recorded in the earliest
  Received header, same structure as the hotspot sample. Geolocation lookup
  pending.
- Ground truth so far: two networks covered, two positive IP-exposure samples.
  Need repeats per network before any accuracy claim.

### Mistakes and corrections
- Network labels were initially wrong (hotspot logged as home Wi-Fi). Rule:
  record network at send time, not afterwards.
- A bare IPv4 regex matched a timestamp fragment inside a Message-ID-style
  string. The parser must extract IPs only from known header locations and
  validate them with `ipaddress`.
- Corpus header-check script counted non-email files (LICENSE, README,
  images) as emails; corrected to .eml only (12,867 became 12,862).
- Ground-truth CSV initially mixed predictions with outcomes and tool output.
  Split: truth stays in the CSV, tool output goes in a separate results file.
- Phishing Pot size was misquoted as about 115 MB; the clone including git
  history was about 987 MB.

## Phase 1: Parser and data model

### 2026-12-08 14:34: started
- [ ] models.py and parser.py
- [ ] pytest passes
- [ ] 0 crashes on Phishing Pot, SpamAssassin and ground truth
- [ ] Every warning type explained
- [ ] 5 parsed emails hand-checked against raw headers

## Open items
- Repeat Zoho web sends on each network (3 per network) to test IP stability.
- Home broadband sample if available.
- Nazario corpus for Phase 6 cross-corpus testing.
- Decide on a small local-only modern ham sample.