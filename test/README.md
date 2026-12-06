# Local header test

`header_test.py` serves a folder with a `_headers` file applied (a simple emulation of Netlify's matching), opens eight pages in headless Chrome and lists any Content-Security-Policy violations.

```
python3 header_test.py <site-folder> none                      # baseline, no headers
python3 header_test.py <site-folder> ../proposed-fix/_headers  # with the proposed headers
```

Results: `result_baseline_noheaders.json` (0 violations, no headers) and `result_with_proposed_headers.json` (CSP and X-Frame-Options sent, 0 violations on 8 pages).

Limits: Google Fonts and Tag Manager load from the real internet. Netlify's injected `hud` script does not exist locally, so a stand-in file was used. Form submission and the order modal were not exercised.

`live_check.py <host>` loads the same pages (plus three showcase collections) on the live site and reports violations, page errors and failed requests. Result after deployment: `result_live_after_deploy.json`. No form is submitted.
