# Estúdio IA — a empresa

Empresa de mídia feita de agentes de IA, dirigida pelo Eric (dono e CEO) e orquestrada pelo Claude (diretor de operações).
Objetivo de médio prazo: **monetizar os dois canais do YouTube** (1.000 inscritos + 4.000 h de vídeos longos em 12 meses,
ou 10 milhões de views de Shorts em 90 dias) e crescer no Facebook (desafio de 1 milhão de views).

Desde 19/11 os canais competem entre si: o **Mensageiro de Fé** é do Eric e o **Antes de Nós** é do Claude.
**Jogo justo:** os dois canais têm o mesmo time, os mesmos horários de análise e design e a mesma prioridade nas ferramentas
compartilhadas; a cota do YouTube e a voz Gemini ficam com o Mensageiro, e o Antes de Nós usa a voz Edge própria.

## Organograma

| Setor | Funcionário (agente) | Quando trabalha | O que entrega |
|---|---|---|---|
| **Diretoria** | Eric — CEO | sempre | decisões de linha editorial, aprovações, metas |
| | Claude — diretor de operações | sempre | orquestra os agentes, corrige falhas, responde ao Eric |
| **Inteligência** | Analista de dados | todo dia 06h37 | Analytics dos 2 canais, relatório diário, alvos para o designer, promove animações que estouraram para virar oração longa |
| | Radar de tendências | domingo 19h40 | o que viraliza nos nichos; alimenta as pautas |
| | Gerente de crescimento | domingo 20h31 | análise semanal, placar da competição, ajustes de formato/frequência |
| **Roteiro — Mensageiro** | Roteirista de orações longas | todo dia 05h13 | 1 oração da noite (10–13 min) + Short isca + loops |
| | Roteirista de estudos (Cartas de Paulo) | dom e qua 06h43 | 1 estudo (10–13 min) |
| | Roteirista de animações | todo dia 09h37 | 1 animação de 80–90 s |
| | Roteirista de curtos (TikTok/Reels) | 03h41 e 14h41 | 2 curtos |
| | Roteirista de Shorts do Mensageiro | 05h20 e 17h20 | 2 Shorts |
| | Roteirista de salmos narrados | dia sim, dia não 04h23 | 1 salmo com a voz do Eric |
| **Roteiro — Antes de Nós** | Produtor do Antes de Nós | 10h17 e 16h17 | documentários e Shorts (máx. 2 produções/dia) |
| **Roteiro — Curioso** | Roteirista do Curioso | 15h20 | 1 vídeo de espaço (TikTok/Instagram) |
| **Design** | Designer de capas e títulos | todo dia 14h13 | refaz capa/título dos vídeos longos que não recebem cliques (1 por canal por dia) e mede antes/depois |
| **Produção** | Fábrica (GitHub Actions) | quando um roteiro chega | voz, imagens (estilo próprio de cada canal), montagem, prévias |
| | Fiscal diário | 13h41 | garante a oração do dia; refaz produção que caiu |
| **Publicação** | Publicador automático | 07h31 e 20h31 | estudo de manhã, oração à noite, iscas na fila |
| | Despachante da fila | 07h47, 11h47, 17h47, 20h47 | solta 1 vídeo por canal por horário |
| **Comunidade** | Atendimento do Antes de Nós | 09h23 e 18h23 | responde comentários (no Mensageiro quem responde é o Eric) |
| **Operações** | Gerente de operações | de hora em hora, 06h–23h | atualiza o painel da empresa e avisa falhas |

## Regras que todos os agentes seguem

1. `docs/REGRAS_FIXAS.md` e o manual do formato de cada um.
2. Nada é publicado no Mensageiro sem o Eric, exceto as rotinas que ele aprovou (oração 20h31, estudo 07h31, fila).
3. Nunca cancelar produção; nunca mexer em chaves, tokens ou senhas.
4. Texto bíblico só na Almeida de domínio público; nada inventado; fatos conferidos.
5. Custo zero.
6. Decisões orientadas a dados: `dados/analytics/<canal>.json` é a fonte única dos números.

## Metas acompanhadas no painel

- Inscritos de cada canal (meta 1.000).
- Horas assistidas em vídeos longos nos últimos 365 dias (meta 4.000) — hoje medimos a janela de 90 dias.
- Taxa de cliques das capas dos vídeos longos (referência saudável: 4–10%; Mensageiro em 29/11: 1,5%).
- Retenção dos Shorts ("continuaram assistindo"; Mensageiro em 29/11: 38,7%).


## Qualidade — melhoria contínua (29/11)
- **Vera** (rotina diária 21h47, trig_01Py7vw1ZFNDmFp8sGbdNRpM): audita produções, capas, prévias e publicações das últimas 24 h, corrige a causa (código ou manuais que os outros agentes leem) e registra em docs/melhoria_continua.md. O Eric não precisa apontar defeitos.
