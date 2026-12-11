# Experimentos de melhoria contínua

Cada mudança vem de um padrão nos dados, tem uma métrica e uma data para ser avaliada. Quem avalia: Gerente de
crescimento (domingo) e Vera (qualidade). Resultado: manter, ajustar ou desfazer — e registrar aqui.

| # | Início | Hipótese (de onde veio) | Mudança | Métrica e meta | Avaliar em |
|---|---|---|---|---|---|
| E1 | 10/12 | Publicar entre 9h e 12h rende mais (Mensageiro: mediana 144 views nessa faixa x 25 entre 12h e 15h; Antes de Nós: 1.021 x 458 entre 15h e 18h) | Fila passa de 07h47/11h47/17h47/20h47 para 09h17/11h17/21h17/23h47 | Mediana de views em 48 h dos Shorts publicados pela fila: Mensageiro > 248, Antes de Nós > 1.042 (base 03–09/12) | 24/12 |
| E2 | 10/12 | Shorts do Antes de Nós têm ~1.000 views mas convertem pouco (2,9 inscritos/1.000 views x 8,6 no Mensageiro, que promete "uma palavra de fé todo dia") | Tela final dos Shorts: "INSCREVA-SE — UM SEGREDO DA PRÉ-HISTÓRIA POR DIA" + última frase falada com a mesma promessa | Inscritos por 1.000 views dos Shorts novos ≥ 5 | 24/12 |
| E3 | 10/12 | 70% dos minutos dos longos vêm de "vídeos relacionados"; playlists fazem o YouTube encadear um vídeo no outro | Playlists temáticas automáticas (diárias): Dinossauros, Civilizações; Orações para dormir, Natal, Cartas de Paulo | Minutos/dia dos longos com origem RELATED_VIDEO + PLAYLIST (base: 4.063 min Mensageiro, 3.739 Antes de Nós em 90 dias) | 31/12 |
| E4 | 10/12 | No Antes de Nós, só documentário de dinossauro/animal pré-histórico gera minutos (top 3 = 506, 188, 131 views; os outros ≤ 82) | Documentários só desse universo até o fim de dezembro | Mediana de minutos assistidos/doc ≥ 300 | 31/12 |
| E5 | 10/12 | Estudos das Cartas de Paulo: Ep. 3–5 com 42/3/5 views | 1 estudo por semana (domingo) | Ep. 6 ≥ 50 views em 3 dias; senão a série pausa | 16/12 |
| E6 | 10/12 | Taxa de cliques dos longos muito baixa (Mensageiro 1,5%; meta do Eric: 2,5–3%). Capas antigas: cena genérica, texto de aula; títulos de resumo | Refeitas 6 capas+títulos de longos com boa retenção e poucas views: Isaías 26, Salmo 56, 1 Pedro 5:7 (Mensageiro); Animais gigantes, Frio sem roupas, Pirâmide (Antes de Nós). Padrão novo: rosto/gesto emocional ou o assunto GRANDE à direita, 3 linhas, pergunta ou dor concreta | CTR no Studio de cada vídeo ≥ 2,5% (Eric confere no Studio) e views/dia ≥ 2× as de antes (historico.json) | 17/12 |

## Medições do E6 (Designer de capas)

**11/12** — views/dia "antes" = views no dia da troca ÷ dias desde a publicação (inclui o pico de lançamento, então favorece o "antes"); "depois" = views ganhas ÷ dias desde a troca.

| Troca | Vídeo | Tipo | Antes | Depois | Leitura |
|---|---|---|---|---|---|
| 29/11 | Dinossauros minuto a minuto (Lu-XQu2YX6Y) | só capa, padrão antigo | 330/d (lançamento) | 14,3/d | ainda o longo mais vivo do Antes de Nós; sem sinal de ganho pela capa |
| 29/11 | Romanos 8 (JegUfqKCeZg) | só capa | 17,6/d | 2,0/d | sem ganho |
| 29/11 | Primeira cidade (7cQQwVkmq4I) | só capa (texto de aula "A PRIMEIRA CIDADE DO MUNDO") | 18,8/d | 0,3/d | não funcionou → refeita hoje no padrão E6 |
| 30/11 e 01/12 | Salmo 91 (_8HAQPL2InI) | título + 2 capas (criança dormindo) | 1,2/d | 0,1/d | não funcionou (2 trocas, 0 views novas) → refeita hoje com rosto orando |
| 30/11 | Paulo Ep.3 (6a3o6ixprYc) | só capa | 16/d | 4,1/d | sem ganho |
| 03/12 | "Te rejeitaram" (lAVDQ9rr8uI) | só capa | 24/d | 4,0/d | sem ganho |
| 04/12 | Predador / T-Rex (qOeEQKGBXTs) | só título, no dia da estreia (0 views) | — | 10,4/d | título "O Predador Mais Forte… Não Foi o T-Rex" segura 10/d; sem base de comparação |
| 08/12 | Paulo Ep.5 (2aEt0hYNWFU) | só capa | 1,7/d | 1,1/d | sem ganho |

Conclusões até aqui: (1) trocar **só a capa** no padrão antigo (cena + texto de aula) não mudou nada em 6 de 6 vídeos — evitar; (2) capa de cena sem rosto/assunto claro (criança dormindo, chão com corrente) não funciona; (3) o único sinal bom é um **título com fato surpreendente que contradiz o que a pessoa acha** ("não foi o T-Rex") — vira regra para o Antes de Nós; (4) as 7 trocas do padrão E6 de 10/12 (ACuu5xp4_uQ, p1oaE6Gc4gw, lWLE2uql7mI, IrGdzcMHq3M, YtsFa7pcm4M, FdcrnhjRm1s, Y7w4oyOgP9s) têm só ~1 dia e o analytics atrasa 2–3 dias: medir a partir de 13/12. Obs.: 4 delas tinham sumido do historico.json (commits simultâneos se perderam) — readicionadas hoje.
