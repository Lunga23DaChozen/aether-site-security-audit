"""Loads the LIVE main pages in headless Chrome and reports CSP violations, page errors and failed requests. No form is submitted."""
import json, sys
from playwright.sync_api import sync_playwright
host=sys.argv[1]; out={}
pages=['/','/about','/care','/services','/contact','/quote','/quote-thanks','/collections','/collections.html?order=casa-mare','/collections/casa-mare/','/collections/kova/','/collections/abyss/','/collections/restaurant/']
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for pg in pages:
        ctx=b.new_context(); page=ctx.new_page(); msgs=[]; errs=[]; failed=[]
        page.on('console',lambda m,msgs=msgs: msgs.append(m.text[:220]) if ('Content Security Policy' in m.text or 'Refused' in m.text) else None)
        page.on('pageerror',lambda e,errs=errs: errs.append(str(e)[:150]))
        page.on('requestfailed',lambda r,failed=failed: failed.append(r.url[:100]))
        r=page.goto(f'https://{host}{pg}',wait_until='load'); page.wait_for_timeout(3000)
        extra={}
        if 'order=' in pg: extra['order_modal_visible']=page.locator('.order-modal, [role=dialog], #order-modal').first.is_visible() if page.locator('.order-modal, [role=dialog], #order-modal').count() else 'no modal selector found'
        out[pg]={'status':r.status,'csp':bool(r.headers.get('content-security-policy')),'violations':msgs,'page_errors':errs,'failed_requests':failed,**extra}
        ctx.close()
    b.close()
print(json.dumps(out,indent=1))
