"""Teste das análises e do caderno portátil. Requer Playwright e Chromium."""
import sys,csv,io
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
 b=pw.chromium.launch()
 for width in (1360,360,320):
  ctx=b.new_context(viewport={'width':width,'height':890},locale='pt-BR',reduced_motion='reduce')
  p=ctx.new_page()
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.on("console",lambda e:errors.append(e.text) if e.type=='error' else None)
  url="http://127.0.0.1:8765/"+("caderno-teste.html" if "--portatil" in sys.argv else "analises/")
  p.goto(url,wait_until='networkidle')
  print(url[:55],width,p.locator("#state").inner_text(),errors[:3])
  assert p.locator('#app').is_visible()
  def check():
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),p.url
   assert not errors,errors
  def step(key):
   p.locator('nav a[href="#'+key+'"]').click()
   p.locator('#'+key).wait_for(state="visible")
   check()
  def download(button):
   with p.expect_download() as event:p.locator('#'+button).click()
   return list(csv.reader(io.StringIO(event.value.path().read_text(encoding='utf-8-sig')),delimiter=';'))
  check()
  assert p.locator('#checks tbody tr').count()==54
  step('base')
  assert p.locator('#annual tbody tr').count()==18
  step('marie')
  assert len(download("matrix"))==359
  for lang in ['ar','fr','pt-BR']:
   p.select_option('#answer-language',lang)
   assert p.locator('#answers details').count()==9
   assert '20260813' in p.locator('#answers details').last.text_content()
   assert "IDHM" in p.locator("#answers details").first.inner_text()
  for phrase in ["Por que o iveem foi feito?", "Por que o autor viu a necessidade de fazer um novo índice? Já não tem outros índices?"]:
   p.locator("#question").fill(phrase)
   p.locator("#try-marie button").click()
   assert 'IDHM' in p.locator("#reply").inner_text() and 'IFDM' in p.locator("#reply").inner_text()
  step('laboratorio')
  assert '0,3896' in p.locator('#local').inner_text()
  assert '1,0000' in p.locator('#aggregate').inner_text()
  p.locator('#omit').click()
  assert '0,3896'!=p.locator('#local .highlight').inner_text()
  p.select_option('#year','2008')
  p.select_option('#city','4118501')
  assert 'CNAE' in p.locator('#local').inner_text() and '396' in p.locator('#aggregate').inner_text()
  exported=download('export-sim')
  assert len(exported)==400 and len([r for r in exported[1:] if r[10]==''])==3
  for j in range(4):p.locator('#w'+str(j)).press('Home')
  assert p.locator('#export-sim').is_disabled()
  p.locator('#reset').click()
  p.select_option('#year','2023')
  p.select_option('#city','4106902')
  check()
  if width==1360:p.screenshot(path="/tmp/iveem-lab.png")
  step('fiscal')
  p.select_option("#city","4109609")
  assert "350 mil" in p.locator("#fiscal-notes").inner_text()
  assert "0,6209" in p.locator("#fiscal-summary").inner_text()
  p.select_option("#year","2008")
  p.select_option("#city","4118501")
  assert "ausente" in p.locator("#fiscal-notes").inner_text()
  fiscal=download("export-fiscal")
  assert len(fiscal)==19 and fiscal[3][-2]=='' and fiscal[3][4]!=''
  check()
  p.locator("#ledger").wait_for(state="visible")
  def account(year,code):
   p.select_option("#year",year)
   p.select_option("#city",code)
   p.locator("#ledger").wait_for(state="visible")
   check()
   return p.locator("#reconciliation").inner_text()
  account("2018","4100103")
  p.locator("#thresholds summary").click()
  records=download("thresholds-csv")
  assert len(records)==6 and records[1][1]=="4100103" and records[1][4]=="0,01"
  assert records[2][6:]==["0","0"] and records[1][6]!="0"
  for t in records[1:]:
   diff=float(t[6].replace(",","."))
   assert abs(float(t[7].replace(",","."))-diff/4)<1e-12
  account("2014","4100103")
  assert p.locator("#thresholds-csv").is_hidden()
  assert "2015" in p.locator("#thresholds-output").inner_text()
  p.locator("#thresholds summary").click()
  assert "oito grupos" in account("2006","4106902") and "0,46" in p.locator("#reconciliation").inner_text()
  assert "reconstruída" in account("2014","4102802")
  assert "72.799.126,77" in account("2014","4114807")
  assert "TCE-PR" in account("2013","4100509") and p.locator('#export-accounts').is_disabled()
  assert "ajuste mediano" in account("2016","4112702")
  assert "Interpolação" in account("2009","4128658")
  assert "TCE-PR/SIM" in account("2021","4127205")
  assert "DCA retificada" in account("2023","4109609")
  assert "dentro da tolerância" in account("2023","4106902")
  p.select_option("#account-peer","4113700")
  pair=download("pair-csv")
  assert pair[1][3]=="4106902" and pair[1][5]=="4113700" and float(pair[1][9])==100
  assert "Londrina" in p.locator("#pair-readout").inner_text()
  p.select_option("#account-peer","4109609")
  assert "Suspendemos" in p.locator("#pair-readout").inner_text()
  check()
  p.select_option("#stage",label="Receitas Brutas Realizadas")
  p.fill("#account-search","IPTU")
  ary=download("export-accounts")
  assert len(ary)>=2 and all(r[5]=="Receitas Brutas Realizadas" for r in ary[1:])
  p.fill("#account-search","não-existe")
  assert p.locator('#export-accounts').is_disabled()
  p.select_option("#year","2008")
  p.select_option("#city","4118501")
  step("similaridade")
  assert p.locator("#export-peers").is_disabled()
  p.select_option("#city","4106902")
  assert "395" in p.locator("#peers-info").inner_text()
  p.select_option("#year","2023")
  assert "398" in p.locator("#peers-info").inner_text()
  assert p.locator("#peer").input_value()=="4113700"
  p.select_option("#peers-count","10")
  p.locator("#peer").select_option(index=4)
  assert len(download("export-peers"))==11
  assert p.locator("#diffs tbody tr").count()==4
  check()
  step("boletim")
  assert p.locator("#opposite tbody tr").count()==39
  assert len(download("issue-export"))==400
  with p.expect_download() as draft:p.locator('#issue-text').click()
  assert "26,7%" in draft.value.path().read_text()
  p.locator("#issue-fiscal").click()
  p.locator("#fiscal").wait_for(state="visible")
  check()
  if width==360:
   p.goto("http://127.0.0.1:8765/consulta/?municipio=4109609&inicio=2021&fim=2022",wait_until="networkidle")
   p.locator('a[data-analise="fiscal"]').click()
   p.wait_for_selector("#fiscal",state="visible")
   assert p.locator("#city").input_value()=="4109609"
   assert p.locator("#year").input_value()=="2022"
   p.goto("http://127.0.0.1:8765/consulta/",wait_until="networkidle")
   assert p.locator("a[data-analise]").count()==3
  print('Conferido',width)
  ctx.close()
 b.close()
