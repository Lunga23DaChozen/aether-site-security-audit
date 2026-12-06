"""Local test harness: serves a copy of the site with the proposed _headers applied, loads main pages in headless Chrome
and reports any Content-Security-Policy violations. Nothing is deployed; external fonts/GA load from the real internet."""
import http.server, socketserver, threading, os, re, sys, fnmatch, json
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1]; HEADERS=sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!='none' else None
rules=[]
if HEADERS:
    cur=None
    for l in open(HEADERS):
        if l.startswith('#') or not l.strip(): continue
        if not l.startswith(' '): cur=(l.strip(),[]); rules.append(cur)
        else:
            k,v=l.strip().split(':',1); cur[1].append((k.strip(),v.strip()))
def match(pat,path):
    rx='^'+re.escape(pat).replace(r'\*','.*')+'$'
    return re.match(rx,path)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def translate_path(s,p):
        p=p.split('?')[0]
        f=super().translate_path(p)
        if not p.endswith('/') and os.path.exists(f+'.html'): return f+'.html'
        return f
    def guess_type(s,path):
        return 'application/javascript' if path.endswith('/hud') else super().guess_type(path)
    def end_headers(s):
        path=s.path.split('?')[0]
        for pat,hs in rules:
            if match(pat,path):
                for k,v in hs: s.send_header(k,v)
        super().end_headers()
    def log_message(*a): pass
srv=socketserver.ThreadingTCPServer(('127.0.0.1',0),H); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
pages=['/','/about','/care','/services','/contact','/quote','/quote-thanks','/collections']
out={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for pg in pages:
        ctx=b.new_context(); page=ctx.new_page(); msgs=[]
        page.on('console',lambda m,msgs=msgs: msgs.append(m.text) if ('Content Security Policy' in m.text or 'Refused' in m.text) else None)
        errs=[]; page.on('pageerror',lambda e,errs=errs: errs.append(str(e)[:150]))
        resp=page.goto(f'http://127.0.0.1:{port}{pg}',wait_until='load'); page.wait_for_timeout(2500)
        out[pg]={'status':resp.status,'csp_header':bool(resp.headers.get('content-security-policy')),'xfo':resp.headers.get('x-frame-options'),'violations':[m[:230] for m in msgs],'page_errors':errs}
        ctx.close()
    b.close()
print(json.dumps(out,indent=1))
