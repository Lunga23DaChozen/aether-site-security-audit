# Website Security Audit: Aether Design Sites

| | |
|---|---|
| Client / owner | Aether Design (Lunga Dlamini, sole proprietor) |
| Assessor | Lunga Dlamini |
| Assets | `aetherdesign-za.netlify.app` (main site), `aether-social-cdn.netlify.app` (media host) |
| Test date | 6 December 2026, about 19:30 to 19:45 SAST (UTC+2) |
| Test type | Passive, non-intrusive. Plain GET and HEAD requests and one TLS handshake scan. No brute force, no fuzzing, no authentication attempts, no form submissions |
| Report status | Final. **Before** results from 6 Dec 2026 about 19:30 SAST. Header fix deployed the same evening; **After** results from 6 Dec 2026 about 20:15 SAST (section 7) |

---

## 1. Executive summary

Aether Design's main site is a static site on Netlify. It sets no cookies, has no server-side code of its own, exposes no sensitive files, and uses strong TLS. The practical risk is low.

The main gap is **browser security headers**. The Mozilla Observatory graded the main site **C- (45/100)** and the media host **C (50/100)**. Four headers are missing on the main marketing pages: Content-Security-Policy, X-Content-Type-Options, X-Frame-Options and Referrer-Policy (plus Permissions-Policy, which the grader does not score). Three of the 19 demo collections already have a strict policy, added on 4 December 2026. The other 16 and the main pages do not.

**Findings by severity**

| Severity | Count | Items |
|---|---|---|
| Critical | 0 | |
| High | 0 | |
| Medium | 1 | F-01 No Content-Security-Policy on main pages and 16 of 19 collections. **Fixed for the main pages**; 16 collections still have no CSP |
| Low | 5 | F-02 clickjacking protection (**fixed**), F-03 MIME sniffing protection (**fixed**), F-04 forms collect personal data with no privacy notice (open), F-05 media host has no hardening headers (**fixed**), F-06 contact email address in page source (open) |
| Info | 6 | F-07 to F-12 |

**Outcome:** the prepared header fix (`proposed-fix/_headers` and `proposed-fix/cdn_headers`) was deployed on the evening of 6 December 2026 and re-tested live. The Observatory grade moved from **C- (45) to A+ (115)** on the main site and from **C (50) to A+ (115)** on the media host. The eight main pages load with zero Content-Security-Policy violations. Still open: a privacy notice for the quote form (F-04) and the optional items in section 5.

## 2. Scope

**In scope (owned by Aether Design)**

| Asset | Basis of ownership |
|---|---|
| `https://aetherdesign-za.netlify.app` and all its `/collections/*` demo pages | Aether Design's Netlify team |
| `https://aether-social-cdn.netlify.app` | Aether Design media host created by the owner |

**Out of scope**

- Client-owned sites linked from the portfolio page. They are not tested here because they belong to clients. Testing them needs the client's written permission.
- Third-party services the site calls (Google Tag Manager, Google Fonts, WhatsApp, Instagram, TikTok, Netlify's platform).
- Netlify's own infrastructure. Nothing was done to stress, scan broadly, or probe it.

## 3. Method

All checks ran from a Linux server, from a single IP, with a clearly labelled user agent. Request volume was a few dozen requests in total, spaced out.

| Area | How | Tool |
|---|---|---|
| Security headers | `GET /` and per-page responses; compared against a checklist | curl |
| Overall header score | Mozilla Observatory API v2 | curl |
| TLS | Handshake scan of ports 443: protocols, cipher suites, certificate chain, known TLS flaws | sslyze 7.0.1 |
| HTTP to HTTPS | GET on `http://` | curl |
| robots.txt, sitemap, security.txt | GET | curl |
| Exposed files | Single GET each: `.git/HEAD`, `.git/config`, `.env`, `.env.local`, `.env.production`, `.DS_Store`, `package.json`, `package-lock.json`, `netlify.toml`, `_headers`, `_redirects`, `.netlify/state.json`, source maps, backup archives. A hit counts only if the body is not Netlify's 404 page | curl |
| Forms | Read the form markup, fields, spam control and endpoints | curl + reading HTML |
| Third-party scripts, mixed content, inline scripts | Parsed the HTML of the home page and the seven other main pages | Python |
| Cookies | Looked for `Set-Cookie` on every response | curl |
| Proposed fix test | Served a copy of the site locally with the proposed headers applied; loaded 8 pages in headless Chrome and captured policy violations. After deployment, repeated the same check against the live site | Python + Playwright |

Raw output is in [`evidence/`](../evidence/). The reusable script is [`scripts/passive_audit.sh`](../scripts/passive_audit.sh).

## 4. Findings

### F-01 No Content-Security-Policy on the main pages and 16 of 19 collections

| | |
|---|---|
| Severity | **Medium** (defence in depth; raised from Low because the site embeds third-party scripts, and the quote form takes personal data) |
| Where | `/`, `/about`, `/care`, `/services`, `/contact`, `/quote`, `/quote-thanks`, `/collections`, and the collections other than casa-mare, kova and abyss |
| Evidence | `evidence/headers_aetherdesign-za.netlify.app.txt` (no `content-security-policy` line); `evidence/collections_csp_matrix.txt` |
| Risk | If an attacker ever managed to inject script into a page (through a compromised third-party script or a future code mistake), nothing in the browser would stop it from running or sending data out |
| Fix | `proposed-fix/_headers`: a policy that allows only the site's own files, Google Fonts, and the Google Tag Manager / GA4 hosts, with the inline scripts pinned by hash. **Deployed 6 Dec 2026. Live test: 0 violations on 8 pages.** The 16 collection demos without a policy are the remaining work (section 5, item 6) |
| Note | Several inline `style` attributes (30 across the pages) require `style-src-attr 'unsafe-inline'`. This is a smaller exposure than `unsafe-inline` for scripts. Moving the styles into the stylesheet would remove it |

### F-02 No clickjacking protection (X-Frame-Options or frame-ancestors) on the main pages

| | |
|---|---|
| Severity | **Low** |
| Evidence | Header absent in `headers_aetherdesign-za.netlify.app.txt` and `pages/headers/` |
| Risk | Another site could load the quote form in a hidden frame and trick a visitor into clicking. Low impact: the form is public and has no account |
| Fix | `X-Frame-Options: DENY` for all paths; `frame-ancestors 'none'` is also in the CSP. No page on the site is meant to be framed (no iframes were found) |

### F-03 No X-Content-Type-Options

| | |
|---|---|
| Severity | **Low** |
| Evidence | Header absent on the main pages and on the media host |
| Risk | Browsers may guess a file's type and treat a mislabelled file as a script |
| Fix | `X-Content-Type-Options: nosniff` for all paths |

### F-04 Forms collect personal data and there is no privacy notice

| | |
|---|---|
| Severity | **Low** (compliance observation, not a technical flaw) |
| Evidence | `/quote` collects name, email, WhatsApp number, business name, industry, website, project needs and budget. None of the eight main pages contains the word "privacy" or "POPIA" |
| Risk | South Africa's POPIA expects people to be told what is collected, why, and who to contact. A missing notice is a compliance gap if the site is used with real enquiries |
| Fix | Add a short notice above the submit button and a `/privacy` page. This is a content change, not a header change, and is not part of the prepared fix |
| Positive | The Netlify form `custom-quote` has a honeypot field (`bot-field`) in both the source and the live page, so simple spam bots are filtered. The live markup differs slightly from the source because Netlify rewrites forms at deploy time; a test submission after deploy will confirm that the form still works |

### F-05 Media host (`aether-social-cdn`) has no hardening headers

| | |
|---|---|
| Severity | **Low** |
| Evidence | Observatory C (50/100). `evidence/headers_aether-social-cdn.netlify.app.txt` and `cdn_media_headers.txt` (a sample JPEG response) |
| Risk | Low. It serves static images only. `nosniff` is the main benefit |
| Fix | `proposed-fix/cdn_headers`, deployed as `_headers` in the media site on 6 Dec 2026. Live check: a JPEG still displays when opened directly and when embedded from another page |
| Note | No CORS header is sent. That is correct for `<img>` use and for Buffer fetching media server-side. Do not add a wildcard CORS header unless needed |

### F-06 Contact email address is in the page source in clear text

| | |
|---|---|
| Severity | **Low** |
| Evidence | `contact.html` (the form is in `mailto` mode with the address as an attribute, and the home page has a `mailto:` link) |
| Risk | Address-harvesting bots can collect it, which brings spam. It is also the business's public contact address, so this is a trade-off |
| Fix | Optional: use the Netlify form instead of `mailto`, or an obfuscated link. The contact page also contains a commented-out placeholder for Formspree (`YOUR_ID`). It is inert but can be removed |

### Informational

| ID | Observation | Evidence | Comment |
|---|---|---|---|
| F-07 | Referrer-Policy and Permissions-Policy are not sent on the main pages | `headers_*.txt` | Modern browsers default to `strict-origin-when-cross-origin`, so risk is minimal. Both are in the proposed file |
| F-08 | Plain HTTP check was **inconclusive** from the test server: `http://` returned an empty HTTP 500 from the edge, not a redirect | `scripts/passive_audit.sh` output | This may be an artefact of the test server's network. Repeat from a normal connection: `curl -I http://aetherdesign-za.netlify.app/` should return a 301 to HTTPS. Not rated |
| F-09 | No `robots.txt`, `sitemap.xml` or `/.well-known/security.txt` (all HTTP 404) | `scripts/passive_audit.sh` | Not a security flaw. A sitemap helps search. A `security.txt` tells researchers where to report problems |
| F-10 | Third-party dependencies: Google Fonts (stylesheet and font files), Google Tag Manager / GA4 (`G-0CXCXS28YC`), Netlify's injected `hud` script. No Subresource Integrity on them | the home page source (not included in this repository) | SRI is not practical for Google's dynamic files. Self-hosting the fonts removes one external dependency and a visitor-privacy concern; this is already on the site improvement list. The CSP limits which hosts can be called |
| F-11 | The certificate is Netlify's shared `*.netlify.app` certificate; lifetime 396 days; no OCSP stapling. sslyze's "intermediate" profile reports the lifetime as non-compliant | `sslyze_aetherdesign-za.netlify.app.txt` | Controlled by Netlify, so not actionable. A custom domain would give Aether its own certificate and allow its own HSTS preload |
| F-12 | Netlify injects the site ID and the free-plan tier into every page and into 404 pages | page source | Public by design on Netlify. No action |

### What is already good

| Area | Result |
|---|---|
| TLS protocols | Only TLS 1.2 and 1.3. SSL 2/3 and TLS 1.0/1.1 rejected |
| Cipher suites | TLS 1.2: 3 suites, all ECDHE with AES-GCM or ChaCha20 (forward secrecy). TLS 1.3: 3 standard suites. No RC4 |
| TLS flaws | Not vulnerable to Heartbleed, OpenSSL CCS injection, ROBOT. Compression off. Secure renegotiation supported. `TLS_FALLBACK_SCSV` supported |
| Certificate | Valid, trusted by Mozilla, Apple, Android, Java and Windows stores, 3 Certificate Transparency SCTs, not near expiry (valid to 19 Mar 2027) |
| Post-quantum key exchange | The server supports the hybrid X25519MLKEM768 group |
| HSTS | `max-age=31536000; includeSubDomains; preload` |
| Cookies | None set by any response tested |
| Mixed content | None. The only `http://` string is an SVG namespace |
| Exposed files | `.git`, `.env`, `netlify.toml`, `_headers`, source maps, backup archives and similar: all return 404 |
| Links | Every `target="_blank"` link has `rel="noopener"` |
| Inline scripts | 2 to 3 per page; no inline event handlers. This is what makes a strict hash-based policy possible |
| Showcase collections | casa-mare, kova and abyss already send a strict CSP and the other headers |

## 5. Recommendations (priority order)

1. ~~Deploy `proposed-fix/_headers`~~ **Done 6 Dec 2026** (F-01 on main pages, F-02, F-03, F-07).
2. ~~Deploy `proposed-fix/cdn_headers`~~ **Done 6 Dec 2026** (F-05).
3. **Add a privacy notice** to the quote form and a `/privacy` page (F-04).
4. **Self-host Google Fonts** (F-10), then remove `fonts.googleapis.com` and `fonts.gstatic.com` from the policy.
5. Repeat the plain-HTTP check from a normal connection (F-08).
6. Optional: `security.txt`, `robots.txt` and `sitemap.xml` (F-09); contact email handling (F-06).
6b. Extend the policy to the remaining 16 collections one at a time, using `Content-Security-Policy-Report-Only` first, because each demo has its own scripts and styles.

## 6. Before (baseline, 6 December 2026, about 19:30 SAST)

| Check | Main site | Media host |
|---|---|---|
| Mozilla Observatory | **C- (45/100)**, 8 of 12 tests passed | **C (50/100)**, 9 of 12 passed |
| Content-Security-Policy | Missing on main pages. Present on casa-mare, kova, abyss only | Missing |
| Strict-Transport-Security | Present, 1 year, includeSubDomains, preload | Present |
| X-Content-Type-Options | Missing | Missing |
| X-Frame-Options | Missing | Missing |
| Referrer-Policy | Missing | Missing |
| Permissions-Policy | Missing | Missing |
| Set-Cookie | None | None |
| TLS versions | 1.2, 1.3 | Same Netlify edge, not scanned separately |
| Certificate | `*.netlify.app`, valid to 19 Mar 2027 | Same |
| Exposed files tested | 20 paths, 0 exposed | 3 paths, 0 exposed |
| Collections with CSP | 3 of 19 | n/a |

The four failed Observatory tests are consistent with the four scored headers missing (CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy). The API returns the counts but not a per-test breakdown, so this mapping is the assessor's inference.

## 7. After (6 December 2026, about 20:15 SAST)

What was deployed (nothing else on either site was changed):

| Site | Change |
|---|---|
| `aetherdesign-za.netlify.app` | `_headers` file replaced with `proposed-fix/_headers`. All other 1,185 files unchanged |
| `aether-social-cdn.netlify.app` | `_headers` file added (`proposed-fix/cdn_headers`). All media files unchanged |

One adjustment was made between the first deploy and the final one. Netlify injects a small diagnostic frame into every production page. Its inline code was blocked by the new policy and logged two console errors per page (no visible effect). Two hashes for that injected code were added to the main-page policy, and the console errors went away. The change is described in the comment at the top of `_headers`.

| Check | Before | After |
|---|---|---|
| Mozilla Observatory, main site | C- (45/100), 8 of 12 tests | **A+ (115), 11 of 12 tests** |
| Mozilla Observatory, media host | C (50/100), 9 of 12 tests | **A+ (115), 12 of 12 tests** |
| Headers on `/`, `/quote`, `/collections` | Only Strict-Transport-Security | CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Strict-Transport-Security (each sent once) |
| Headers on a non-showcase collection page | Only Strict-Transport-Security | Four headers (no CSP) |
| Headers on media host | Only Strict-Transport-Security | Six headers incl. a locked-down CSP |
| Policy violations in headless Chrome, 8 main pages (live) | Not applicable (no policy) | 0 |
| Page errors and failed requests, 8 main pages (live) | n/a | 0 |
| Google Analytics collect request | n/a | HTTP 204 (still received) |
| Visual check, home, about, quote, collections, contact (old vs new deploy) | n/a | Identical apart from animated particles |
| Media file displays directly and when embedded elsewhere | n/a | Yes |
| `scripts/passive_audit.sh` | 5 of 6 headers missing | 6 of 6 present |

Raw output: `evidence/after/`.

Remaining items:

- **One Observatory test still fails on the main site.** The API gives counts only. The most likely cause is the absence of Subresource Integrity on the Google scripts (F-10), which is not practical to fix. This is the assessor's inference.
- **Showcase pages:** the three showcase collections (casa-mare, kova, abyss) already had a policy from 4 December. They still log the same Netlify-injected-frame console errors that the main pages used to. Unchanged, as they were out of scope for this fix.
- **Not tested:** submitting the quote form (it would create a real enquiry) and the order modal's buttons. The policy allows the form's own POST target (`form-action 'self'`, `connect-src 'self'`). Do one test enquiry to confirm.
- **Plain HTTP (F-08)** is still inconclusive from the test network.

Rollback if needed: restore the previous production deploys in Netlify (deploy IDs are in the deploy note kept with the site files).

## 8. Limitations

- Passive review only. No authenticated testing, no active vulnerability scanning, no testing of Netlify's platform.
- The policy tests loaded pages and waited about 2.5 to 3 seconds each. They did not submit forms or click through the order modal.
- The Observatory API returned only a summary for this scan.
- One request to `http://` returned an error that may come from the test network (F-08).
- Findings reflect the sites on 6 December 2026.

## Appendix: files

| Path | Content |
|---|---|
| `evidence/` | Raw headers, Observatory JSON, sslyze output, page headers, collection CSP matrix; `evidence/after/` holds the post-deploy results |
| `proposed-fix/_headers` | Fix for the main site (deployed 6 Dec 2026) |
| `proposed-fix/cdn_headers` | Fix for the media host (deployed 6 Dec 2026) |
| `test/` | Local and live test scripts and results |
| `scripts/passive_audit.sh` | Reusable passive check script |
