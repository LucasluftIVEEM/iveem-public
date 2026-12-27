# 6 · Acessibilidade, desempenho e teste local

Em 27/12/2026, o Chromium 156 em Linux executou os testes automatizados em servidor local. No [portal](06-portal.json), o axe-core 4.10.3 verificou regras WCAG A e AA automatizáveis em 17 estados. Não foram detectadas violações. Em seis estados, o axe deixou o contraste para inspeção por causa de valores curtos em SVG, sobreposição de sugestões ou tabela parcialmente visível. A [verificação complementar](06-contraste.json) das cores de primeiro plano e de fundo sem sobreposição cobriu rótulos, ajuda e células nos temas claro, cinza e preto, com mínimo de 6,05 para 1. A medida não resolve todas as condições de oclusão.

Na página Ciência e modelos, foram testados foco e salto de conteúdo por teclado, idioma e direção em 12 opções, alteração de município, troca de critério, integridade de arquivos e rejeição de resposta adulterada. Em três larguras e uma verificação adicional em árabe, o axe não registrou violações. A análise por software não certifica conformidade WCAG nem substitui teste com leitores de tela e usuários.

## Carga

[Antes](06-antes.json) e [depois](06-navegador.json) do recorte do catálogo de idiomas, na etapa de construção da página. Cada ensaio registra três contextos novos por largura em servidor local sem compressão e sem limitar a velocidade da CPU. Os bytes vistos até a medição caíram de 2.791.462 para 285.460. Os tempos oscilaram. A redução de tráfego não equivale à mesma melhora em velocidade. FCP marca a primeira pintura com conteúdo e load marca o evento de carga. Na [medição com o laboratório](08-navegador.json), a entrada inicial transferiu cerca de 305 KB. As contas do simulador são solicitadas somente ao abri-lo.

## Dispositivos

As larguras de 360 e 320 px usam emulação de toque e tamanho. O ambiente disponível não forneceu telefone físico. Esta etapa de campo continua aberta. Na seção “Teste no seu dispositivo”, o botão grava localmente dimensões, excesso horizontal, eventos de carga, preferência por movimento reduzido, FCP e maior pintura observada até o clique quando disponíveis. Ausência de suporte gera valor nulo. A página não envia a medição. O JSON não prova por si só que o aparelho é físico.

Roteiro de campo — identificar separadamente modelo de aparelho, navegador e conexão. Em Android com TalkBack e iOS com VoiceOver, fazer três carregamentos sem cache e três com cache. Verificar 200% de zoom, orientação horizontal e vertical, ordem de foco, anúncio dos resultados, seleção de vizinhos, recuperação de erros e exportação. Não incluir identificadores pessoais. Arquivar os resultados de campo separadamente das simulações.
