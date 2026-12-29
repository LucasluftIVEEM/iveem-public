from pathlib import Path
import hashlib, json, time,urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
files=["assets/iveem-language.js","verificacao/vaf-2024.json","verificacao/index.html","verificacao/verificacao.js","verificacao/verificacao.css","verificacao/marie.json","verificacao/fontes.json","verificacao/retrospectiva.json","verificacao/testes.json","verificacao/idiomas.js","index.html","portal.js","assets/portal-catalogo.js","perguntas/index.html","assets/marie-repertorio.js","assets/marie-i18n.js","assets/iveem-native-i18n.js","analises/index.html","analises/03-matriz.csv","dados/index.html","release.json","data/iveem.json","sitemap.xml"]
def check(file):
 path=file.removesuffix("index.html")
 try:
  req=urllib.request.Request("https://iveem.com.br/"+path,headers={"Cache-Control":"no-cache"})
  with urllib.request.urlopen(req,timeout=25) as resp:data=resp.read()
  return data==Path(file).read_bytes()
 except Exception:return False
for _ in range(28):
 if check('verificacao/index.html') and check('assets/iveem-language.js'):
  with ThreadPoolExecutor(4) as t:
   result=dict(zip(files,t.map(check,files)))
   print("pendentes",[k for k,r in result.items() if not r],flush=True)
   if all(result.values()):break
 else:print('aguardando',flush=True)
 time.sleep(12)
else:raise RuntimeError("publicacao")
for f in files:print(hashlib.sha256(Path(f).read_bytes()).hexdigest(),f)
print("origem pública e repositório conferidos",len(files),flush=True)
