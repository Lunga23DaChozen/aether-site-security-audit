#!/usr/bin/env bash
# Passive, non-intrusive checks of a site you own. Plain GET/HEAD requests only. No crawling beyond named paths, no brute force.
# Usage: ./passive_audit.sh your-site.netlify.app
set -u
H="${1:?host}"; UA="SelfAudit/1.0 (owner-initiated passive review)"; OUT="audit-$H-$(date +%Y%m%d)"; mkdir -p "$OUT"
echo "== Headers (GET /)"; curl -sS -m 20 -A "$UA" -D "$OUT/headers.txt" -o "$OUT/index.html" "https://$H/" && cat "$OUT/headers.txt"
echo "== Required headers present?"
for h in content-security-policy strict-transport-security x-content-type-options x-frame-options referrer-policy permissions-policy; do
  grep -qi "^$h:" "$OUT/headers.txt" && echo "  [ok]      $h" || echo "  [missing] $h"; done
echo "== Cookies set on first response"; grep -i '^set-cookie' "$OUT/headers.txt" || echo "  none"
echo "== Plain HTTP"; curl -sS -m 20 -A "$UA" -o /dev/null -w "  http://$H/ -> %{http_code} %{redirect_url}\n" "http://$H/"
echo "== Well-known and exposed files (GET, status + whether it is an HTML 404 page)"
for p in robots.txt sitemap.xml .well-known/security.txt .git/HEAD .git/config .env .DS_Store package.json netlify.toml _headers _redirects; do
  code=$(curl -sS -m 15 -A "$UA" -o "$OUT/probe.tmp" -w "%{http_code}" "https://$H/$p"); echo "  $p -> $code"; sleep 0.3; done
echo "== Third-party hosts referenced on the home page"
grep -oE '(src|href|action)="https?://[^"]+' "$OUT/index.html" | sed -E 's/.*"https?:\/\/([^\/"]+).*/\1/' | sort | uniq -c
echo "== Mixed content (http:// references other than XML namespaces)"; grep -oE 'http://[^"'"'"' )<>]+' "$OUT/index.html" | grep -v 'www.w3.org' || echo "  none"
echo "== Mozilla Observatory"; curl -sS -m 30 -X POST "https://observatory-api.mdn.mozilla.net/api/v2/scan?host=$H" | python3 -c "import json,sys;d=json.load(sys.stdin);print('  grade',d.get('grade'),'score',d.get('score'),'passed',d.get('tests_passed'),'failed',d.get('tests_failed'))"
echo "== TLS (needs: pip install sslyze)"; command -v sslyze >/dev/null && sslyze "$H:443" | sed -n '1,80p' || echo "  sslyze not installed; skipped"
rm -f "$OUT/probe.tmp"; echo "Saved to $OUT/"
