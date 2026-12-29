import sys, os
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME','/usr/bin/chromium'))
 page=b.new_page(locale='pt-BR',viewport={'width':360,'height':770})
 page.on('pageerror',lambda e: print(str(e)[:100]))
 page.on('response',lambda r: print('GitHub',r.status) if 'raw.githubusercontent' in r.url else None)
 page.goto(sys.argv[1]+'/verificacao/#fontes',wait_until='networkidle')
 expect(page.locator("#reports article")).to_have_count(2,timeout=8000)
 for i in range(3):
  if i:
   page.locator('#latest').click()
   expect(page.locator('#latest')).to_be_enabled(timeout=24000)
  print(page.locator('#status').inner_text(),flush=True)
  if i==1: assert page.locator('#status').inner_text().startswith('GitHub ·')
  else:assert page.locator('#status').inner_text().startswith('IVEEM ·')
  expect(page.locator('#reports article')).to_have_count(2)
  expect(page.locator('#reports article').first).to_contain_text('Guairaçá')
 b.close()
 print("Dois relatórios, listas preservadas e retorno ao original conferidos.")
