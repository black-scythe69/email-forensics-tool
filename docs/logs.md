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

### 2026-12-12 to 2026-12-23: Phase 1 close-out checks
- Chain of custody: parser `raw_sha256` compared with an independent SHA-256
  on all 6 ground-truth files: 6 of 6 match.
- Extraction audit, From header split (Phishing Pot, 12,862 files): absent 2
  (3414 header-only stub, 3639 zero bytes); empty 3 (3874, 3912, 7182, the
  receiver recorded an empty header.from at delivery). 5608 no longer listed
  after the `From :` recovery fix.
- Defect census, stdlib `msg.defects` counted directly vs parser `defect:`
  warnings, Phishing Pot: identical, 0 files differ. InvalidMultipart-
  ContentTransferEncoding 63, StartBoundaryNotFound 12,
  MultipartInvariantViolation 12, CloseBoundaryNotFound 1. One intermediate
  corpus run printed a summary without these lines; not reproduced and not
  explained, so no cause is claimed. Re-run result: <match / list the
  differences>.

## Phase 2: Authentication analysis

### 2026-12-23: 2.1 Authentication-Results parser
- Parser strips (nested) comments first, keeps them, then splits on `;`.
  Handles a missing authserv-id (Exchange style), an empty value
  (`header.from=`), and `reason=` values. 19 tests passing.
- Trust rule (SCOPE.md): only the topmost Authentication-Results header is
  used. A sender can inject a fake header, and receivers prepend their own.
  Flag only duplicate non-null authserv-ids, since one server should not add
  two. Matching authserv-id against the receiving host waits for Phase 3
  (Received parsing).
- Ground truth: 6 of 6 files have exactly one header (5 mx.google.com, 1
  mx.microsoft.com), all SPF, DKIM and DMARC pass.
- Phishing Pot, 13,140 headers in 12,862 files: 38 files have none, 90 have
  two or more (mostly legitimate relay chains: Proton plus Microsoft), 90% of
  headers carry no authserv-id.
- Verdicts: spf=pass 5,356; spf=none 3,402; spf=fail 3,054; softfail 527.
  dmarc=none 7,199; pass 2,587; fail 681. Phishing mail frequently passes
  SPF, so "authentication passed" is not evidence of safety (the Gmail to
  Outlook test mail passed everything and was still routed to Junk).
- Microsoft-specific values (compauth in about 7,800 headers, dmarc=
  bestguesspass in 1,093) encode the receiving platform. Keep out of the
  classifier (same leakage problem as Phase 0); fine in reports.
- Bug found by audit: tails of base64 encoded words (`yng==?=` and similar,
  about 50 distinct junk entries in the top-30 view of the old output) were
  accepted as authentication methods. Fix: a result must be a plain word;
  anything else becomes an `unparsed segment` warning. Regression test added.
  Warnings went 76 to 274 because the previously accepted junk now lands
  there. Contents of the 274: <paste audit_unparsed result>.
- Known parser limits: quoted values containing `;` or parentheses,
  versioned method names (`dkim/1`).

### 2026-12-23: 2.2 Sender identity extraction (in progress)
- `identity.py` collects From (all headers, decoded display names), Return-Path
  (present / null `<>` / missing), Reply-To, Sender, DKIM `d=` domains claimed
  in signatures, and the topmost Authentication-Results. Extraction only, no
  verdicts.
- Decisions: a missing or empty From is a finding and alignment reports "not
  applicable"; null Return-Path is its own state; DKIM `d=` in a signature is a
  claim, validity comes from the receiver's verdict.
- Tests: <n> passing / pending. Identity audit counts (exact domain match, so
  inflated until organizational-domain matching in 2.3): <paste>.