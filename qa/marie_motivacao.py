"""Teste as perguntas recebidas e paráfrases pelo formulário real, inclusive no celular."""
from playwright.sync_api import sync_playwright

questions=[
    "Por que Lucas criou o IVEEM?",
    "Por que o iveem foi feito?",
    "Quero saber o por que o autor viu a necessidade de fazer um novo índice, por que? Já não tem outros índices em que se podemos basear?",
    "Por que o autor viu a necessidade de fazer um novo índice se já temos outros?",
    "Por que o IVEEM foi criado?",
    "Qual o objetivo do IVEEM?",
    "Pq criaram o iveem?",
    "pq fazer outro indice?",
    "Qual foi a motivação pra desenvolver o IVEEM?",
    "Pra que serve esse índice?",
    "qual foi a necessidade de criar esse indicador?",
    "Já não existem outros indicadores em que podemos nos basear?",
    "Pq mais um índice se já tem o IDHM?",
    "mas já temos outros índices, pra que mais um?",
    "O que levou Lucas Luft a criar o IVEEM?",
    "Boa tarde, Marie! Por que inventaram o IVEEM?",
    "Qual a razão de ser do IVEEM?",
    "Qual problema o IVEEM pretende resolver?",
    "Que lacuna o IVEEM procura preencher?",
    "pra q serve o iveem?",
    "Por que esse estudo foi realizado?",
    "Qual o propósito dessa pesquisa?",
    "Por que precisamos de um novo índice?",
    "Já não tem outros índices que podemos usar?",
    "Mas por que ele foi feito?",
    "Por que usar o IVEEM se já existem outros indicadores?",
    "Por que precisamos do IVEEM?",
    "Por que fizeram esse índice?",
    "Esse índice foi pensado para que?",
    "pq o iveem é necessário?",
    "qual foi a finalidade da criação do IVEEM?"
]
controls=[
    "O que esse índice tem de diferente para os outros índices compostos tipo o firjam?",
    "Quais são os outros índices?",
    "Por que o IVEEM usa pesos iguais?",
    "Por que o IVEEM de Curitiba caiu em 2023?",
    "Qual é o IVEEM de Curitiba em 2023?",
    "Por que a Marie foi criada?",
    "Qual o objetivo do boletim semanal?",
    "O que é o IPCA?",
    "Quem criou o IVEEM?",
    "Como foi feito o cálculo do IVEEM?",
    "Para que serve a FF?",
    "Como foi criado o mapa?",
    "O IVEEM é melhor do que o IDHM?",
    "Por que o site foi criado?",
    "Por que o IVEEM mudou?",
    "O que é o Índice de Desenvolvimento Humano?"
]
with sync_playwright() as pw:
    b=pw.chromium.launch()
    c=b.new_context(locale='pt-BR',viewport={'width':360,'height':740})
    p=c.new_page()
    p.goto("http://127.0.0.1:8765/",wait_until='networkidle')
    p.locator('#assistant-launch').click()
    answers=p.evaluate("""qs=>qs.map(q=>{
       const el=id=>document.getElementById(id);
       el('assistant-input').value=q;
       el('assistant-form').requestSubmit();
       const item=document.querySelector('#assistant-messages .bot:last-child');
       item?.querySelector('button')?.click();
       return item?.querySelector('p')?.innerText;
    })""",questions+controls)
    assert "aproximar a pesquisa da sociedade" in answers[0]
    failures=[]
    for i,(q,v) in enumerate(zip(questions+controls,answers)):
        good=bool(v) and v.startswith('O IVEEM foi criado para investigar') and 'IDHM' in v and 'IFDM' in v
        if not v or good!=(i<len(questions)):failures.append((q,str(v)[:75]))
    assert not failures,failures
    p.locator("#assistant-reset").click()
    p.locator("#assistant-input").fill(questions[0])
    p.locator("#assistant-input").press("Enter")
    reply=p.locator("#assistant-messages .bot").last
    reply.evaluate('el => el.querySelector(".assistant-choices button")?.click()')
    assert "IDHM" in reply.inner_text() and "aproximar a pesquisa da sociedade" in reply.inner_text()
    assert reply.locator('a[href="https://orcid.org/0009-0008-7414-8733"]').is_visible()
    p.locator("#assistant-reset").click()
    p.locator("#assistant-input").fill(controls[0])
    p.locator("#assistant-input").press("Enter")
    reply.evaluate('el => el.querySelector(".assistant-choices button")?.click()')
    assert "IFDM" in reply.inner_text() and reply.get_by_role("button",name="Sim",exact=True).is_visible()
    print(len(questions),"intenções e",len(controls),"controles aprovados")
    b.close()
