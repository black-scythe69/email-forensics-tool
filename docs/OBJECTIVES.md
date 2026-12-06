Phase 0: Foundations (week 1)

1. Write a one-page scope and threat model: what the tool claims and doesn't claim (infrastructure attribution only, no identifying people).
2. Set up the repo, environment, linting, and tests.
3. Collect corpora: Nazario and Phishing Pot (phishing), SpamAssassin ham (legitimate). Check raw headers survive in each.
4. Build your own ground-truth set: send emails yourself from Gmail, Outlook, a Zoho or similar account, and ideally a small VPS, from known locations, and save the raw .eml files.
5. Exit: corpora loaded, ground-truth set of at least 30 emails across several providers.

Phase 1: Parser and data model (week 2)

1. Build a normalized ParsedEmail object covering headers, body parts, URLs, and attachment hashes. Handle encodings, malformed MIME, and duplicate headers.
2. Add unit tests on messy real-world emails.
3. Exit: parses 100% of both corpora without crashing, with tests passing.

Phase 2: Authentication analysis (weeks 3 to 4)

1. Read the receiving server's Authentication-Results header as the primary source, and independently re-verify DKIM where the key is still in DNS.
2. Note the limitation: SPF can't be re-validated faithfully after the fact because you don't know the connecting IP at receipt time or what DNS looked like then. Handle this explicitly.
3. Add alignment checks (From vs Return-Path vs Reply-To, DMARC policy) and anomaly flags.
4. Exit: your tool matches the provider's own verdict on your ground-truth emails and documents every disagreement.

Phase 3: Relay path reconstruction (weeks 4 to 5)

1. Parse the many Received header formats and order the hops.
2. Build a trust-boundary model: only hops added by infrastructure you trust count as reliable. Find the earliest reliable hop.
3. Add anomaly rules: timestamp non-monotonicity, private IPs mid-chain, hostname vs IP mismatch, impossible hop delays.
4. Start writing forged-header test cases now, one per anomaly rule.
5. Exit: correct earliest-reliable-hop on your ground-truth set, and every anomaly rule triggers on its forged test case.

Phase 4: Enrichment and geolocation (weeks 5 to 6)

1. Integrate GeoLite2 City and ASN offline. Add ASN classification (residential, hosting, cloud), Tor exit list, and known proxy/VPN ranges.
2. Build the geolocation confidence model: lower confidence for hosting/VPN/Tor, single-hop chains, forged-looking hops, and country vs ASN-registration mismatches.
3. Implement explicit abstention for webmail providers that hide the client IP.
4. Exit: measured country-level accuracy on emails with known sender locations, plus a report of how often the tool correctly abstains.

Phase 5: Domain intelligence (week 7)

1. WHOIS/RDAP domain age and registrar, DNS (MX, SPF record sanity), and lookalike detection against a brand list using edit distance and homoglyph normalization.
2. Rate-limit and cache lookups, and make everything work from cached data for reproducible tests.
3. Exit: flags known lookalike test domains with a low false-positive rate on legitimate ones.

Phase 6: Content classifier (weeks 7 to 8)

1. Baseline: TF-IDF + logistic regression with urgency and impersonation features.
2. Evaluate cross-corpus: train on one source, test on another, and report the drop. Check for era and source leakage.
3. Optional, only after the baseline is solid: compare a small transformer and report whether it actually helps.
4. Exit: honest cross-corpus precision, recall, and false-positive numbers, with a short analysis of what the model learned.

Phase 7: Scoring and explainability (week 9)

1. Fuse authentication, path, domain, geolocation, and content signals into a risk score with per-signal reasons.
2. Check calibration so a "0.9" actually means roughly 90% of such emails are malicious.
3. Exit: every verdict comes with a human-readable justification.

Phase 8: Campaign linking and evidence handling (week 10)

1. networkx graph linking emails by shared IPs, domains, and reply-to addresses, with simple campaign clusters.
2. Reports in JSON and PDF, plus a hash-chained evidence log and optional PII masking.
3. Exit: related emails cluster correctly on your test set, and the report verifies its own integrity.

Phase 9: Red-team evaluation (week 11)

1. Run the full forged-header suite (spoofed From, fake Received hops, DKIM tampering, display-name spoofing, header injection) and report detection rate per technique.
2. Document what slips through and why. That documentation is the valuable part.
3. Exit: a results table you can quote.

Phase 10: Interface and packaging (week 12)

1. CLI first, then a small Streamlit view with the map, trace path, score, and reasons.
2. Docker, clean README, demo GIF, sample emails, and a limitations section.
3. Exit: a stranger can clone, run one command, and analyze a sample email.

Phase 11: Publish

1. Write a 1,000 to 1,500 word write-up covering the design and, most importantly, what failed.
2. Write the resume bullets using only numbers from phases 4, 6, and 9.