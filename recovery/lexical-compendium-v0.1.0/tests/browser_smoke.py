"""Loopback Chromium smoke test; no source corpus bundled."""
import hashlib, http.server, json, threading, tempfile, pathlib, sys
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]/'dist'
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);context=browser.new_context(accept_downloads=True);page=context.new_page();urls=[];errors=[];context.on('request',lambda r:urls.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)));page.goto(origin+'/lexical-compendium.html');
  src=b'\xef\xbb\xbfI am a rat. I do not run.\r\nThe rat can run.\n';page.locator('#file').set_input_files({'name':'fixture.txt','mimeType':'text/plain','buffer':src});page.locator('#run').click();page.wait_for_function("document.querySelector('#status').textContent.startsWith('Complete')");assert hashlib.sha256(src).hexdigest() in page.locator('#identity').inner_text();page.locator('#query').fill('rat');page.wait_for_function("document.querySelector('#range').textContent.includes('of 1')");page.locator('#rows button').click();page.wait_for_function("document.querySelector('#crange').textContent.includes('of 2')");assert page.locator('#contexts tr').count()==2
  with page.expect_download() as d:page.locator('[data-export=source]').click()
  assert pathlib.Path(d.value.path()).read_bytes()==src
  with page.expect_download() as d:page.locator('[data-export=fingerprint]').click()
  assert json.loads(pathlib.Path(d.value.path()).read_text())['summary']['tokens']==12
  page.locator('#clear').click();assert page.locator('#results').is_hidden();assert 'No document' in page.locator('#status').inner_text()
  page.locator('#file').set_input_files({'name':'bad.txt','mimeType':'text/plain','buffer':b'\xff'});page.locator('#run').click();page.wait_for_function("!document.querySelector('#run').disabled");assert page.locator('#results').is_hidden();assert 'Complete' not in page.locator('#status').inner_text()
  if len(sys.argv)>1:
   path=pathlib.Path(sys.argv[1]);page.locator('#profile').select_option('arx-ascii');page.locator('#file').set_input_files(str(path));page.locator('#run').click();page.wait_for_function("document.querySelector('#status').textContent.startsWith('Complete')",timeout=60000);assert '77,378' in page.locator('#metrics').inner_text();assert '5,319' in page.locator('#metrics').inner_text();assert hashlib.sha256(path.read_bytes()).hexdigest() in page.locator('#identity').inner_text()
  assert not errors,errors;assert all(x.startswith(origin+'/') for x in urls),urls
  print(json.dumps({'status':'PASS','synthetic_checks':['local file and digest','filter','concordance','byte-exact BOM/CRLF reconstruction download','fingerprint download','clear','invalid UTF-8 refusal','no page errors','all observed requests loopback'],'private_corpus_browser_check':len(sys.argv)>1,'requests':len(urls),'external_requests':0,'browser':browser.version},indent=2));browser.close()
finally:server.shutdown()
