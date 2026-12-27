"""Conferência local em Chromium com o projeto servido em 127.0.0.1:8765."""
from playwright.sync_api import sync_playwright
import json, re, math
from pathlib import Path
q={
'pt-BR':'Qual foi o IVEEM de Curitiba em 2023?',
'pt-PT':'Qual foi a pontuação do IVEEM de Curitiba em 2023?',
'en-US':'What was the IVEEM score for Curitiba in 2023?',
'en-GB':'What was the IVEEM of Curitiba in 2023?',
'es':'¿Cuál fue la puntuación del IVEEM de Curitiba en 2023?',
'fr':'Quel était le score de l’IVEEM de Curitiba en 2023 ?',
'zh':'Curitiba 2023年的IVEEM得分是多少？',
'hi':'Curitiba का २०२३ में IVEEM स्कोर क्या था?',
'ar':'ما هي درجة IVEEM في Curitiba عام ٢٠٢٣؟',
'bn':'Curitiba এর ২০২৩ সালের IVEEM স্কোর কত ছিল?',
'id':'Berapa skor IVEEM Curitiba pada tahun 2023?',
'ur':'Curitiba کا ۲۰۲۳ میں IVEEM اسکور کیا تھا؟',
}
rows=json.loads((Path(__file__).resolve().parents[1]/"data/iveem.json").read_bytes())
by_key={(c,y):r for c,y,*r in rows}
def number(v):
 return ("-" if v<0 else "")+f"{math.trunc(abs(v)*10000)/10000:.4f}".replace(".",",")
def means(year,k):
 vals=[s[k] for (_,y),s in by_key.items() if y==year and s[k] is not None]
 return number(sum(vals)/len(vals))
cur=by_key['4106902',2023]
ab=by_key['4100103',2023]
pato=by_key['4118501',2008]
with sync_playwright() as a:
 b=a.chromium.launch()
 c=b.new_context(locale='pt-BR',viewport={'width':1440,'height':900})
 c.add_init_script('Object.defineProperty(window,"Translator",{value:undefined,configurable:true})')
 p=c.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto("http://127.0.0.1:8765/consulta/?municipio=4100103&inicio=2022&fim=2023",wait_until='networkidle')
 p.locator("#assistant-launch").click()
 data={}
 for code,prompt in q.items():
  traces=p.evaluate("""([l,prompt])=>{
  const el=s=>document.querySelector(s)
  const sel=el('#iveem-language-control select');sel.value=l;sel.dispatchEvent(new Event('change'));
  el('#assistant-reset').click();
  const answer=text=>{el('#assistant-input').value=text;el('#assistant-form').requestSubmit();
    const item=el('#assistant-messages .bot:last-child');
    item?.querySelector('button')?.click();
    return [item?.querySelector("p").innerText,...Array.from(item?.querySelectorAll('a')||[],a=>[a.innerText,a.href])]
  };
  return [prompt,'CP FF BSOF DEXT Curitiba 2023','Pato Branco 2008','IVEEM Curitiba 2006 2023','IVEEM Pato Branco 2008 2023','Paraná 2008','IVEEM Curitiba vs Abatiá 2023','CP Curitiba 2030','IVEEM Curitiba Atlantis 2023','IVEEM Abatiá vs Curitiba 2023','IVEEM 4106902 2023','FF Jataizinho 2017', 'Curitiba 2022 2023','CP FF Paraná 2006 2023','FF Farol vs Pato Branco 2008','IVEEM Curitiba 2023 2021', 'IVEEM 2023','IVEEM Guaratuba 2023','IVEEM 4100103 vs 4106902 2023'].map(answer);
  }""",[code,prompt])
  t=[x[0] for x in traces]
  assert len(t)==19 and all(t),code
  for i in [0,10]:
   assert number(cur[4]) in t[i] and 'Curitiba' in t[i] and 'eSocial' in t[i],(code,i,t[i])
  assert all(number(v) in t[1] for v in cur[:4]),(code,1)
  assert number(pato[1]) in t[2] and '2008' in t[2] and '0,0000' not in t[2],(code,2)
  assert number(by_key['4106902',2006][4]) in t[3] and number(cur[4]) in t[3],(code,3)
  assert '—' in t[4] and number(by_key['4118501',2023][4]) in t[4],(code,4)
  assert means(2008,4) in t[5],(code,5)
  for i,first,diff in [(6,'Curitiba',ab[4]-cur[4]),(9,'Abatiá',cur[4]-ab[4]),(18,'Abatiá',cur[4]-ab[4])]:
   assert t[i].startswith(first) and number(cur[4]) in t[i] and number(ab[4]) in t[i] and number(diff) in t[i],(code,i,t[i])
   if diff>0:assert number(-diff) not in t[i],(code,i)
  for i in [7,8,15,16]:
   assert not re.search(r'[01][,.][0-9]{4}',t[i]),(code,i,t[i])
  assert 'Jataizinho/2017' in t[11] and '0,8879' in t[11],(code,11)
  assert number(cur[4]) in t[12] and number(by_key['4106902',2022][4]) in t[12],(code,12)
  assert all(means(y,k) in t[13] for y in (2006,2023) for k in [0,1]),(code,13)
  assert t[14].startswith("Farol") and number(pato[1]-by_key['4107553',2008][1]) in t[14],(code,14)
  assert number(by_key['4109609',2023][4]) in t[17],(code,17)
  revised=p.evaluate("""l=>{
   const originals=[...window.IVEEM_MARIE_REPERTOIRE,...window.IVEEM_DEFENSE_FAQ];
   return ["M041","M078","M080","B44","B66","M164","A40","A41","B45"].filter(id=>{
    const r=l==="pt-BR"?originals.find(s=>s.id===id):window.IVEEM_MARIE_MATCHER.record(id,l);
    document.querySelector("#assistant-reset").click();
    document.querySelector("#assistant-input").value=r.q;
    document.querySelector("#assistant-form").requestSubmit();
    const item=document.querySelector("#assistant-messages .bot:last-child");
    item?.querySelector("button")?.click();
    return !item?.querySelector("p")?.innerText.includes(r.a);
   });
  }""",code)
  assert not revised,(code,revised)
  data[code]=len(t)+9
 assert not errors,errors
 print(json.dumps({"consultas":sum(data.values()),"por_idioma":data,"erros":errors},indent=2))
 b.close()
