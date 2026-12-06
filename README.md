# Aether Design: Website Security Audit

A client-style security audit of two sites I own and operate, using only passive, non-intrusive checks. It covers security headers, TLS, exposed files, forms, third-party scripts and cookies. It ends with a tested fix, which was deployed, and a before/after record.

> **Status:** complete. The audit was run on 6 December 2026, the header fix was deployed the same evening, and the After results are in the report.

## What this is

- A written audit report: executive summary, scope, method, findings by severity, recommendations, and a baseline ("Before") results table.
- The Netlify `_headers` files used to fix the findings, one for the main site and one for the media host.
- Local and live tests showing the Content-Security-Policy causes no violations on the eight main pages.
- A small script that repeats the checks on any site you own.

## Headline result (6 December 2026)

| | Main site | Media host |
|---|---|---|
| Mozilla Observatory, before | C- (45/100) | C (50/100) |
| Mozilla Observatory, after the header fix | **A+ (115)** | **A+ (115)** |
| Critical / High findings | 0 | 0 |
| Main gap | No Content-Security-Policy, X-Content-Type-Options, X-Frame-Options or Referrer-Policy on the main pages | Same headers missing |
| TLS | TLS 1.2 and 1.3 only, forward secrecy, no known TLS flaws | Same edge |

## Skills shown

- Scoping a security assessment to assets you are authorised to test
- Passive reconnaissance and safe, low-volume testing
- HTTP security headers and Content-Security-Policy design (hash-based inline script allow-listing)
- TLS configuration review with sslyze
- Reviewing forms, spam controls, third-party scripts and cookies
- Rating findings by severity with a clear rationale and fix
- Testing a fix before deployment (headless Chrome, Playwright)
- Writing for a non-technical owner

## Tools

curl, Mozilla Observatory API, sslyze, Python, Playwright with headless Chrome, Netlify `_headers`.

## How to read the report

1. [`report/Aether-Site-Security-Audit-2026-12.md`](report/Aether-Site-Security-Audit-2026-12.md) (a PDF copy sits beside it).
2. Start with section 1 (executive summary), then section 4 (findings, each with evidence and fix).
3. Section 6 is the baseline. Section 7 (After) records the results after the fix was deployed.
4. Every finding points to a raw file in [`evidence/`](evidence/).

## Layout

```
report/            the audit report (md + pdf)
evidence/          raw headers, Observatory JSON, sslyze output, collection CSP matrix, evidence/after/ (post-deploy)
proposed-fix/      _headers (main site), cdn_headers (media host), as deployed
test/              local test harness and results
scripts/           passive_audit.sh, repeats the checks on a site you own
```

## Ethics and scope

Only sites owned by Aether Design were tested; client sites were left out of scope. Requests were plain GET and HEAD calls at low volume. There was no brute force, no authentication attempt and no form submission.  Do not run the script against sites you do not own or have permission to test.

## Author

Lunga Dlamini, Durban, South Africa. [LinkedIn](https://www.linkedin.com/in/lunga-dlamini-a53b49275) · [Aether Design](https://aetherdesign-za.netlify.app)
