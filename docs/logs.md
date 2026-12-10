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

### 2026-12-08 to 2026-12-09: parser built and audited
- Parser (stdlib `email`, raw headers kept in order with duplicates, defects
  recorded, raw-file SHA-256, attachments hashed but never opened, URLs never
  fetched). 10 unit tests on synthetic emails.
- Corpus runs, 0 crashes: ground truth 6, SpamAssassin ham 4,150, Phishing Pot
  12,862.
- Warning types seen on Phishing Pot (63 + 18 + 12 + 12 + 2 + 1 + 1 messages):
  - InvalidMultipartContentTransferEncoding (65): multipart container declares
    a transfer encoding such as base64, which is not allowed.
  - StartBoundaryNotFound (30): the header names a MIME boundary that never
    appears in the body.
  - MultipartInvariantViolation (24): declared multipart but no parts found.
  - CloseBoundaryNotFound (2): closing boundary missing (likely truncation).
  - unknown charset (3): garbled charset names; fell back to UTF-8 with
    replacement.
- Silent-failure audit: stdlib warnings understated the problem. 18 messages
  with a multipart header but no parseable parts were being filed as
  attachments, so their body text and URLs were lost. Fixed by recovering the
  raw payload as text and recording a warning; regression test added. After the
  fix: multipart-as-attachment 18 to 0, empty body 27 to 14, no-URL messages
  661 to 650.
- A `Content-Type` missing its semicolon (`text/html charset=...`) hid an HTML
  body; fixed and tested (1 message).
- No-URL messages (650, Phishing Pot): mostly attachment-only (PDF 116,
  octet-stream 34 in a sample audit), advance-fee text without links, and
  email addresses in the body. Attachment contents are out of scope, so links
  inside PDFs are not seen. Limitation stated.
- Label noise: at least one marketing email in the "phishing" corpus.
- Remaining: 14 empty-body messages and 6 with no From header, not yet
  explained.

- Cross-check (independent header count vs parser, all files): ground truth
  6/6, SpamAssassin 4,150/4,150, Phishing Pot 12,862/12,862 agree on header
  count. An earlier run showed 28 mismatches, all caused by my check script
  ending the header block at a whitespace-only line. The parser, which treats
  such a line as a continuation, was correct. I had also speculated that the
  mismatch might indicate header injection; the one file inspected showed
  Exchange-added headers after the odd line, so that concern is unsupported.
  The whitespace-only line is now recorded as a parser warning (count: <paste>).

- Empty `From` headers (Phishing Pot 3874, 3912, 7182): the receiver's own
  Authentication-Results records an empty `header.from=`, so the message
  arrived with an empty From; the corpus did not blank it. Sender identity
  must come from the connecting IP, HELO name, Return-Path, or Sender.
  Decision: missing/empty From is a finding, alignment check reports "not
  applicable".
- 3874 and 3912 share a /24 sender range, a bounce@/contact@ naming pattern
  on different random domains, and an identical body size. Candidate for
  campaign linking in Phase 8 (unverified; no IP lookup done).