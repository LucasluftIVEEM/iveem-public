from playwright.sync_api import sync_playwright
with sync_playwright() as p:
 for port in (1,2,3):
  print('Rodada em produção no Chromium 156',port,flush=True)
  b=p.chromium.launch(executable_path='/usr/bin/chromium')
  try:
   tab=b.new_page(locale='en-GB', viewport={'width':390,'height':844})
   url='https://iveem.com.br/perguntas/'
   tab.goto(url,wait_until='networkidle')
   for lang,q in [('en-US','What does IVEEM stand for?'),('es','¿Cómo se calcula el IVEEM?'),('fr','L’IVEEM prévoit-il les crises économiques ?')]:
    print(lang,flush=True)
    tab.locator('#iveem-language-control summary').click()
    tab.locator('#iveem-language-control select').select_option(lang)
    tab.goto(url,wait_until='networkidle')
    tab.locator('#assistant-launch').click()
    i=tab.locator('#assistant-input')
    i.fill(q)
    i.press("Enter")
    tab.wait_for_selector('#assistant-messages .bot:last-child:not([aria-busy])',timeout=15000)
    assert tab.locator('#assistant-messages .bot:last-child a[href^="/verificacao/#"]').count()==1
    tab.locator('#assistant-close').click()
   print('ok',port)
  except Exception:raise
  b.close()
