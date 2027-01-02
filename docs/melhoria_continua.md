# Melhoria contínua — registro de problemas e correções

Mantido pela rotina diária "Melhoria contínua" (21h47). Cada dia: problema | canal | causa | correção | status.
Se um problema registrado voltar, a correção anterior não bastou.

## 2026-11-29 (feito pelo diretor, antes da rotina existir)

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Capa do documentário dos dinossauros com um peixe | Antes de Nós | revisão da capa usava a regra da oração ("uma pessoa de hoje") e reprovava o dinossauro; caía na cena 0 | kaggle_wan._imagem_capa com regra sem pessoas; capa refeita (Lu-XQu2YX6Y) | corrigido |
| Mesma falha em "Primeira Cidade" e Estudo Romanos 8 | os dois | idem | capas refeitas (7cQQwVkmq4I, JegUfqKCeZg) | corrigido |
| "Antes de Nós"/"Uruk" escrito fantasma na capa | Antes de Nós | LoRA do canal e nomes próprios no prompt viram letreiro | capas sem LoRA; prompts sem nomes próprios | corrigido |
| Estudo Ep.3 com capa de cena qualquer | Mensageiro | produzido antes da correção | refazer a capa depois de publicar (30/11) | pendente |
| Salmo 32 falhou 2x ("voz falou palavras fora do roteiro") | Mensageiro | Whisper erra palavras arcaicas da Almeida | conferência passa a olhar o total de palavras faladas | corrigido |
| Estudos Ep.3/4 nunca produzidos | Mensageiro | validador ainda exigia 2600+ palavras | validador do estudo = 10–13 min | corrigido |
| Instagram recusa envio (2207076) | Mensageiro | não investigado | investigar | pendente |

## 2026-11-29 (rotina, noite)

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Paredão de texto técnico ("SHORT: TROMEROSAURUS SOLUMONS… DOI…") cobrindo a última cena | Antes de Nós | Shorts põem nota científica em `referencia`, que o montador escreve na tela nos últimos 3 s (feito para versículo) | kaggle_wan: referência só vai à tela se curta e nunca no Antes de Nós; REGRAS_FIXAS nº 20 (b8f4cac) | corrigido (causa) |
| Os 2 Shorts no ar com esse texto: Nyana (youtu.be/LGbwQqn4DlA) e Tromerosaurus (youtu.be/h_YxGNH7Hck); Cobra (#386) ainda aguardando, com o mesmo defeito | Antes de Nós | idem | refazer exige apagar/republicar ou redisparar com Issue duplicada → decisão do Eric | proposta |
| Mãos humanas segurando objetos e pessoinhas de calça jeans nas imagens de dinossauro/cobra; 5 cenas reprovadas em todas as rodadas → imagem repetida | Antes de Nós | `_prompt_imagem`: "tiny arms" do T. rex ativava "close-up nas mãos"; plano aberto pedia "figuras minúsculas ao longe"; `epoca_imagem` levava "no people, no hands" sem limpar (gerador desenha o que é citado) | modo `animal` (bicho sozinho na natureza) + limpeza da época; REGRAS_FIXAS nº 21 (b8f4cac) | corrigido |
| Trator no 1º quadro do TikTok "perfume de alabastro"; homem com lenha e fios elétricos no Estudo Ep.3; prédio gótico abrindo o Estudo Ep.4 | Mensageiro | vídeos do Pixabay filtrados só por etiqueta; lista de paisagem não barrava máquinas | Pixabay barra trator/veículos/máquinas/fios + quadro de cada vídeo do banco é conferido pelo revisor visual (reprovado vira imagem gerada); REGRAS_FIXAS nº 22 (b8f4cac) | corrigido (vale das próximas produções) |
| Instagram 2207076 voltou: ~10 Reels falham em cada reenvio (direto: ProcessingFailedError; por URL: 2207076); 1 passou (#284) | Mensageiro | não é duração (59 s falha, 68 s passa) nem tamanho nem formato (mesma recodificação); falha do lado da Meta, provável limite/restrição da conta | conferir no Meta Business Suite se a conta tem aviso/restrição; reduzir o reenvio para 2–3 por rodada | proposta |
| Designer falhou 3x ("ffmpeg não encontrado") | os dois | runner sem ffmpeg | já corrigido em b521cd1 (16h56); execuções seguintes ok | corrigido |
| Capas dos longos de hoje não conferidas por imagem | os dois | thumb.jpg só passou a ir para a branch previas às 17h19 (8786b27); artefatos não baixam daqui | a partir de amanhã a rotina olha thumb.jpg; pelo log, Salmo 62 e Ep.4 aprovadas, Ep.3 caiu em cena (pendência de ontem) | pendente |
| Cota diária da voz gemini-3.8 esgotou no Ep.4 (trocou para 2.5, mesma voz) | Mensageiro | dia com 2 estudos + Salmo 32 refeito 3x | só observar | ok |

## 2026-11-30

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Produção do TikTok "mãe que acha que falha" caiu no fim (vídeo pronto, sem Issue) | Mensageiro | erro de rede ao enviar o MP4 ao Telegram derrubava o processo inteiro | `publicador.telegram_video`: 2 tentativas e, se falhar, só avisa e segue (abre a Issue); produção redisparada | corrigido |
| Short isca do "E Se…?" com praia e nuvens reais (Pixabay) num desenho 2D | E Se (teste) / vale p/ Antes de Nós | `_short_isca` sempre buscava Pexels/Pixabay, ignorando `fundo_video: imagens`, desenho e documentário | `_short_isca` só usa banco onde o vídeo longo usaria; REGRAS_FIXAS nº 23 | corrigido |
| Short "sogra de Pedro" (#395, aguardando aprovação): pernas de calça jeans e tênis na cena do pátio de pedra | Mensageiro | cena de lugar construído sem `busca_video` caiu em paisagem do Pixabay; revisor só olhava o quadro de 1,5 s | revisor olha também o quadro do meio do clipe; nova marca `sem_banco` na cena; REGRAS_FIXAS nº 24. #395 não foi aprovado: Eric deve reprovar/refazer | corrigido (causa) / proposta (#395) |
| Capa Ep.3 Cartas de Paulo caindo em cena qualquer (pendente de 29/11) | Mensageiro | — | trocada pelo designer (6a3o6ixprYc, opção com Paulo orando) | corrigido |
| Capas de prévia do Salmo 91 (_8HAQPL2InI): rosto cortado e escondido atrás do texto | Mensageiro | prompt com pessoa no centro | capa nova aplicada (criança dormindo ao lado da lamparina, seed 21) — youtu.be/_8HAQPL2InI | corrigido |
| Antes de Nós sem nenhum vídeo novo hoje; doc. ep.6 esperou 4 h na fila (cancelou-se e voltou 2x) | Antes de Nós | fila única do Kaggle ocupada por 3 produções de teste do "E Se…?" (uma com 5 h) | dar prioridade aos 2 canais principais na fila, ou testes só de madrugada → decisão do Eric | proposta |
| 3ª produção do "E Se…?": 242 revisões de imagem com HTTP 429 (cota Gemini) e cota diária da Cloudflare esgotada → cenas com Tito errado/3D | E Se (teste) | 3 produções completas do mesmo roteiro no mesmo dia | evitar repetir a produção inteira no mesmo dia (gasta a cota dos outros canais) | proposta |
| Cobra (youtu.be/pw-ha2-3m0g) publicado com o paredão de texto técnico (já registrado 29/11) | Antes de Nós | produzido antes da correção b8f4cac | refazer exige apagar/republicar → decisão do Eric | proposta |
| Instagram 2207076/ProcessingFailedError voltou em todos os reenvios | Mensageiro | lado da Meta (ver 29/11) | conferir a conta no Meta Business Suite | proposta (repetida) |

## 2026-12-02

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Quase nenhuma produção hoje: oração longa, animação, estudo Ep.5, TikTok, fiscal, Analista, Designer e as 2 do Antes de Nós não rodaram | os dois | tarefas agendadas pararam em segundos com "limite de uso da conta atingido" | Eric já desligou 5 rotinas e passou esta para seg/qua/sex às 21h18; amanhã cedo a oração das 05h13 depende de sobrar uso. Sugestão: priorizar oração + Antes de Nós e deixar o resto em dias alternados | proposta |
| Capa da oração "Te rejeitaram? Ele entende" (youtu.be/lAVDQ9rr8uI) = quadro borrado de paisagem, sem o tema | Mensageiro | revisor reprovou as 3 fotos por "parece ter 20 anos, não 40" / "mãos no rosto" e a capa caiu numa cena | kaggle_wan: idade/pose não reprovam; foto com defeito leve vira reserva antes de cair em cena; capa refeita com prévia | corrigido |
| Short da sogra de Pedro (#395) foi ao ar em 01/12 (youtu.be/8qFVEhLfPPc) com o defeito apontado em 30/11 | Mensageiro | o registro dizia "Eric deve reprovar", mas a fila não conhecia o label `vetado` | fila_publicacao e publicar.yml pulam `vetado`; REGRAS_FIXAS nº 25 | corrigido (causa) / apagar o Short = decisão do Eric |
| Instagram 2207076 em todos os reenvios (4º dia) | Mensageiro | lado da Meta | conferir a conta no Meta Business Suite | proposta (repetida) |
| Estudo Ep.4 (youtu.be/I8Pvnrddipg) com 3 views em 36 h (está público) | Mensageiro | capa/título fracos (Ep.3 teve 42) | Designer está desligado; trocar capa/título quando voltar | proposta |

## 2026-12-04

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Short "Pedro na prisão / Rode" (youtu.be/Yrnm13navqU): 9 de 12 cenas com lua, nuvem e céu do Pixabay no lugar de porta, cela, correntes, rua e cenáculo; castelo medieval em 2 cenas | Mensageiro | **voltou** (nº 24 de 30/11 dependia do roteirista marcar `sem_banco`, e não marcou); o Pixabay casava "moonlit" com lua | kaggle_wan: `_LUGAR_CONSTRUIDO` detecta lugar/objeto feito pelo homem sem `busca_video` → imagem gerada (vídeo longo e Short isca); REGRAS_FIXAS nº 26 | corrigido (causa) |
| Short "machados do Kalahari" (youtu.be/Pt86uFTBG20, já no ar): machados de pedra em forma de machadinha de cabo em T, um gigante em pé; cena de acervo = gravura de martelos de ferro | Antes de Nós | "hand axe" no prompt; busca de acervo genérica ("stone tools Africa") | `_prompt_imagem` troca "hand axe" por biface sem cabo; REGRAS_FIXAS nº 27 | corrigido (causa) / apagar o Short = decisão do Eric |
| Short "camelo vampiro" (#424, aguardando): cenas 7 e 8 com imagem repetida; camelos com corcova e sem presas | Antes de Nós | cena de museu sem peça no acervo ia à IA com época "natureza selvagem" (reprovada sempre); "skull" em `_EVITAR` barrava a busca "fossil camel skull" | MUSEU_EPOCA + sem modo "bicho sozinho" nessas cenas; acervo não descarta palavra da própria busca; REGRAS_FIXAS nº 28; #424 recebeu `vetado` | corrigido (causa) / refazer o Short |
| The Met responde HTTP 410 em toda busca de acervo | Antes de Nós | API de busca do Met fora do ar/mudou | AIC, Cleveland e Wikimedia continuam; observar | observação |
| Cota diária da Cloudflare esgotada já às 08h UTC (oração da noite caiu para Pollinations, também sem saldo) | os dois | gasto de neurônios antes da oração | observar; se repetir, mover a capa/cenas da oração para ModelScope | observação |
| Instagram 2207076 em todos os reenvios (6º dia; 10 Issues em `fila-erro`) | Mensageiro | lado da Meta | conferir a conta no Meta Business Suite | proposta (repetida) |

## 2026-12-07

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Doc. ep.9 "Como os Dinossauros Realmente Eram" (youtu.be/VExLg7onZdE, já no ar) com 9 cenas repetidas (reprovadas em todas as rodadas) | Antes de Nós | **voltou de outra forma** (nº 28 de 04/12 só cobria cenas com `acervo`): cenas de fóssil/museu/gravura SEM `acervo` e de bicho de hoje (komodo, pombo, aves) recebiam a época "Terra Mesozoica… museum skeletons; untouched wilderness" → esqueleto de museu no mato, reprovado sempre; + 3 cenas pediam "mouth closed", que o gerador ignora | kaggle_wan `_separar_epocas`: época própria para fóssil/museu/gravura e bicho atual; tira "museum/skeleton" da época das cenas vivas; REGRAS_FIXAS nº 29 (e90c816) | corrigido (causa) / refazer o doc = decisão do Eric |
| Estudo Cartas de Paulo Ep.5 (youtu.be/2aEt0hYNWFU) com 1 view em 13 h; capa = chão com corrente e pergaminho, sem pessoa | Mensageiro | capa fraca (mesmo padrão do Ep.4) | capa nova com prévia: prisioneiro escrevendo na cela com armadura ao lado (seed 21) | corrigido |
| Prévia de capa saiu com "*ARMADURA*" escrito com asteriscos | os dois | `capa_emocional`/`capa_youtube` só aceitavam * no começo da linha | * em qualquer ponto marca a linha e nunca é escrito (476834f) | corrigido |
| 2 disparos com `startup_failure` às 19h18–19h20 (Wan e Revisar prévias) e 1 "Revisar prévias" parado na fila há 5 h | os dois | falha do GitHub naquele horário (a produção do Short saiu pelo disparo seguinte) | observar | observação |
| Instagram 2207076 em todos os envios (9º dia; #436, #439, #442 novos em `fila-erro`) | Mensageiro | lado da Meta | conferir a conta no Meta Business Suite | proposta (repetida) |

## 2026-12-10

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Doc. ep.10 "Insetos Gigantes" (youtu.be/dhoPWTT12eI, já no ar) com 15 cenas repetidas e quase só floresta vazia no lugar do inseto/Arthropleura/anfíbio | Antes de Nós | **nova**: desde 09/12 o ModelScope recusa TODA geração de imagem ("not supported on the international site", testado com 3 modelos); Cloudflare sem cota → tudo caiu no Pollinations, que perde o bicho | kaggle_wan: ao ver esse erro, gera no Kaggle (mesmo Z-Image-Turbo) antes do Cloudflare/Pollinations; REGRAS_FIXAS nº 30 (b83a916) | corrigido (causa) / refazer o doc = decisão do Eric |
| Short "tumba de Alexandre" (#459, aguardando): cenas 2, 3 e 4 com a mesma imagem (carruagem) | Antes de Nós | mesma causa (mausoléu e sarcófago reprovados em todas as rodadas) | #459 recebeu `vetado`; refazer depois da correção | corrigido (causa) / refazer o Short |
| Capa do doc. ep.10 escura e borrada (silhueta do inseto) | Antes de Nós | mesma causa | prévia com 3 opções saiu igual (Pollinations) → não aplicada; trocar quando o Kaggle/Cloudflare gerar | pendente |
| Short isca dos insetos (#458, aguardando) tirado do doc. ep.10 | Antes de Nós | provavelmente com as mesmas cenas vazias | Eric conferir antes de aprovar | proposta |
| Instagram 2207076 em todos os envios (12º dia; #451, #456) | Mensageiro | lado da Meta | conferir a conta no Meta Business Suite | proposta (repetida) |
| Animação "Eles sabiam onde o Messias nasceria" (m4dyR6EibPs) 4 views em 34 h; Salmo 100 (uctM7L2GHgU) 2 views em 16 h | Mensageiro | ainda cedo / capa e título | observar amanhã | observação |

## 2026-12-10 (diretor) — Arca de Noé: 3 versões e o que cada uma ensinou
| problema | canal | causa | correção | status |
|---|---|---|---|---|
| arca desenhada como casa (telhado, janelas, palafitas) | Mensageiro | prompts diziam "rectangular ark" | regra "ARCA = BARCO" em REGRAS_FIXAS; prompts com casco curvo, proa e popa | corrigido |
| 48 de 78 cenas com vídeos genéricos do Pixabay (pôr do sol, floresta, mar) | Mensageiro | desde 16/11 o código força fundo_video=pixabay em tudo que não é novela | histórias narradas pedem "fundo_video":"imagens" | parcial (ver abaixo) |
| selo e título "Filme bíblico" sem ser filme | Mensageiro | padrão no código | padrão trocado para "História bíblica" | corrigido |
| com "imagens", a produção levou 3h e ~30 cenas saíram com A MESMA imagem | Mensageiro | cota diária grátis do Cloudflare (10.000 neurons) acabou no meio; 78 revisões Gemini deram 429 | PROPOSTA: história narrada usa "fonte_imagem":"modelscope" (Z-Image grátis, ~2000/dia) e no máximo ~60 cenas; o Revisor reprova imagem repetida | proposta |
| Short reenviado com 0 views | Mensageiro | reenvio do mesmo tema no mesmo dia | regra "NÃO REENVIAR O MESMO VÍDEO" | corrigido |
| vídeos iam ao ar sem ninguém olhar | todos | nenhum portão antes da publicação | Revisor de hora em hora + código só publica com "revisado" | corrigido |

## 2026-12-11 (diretor) — reserva de imagens na CPU do GitHub
- Teste isolado (teste-imagem-cpu.yml): SDXL-Turbo na CPU, ~55 s por imagem, qualidade melhor que o Pollinations anônimo (erra velas na arca e luzes modernas).
- DESLIGADA no mesmo dia: os termos do GitHub Actions vetam atividade sem relação com o software do repositório. Gerar imagens em massa ali repete o padrão que provavelmente levou ao banimento do Kaggle. Não religar sem decisão do Eric.
- A produção de teste (Durupinar, 16:17Z) terminou em 17 min sem usar a reserva: o ModelScope/Cloudflare atenderam.
| Prévias de capa do Designer (11/12) borradas e em close cortado (Salmo 91, Salmo 23, Primeira cidade) | os dois | ModelScope sem saldo + cota diária da Cloudflare esgotada → caiu no Pollinations | prévias reprovadas, nada aplicado; nova rodada às 00h10 UTC com a cota renovada | observação |
| Short "galinha do inferno" (#485): o dinossauro saiu como ave moderna (pássaro pousado, cabeça de águia) no gancho e na revelação | Antes de Nós | sem cota na Cloudflare e no Pollinations, a geração caiu num modelo fraco que lê "dinossauro com bico e penas" como pássaro | gancho passa a usar o acervo (reconstituição do Anzu); prompts com "chão, pernas escamosas, cauda de réptil, NÃO é ave moderna, não pousado"; vetado, redisparo amanhã | corrigido (roteiro) / observar dinossauros emplumados |
| Trocas de capa disparadas em sequência perdem o registro no historico.json (RQgcEFMWVOo em 12/12; 4 vídeos em 10/12) | os dois | redesenhar.yml: `git pull --rebase` em conflito no historico.json e o push desiste | registro readicionado à mão; Designer passa a esperar cada aplicação terminar antes da próxima (ou o workflow precisa de concurrency) | proposta |
| Rodada 2 das prévias (12/12 00h10 UTC, cota renovada) aprovada: Salmo 91 seed 42, Salmo 23 seed 7, Primeira cidade seed 42 — capa 200 e título 200 | os dois | — | aplicadas | corrigido |

## 2026-12-12

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Troca de capa perdeu o registro no historico.json de novo (RQgcEFMWVOo, 00h13 UTC) | os dois | **voltou** (proposta de 11/12): trocas disparadas juntas brigam no `git pull --rebase` e o push desiste | redesenhar.yml: no conflito, pega o histórico novo e readiciona a entrada (cópia em `$RUNNER_TEMP/redesenho.json`); testado com conflito simulado (436a677) | corrigido (causa) |
| Mesmo roteiro produzido várias vezes em 22 h: Durupınar 6x, Velociraptor 4x (#469–#484); depois disso Madagascar, galinha do inferno, César e Salmo 116 saíram do gerador fraco e foram vetados | Antes de Nós (e Mensageiro por tabela) | cada redisparo queima a cota grátis da Cloudflare e do Gemini; sem cota, tudo cai no Pollinations anônimo | REGRAS_FIXAS nº 31: no máximo 2 produções do mesmo roteiro por dia; com "Workers Paid plan" + "Pollinations 402" no log, redisparo só depois das 00h UTC | corrigido (instrução) |
| Raiz das cenas ruins dos últimos 4 dias: nenhum gerador de imagem bom com cota (ModelScope recusa desde 09/12, Kaggle sem login desde 10/12, Cloudflare grátis acaba cedo, Pollinations sem saldo) | os dois | falta de gerador | PROPOSTA (gasto): Cloudflare Workers Paid (~US$ 5/mês) — o código já usa a Cloudflare como 1ª reserva; ou renovar o token do Kaggle | proposta |
| Capa do doc. ep.10 "Insetos Gigantes" (youtu.be/dhoPWTT12eI) escura/borrada (pendente de 10/12) | Antes de Nós | gerada no Pollinations | capa nova com prévia (libélula gigante + piolho-de-cobra na mata, seed 21) | corrigido |
| Short duplicado da arca ainda no ar: 56G2DIkc5Bo (1 view) é cópia de pZ942PFHbdk (65 views), ambos de 10/12 | Mensageiro | reenvio de 10/12 (as outras cópias já saíram da lista pública) | ocultar/apagar = decisão do Eric | proposta |
| Prévias conferidas: capas da oração "Sem paz em casa?" e do doc. Madagascar ok; defeitos das cenas (pássaro no lugar do dinossauro, raptor-lobo, corda repetida, crânio humano, casas de hoje) já vetados pelo Revisor (#476, #480–#483, #485) | os dois | — | nada a fazer além do veto | observação |
| Templos greco-romanos de mármore ao fundo das cenas de Nazaré/Belém (#496, aprovado com ressalva) | Mensageiro | `epoca_imagem` único citava "marble temples of imperial Rome" junto com a Galileia | MANUAL_ANIMACAO: `epoca_imagem` por cena quando a história alterna lugares | corrigido (instrução) |

## 2026-12-14

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Short isca "Se você está atravessando uma dor que não entende" publicado 2x (youtu.be/LFT3j9UjZxc em 13/12 e youtu.be/4XGLyr99g9Q em 14/12), apontando para um estudo (Cartas de Paulo Ep.7) vetado nas duas vezes | Mensageiro | **voltou** ("não reenviar", 10/12): cada redisparo do estudo gera isca novo com o mesmo título; a fila pulava título repetido só no `montar`, e o Revisor põe "fila" direto | `estudio/publicar.py` recusa título já publicado (comenta e marca "vetado"); REGRAS_FIXAS nº 32 (isca só depois do longo) | corrigido (causa) / apagar 4XGLyr99g9Q = decisão do Eric |
| 4 de 6 produções do dia vetadas (doc. T-Rex 39/78 cenas repetidas; Cartas de Paulo Ep.7; José no Egito; Short pterossauro) e a galinha do inferno saiu com 3 imagens repetidas 3x cada (youtu.be/4F1a8u3Y_1I) | os dois | **voltou** (nº 30/31): ModelScope "insufficient balance", Cloudflare grátis sem cota, Pollinations 402, Kaggle sem login desde 10/12; 3 redisparos juntos às 09h45 brigaram pelo pouco saldo | Revisor já pôs corte de >1/3 de cenas repetidas e trava de repetição (12b8464, 34f58fc, 5498f04); REGRAS_FIXAS nº 33 (uma produção por vez, longo primeiro) e ordem em `pautas/redisparar.txt` | corrigido (instrução) |
| Raiz: nenhum gerador de imagem com cota | os dois | 5º dia seguido | PROPOSTA (repetida, agora urgente — sem ela, o corte de >1/3 vai deixar dias sem vídeo): renovar o token do Kaggle **ou** Cloudflare Workers Paid (~US$ 5/mês) | proposta |
| Rotinas do dia incompletas: estudo bíblico e 2º vídeo do Antes de Nós não saíram (vetados) | os dois | mesma causa | 6 roteiros na fila de redisparo de amanhã | observação |
| Instagram 2207076 (#492, #496) e erro 500 da Meta (#467) | Mensageiro | lado da Meta (16º dia) | conferir a conta no Meta Business Suite | proposta (repetida) |
| Capas conferidas: oração "Ore pela família neste Natal" (#502, na fila), "Ele não foi embora" (Emanuel, no ar) e "Mãe, descansa" — ok; oração das mães com 7 views em 18 h | Mensageiro | ainda cedo; capa boa | observar | observação |

## 2026-12-16

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Doc. ep.12 "O T-Rex de Verdade" (youtu.be/MZ_XzbFjDd0, no ar) com 14 cenas repetidas; reprovações: pedestal/placa de museu ao lado do T. rex vivo, casas e postes ao fundo | Antes de Nós | **voltou** (nº 29 de 07/12 não bastou): `_separar_epocas` mandava 41 cenas de bicho VIVO para a época de museu porque o prompt dizia "massive deep skull" (anatomia) e "no museum display base" (negação); e "no houses, no roads, no power lines" da `epoca_imagem` virava casa/poste (o Z-Image não entende negação) | kaggle_wan: ignora negações e "skull" de bicho vivo ao separar épocas (41→24 cenas de fóssil no T. rex; o doc. 13 do megalodonte teria 4 tubarões vivos no museu); `_tirar_obras` tira "no houses/roads/museum/pedestal…" de prompt e época e põe "pristine uninhabited land"; REGRAS_FIXAS nº 35 | corrigido (causa) / refazer o doc = decisão do Eric |
| Short do pterossauro (#519) vetado: cenas 7 e 8 reprovadas em todas as rodadas (vilarejo ao fundo), estrada asfaltada, pterossauro virou dinossauro | Antes de Nós | mesma causa ("no houses, no towns" na época) + reserva Cloudflare | mesma correção; Revisor já vetou | corrigido (causa) |
| Capa do estudo Cartas de Paulo Ep.7 (youtu.be/2ukwLoBO-Lo): só um espelho e um pergaminho na mesa; 9 views em 9 h | Mensageiro | **voltou** (Ep.4 e Ep.5 já trocados pelo mesmo motivo): o roteirista escreve `capa_prompt` de objeto | REGRAS_FIXAS nº 36 (estudo = gente com a emoção do tema); capa nova aplicada (casal do 1º século no chão de pedra com a carta, seed 7; a 1ª prévia com "oil lamp light" desenhou lampião moderno de vidro — luz de porta resolveu) | corrigido |
| Instagram 2207076 em todos os envios (#515, #523; 18º dia) | Mensageiro | lado da Meta | conferir a conta no Meta Business Suite | proposta (repetida) |
| Conferidos sem defeito: capas da oração "Sem forças? Deus te guarda" e do T. rex; prévias de "Jesus na cruz: pernas" (#523, no ar) | os dois | — | — | observação |

## 2026-12-18

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Animação "Moisés bateu na rocha duas vezes" (17/12) pronta e perdida; ninguém refez | Mensageiro | a conexão caiu ao mandar a legenda ao Telegram e derrubou a produção (a correção de 30/11 só protegia o envio do vídeo) | `publicador.telegram_mensagem` tenta 3x e nunca derruba nada; refeita em 18/12 (#539, 12 cenas próprias, sem repetição), espera o Revisor | corrigido (causa) |
| Short do Atrociraptor falhou na narração | Antes de Nós | a voz do Edge cortou a conexão (close code 1006) e o canal só tem uma voz, sem nova tentativa | `narrador.py`: 4 tentativas por voz, com espera; refeito (#538), espera o Revisor | corrigido (causa) |
| No #538, a cena 4 ("solto no chão", Canadá) saiu como um osso em base de museu | Antes de Nós | `acervo` com nome de LUGAR sem foto virava "peça de museu" | `kaggle_wan.py`: paisagem sem foto no acervo usa o prompt do roteiro | corrigido (causa) / ressalva para o Revisor |
| Capas escurecidas em cima do rosto/bicho e claras atrás do texto | os dois | véu girado para o lado errado em `capa_youtube` e `capa_emocional` desde novembro (`rotate(90)`) | `rotate(-90)`: escuro atrás do texto, assunto iluminado; vale para as próximas capas | corrigido (causa) |
| Capa do doc. "O Espinossauro Nadava?" (youtu.be/dwikBjzXbac): texto por cima da cabeça do bicho | Antes de Nós | bicho virado para a esquerda | capa nova (nadando, cabeça à direita, seed 42); REGRAS_FIXAS nº 37. Prévia de frente recusada: focinho de T-Rex | corrigido |
| Cenas repetidas/genéricas em "José fugiu para o Egito" (#535: Herodes 3x, estrada 2x) e "Davi e a água" (#536: colina 2x, água no lugar da cruz), ambos no ar | Mensageiro | Cloudflare sem cota → Pollinations anônimo (fraco) vinha ANTES do ModelScope, que voltou a ter saldo | `visual.gerar_uma`: Cloudflare → ModelScope → Pollinations | corrigido (causa) |
| Vídeo VETADO (#467, "Um bebê já pulou por ele", cidade moderna na cena 2) foi ao ar no Instagram em 18/12 (instagram.com/reel/DhFKp6et7Gd) | Mensageiro | o reenvio automático do Instagram ignorava a etiqueta "vetado" | `publicar.py` recusa vetado/rejeitado; o reenvio também os pula | corrigido (causa) / apagar o Reel = decisão do Eric |
| Reenvio do Instagram sempre cancelado por tempo (40 min) | Mensageiro | a lista tinha vetados e vídeos com mais de 14 dias (artefato expirado) | filtro por etiqueta e idade: de ~18 para 7 vídeos | corrigido |
| Instagram 2207076 continua, mas agora parte passa na repetição (#467, #515, #535 saíram em 18/12) | Mensageiro | lado da Meta | manter o reenvio; conferir a conta no Meta Business Suite | proposta (repetida) |
| Short do Vividavenatrix (#537): crânio humano e garra solta | Antes de Nós | já tratada pelo Revisor em 18/12 | 1º da fila de redisparo de 19/12 (pautas/redisparar.txt) | observação |
| Não há registro da auditoria de 17/12 neste arquivo (por isso o Moisés passou batido) | — | a execução de 17/12 não deixou seção aqui | a auditoria passa a conferir também as falhas desde a última seção registrada, e não só 24 h | observação |
| Conferidas sem defeito grave: capas das orações dos Salmos 121, 63 e 32; títulos e horários do dia; sem duplicados | Mensageiro | — | — | observação |

## 2026-12-21

Auditoria desde 19/12 (não há seção de 19 e 20/12): 128 execuções, nenhuma falha; 12 produções, 9 publicadas, 4 vetadas pelo Revisor (doc. 15 pterossauros 2x com o isca, Bicharracosaurus 1ª versão — refeito e no ar).

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Short isca da oração vai ao ar ~35 h ANTES da oração (#542→#541, #552→#551, #558→#557), com o post "a oração completa está logo abaixo" apontando para nada | Mensageiro | REGRAS_FIXAS nº 32 (14/12) só estava no texto: o Revisor põe "fila"/"revisado" de manhã e a fila publica, enquanto a oração espera a vaga das 23h30 (há 1 oração de folga na frente) | `publicar.py` (`longo_da_isca`): isca com o longo aberto não sai e fica na fila; longo vetado → isca vetado; `fila_publicacao.py` não deixa o isca em espera ocupar a vez do canal; nº 32 atualizada | corrigido (causa) |
| Instagram 2207076 em todos os envios (#554, #556, #561; ~5 tentativas por vídeo/dia) | Mensageiro | lado da Meta (23º dia) | conferir a conta no Meta Business Suite | proposta (repetida) |
| Shorts duplicados 4XGLyr99g9Q e 56G2DIkc5Bo (propostas de 12 e 14/12) | Mensageiro | — | ficaram privados em 20/12 (Visibilidade de vídeos, pelo Eric) | resolvido |
| "Feliz Natal #fé #deus #jesus #jesus…" (youtu.be/E37b4_hgEoE, 20/12 23h01) com 0 views em ~20 h | Mensageiro | não saiu da esteira (sem Issue/roteiro) — envio manual? | só observar; hashtag repetida no título | observação |
| Conferidas sem defeito: capas das orações "Seu filho preocupa?" (no ar) e "Dá tempo, volte" (#557); prévias do Salmo 72, Davi (#561), Bicharracosaurus (#559) e Haolong (#560) — ressalvas já anotadas pelo Revisor (chifre em V, acácias, espinhos como crista) | os dois | — | — | observação |

## 2026-12-23

Auditoria desde 21/12 (não há seção de 22/12): nenhuma execução com falha; 9 produções (22–23/12), todas publicadas no YouTube ou na fila. Capas conferidas: doc. 16 saurópodes, doc. 15 pterossauros, orações Salmo 25 e Salmo 131 — ok.

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Doc. 16 "O Maior Dinossauro do Mundo Vivia na Água?" (youtu.be/OiewDsO0fXo, no ar) com elefante (cenas 42/43) e baleia-jubarte (78) num lago do Cretáceo, no meio dos dinossauros | Antes de Nós | cenas de comparação `v:` ("elephant walking slowly") ganham do `montar_documentario.py` o prompt "…, Cretaceous"; vídeo do banco reprovado → imagem gerada com a época pré-histórica; `_separar_epocas` não conhecia girafa/elefante/baleia/garça e ainda via "Cretaceous" no prompt | `kaggle_wan._separar_epocas` decide pelo `busca_video` e conhece os bichos de comparação (doc 16: 9 cenas, doc 15: 4 cenas passam a "bicho de hoje"); `montar_documentario` não põe mais a época nessas cenas; REGRAS_FIXAS (23/12) — commit 4515c0b | corrigido (causa) / refazer o doc 16 = decisão do Eric |
| Doc. 16: cena 64 com caracóis num prato (Pixabay) e dentes de terópode nas cenas 65/66/74 | Antes de Nós | já anotado pelo Revisor (#571) e regra de 23/12 em REGRAS_FIXAS | — | observação |
| Instagram 2207076 em TODOS os envios de 22–23/12 (#566, #568, #573 e outros 10 em fila-erro); em 18/12 parte passava na repetição, agora nenhum | Mensageiro | lado da Meta (25º dia) | conferir a conta no Meta Business Suite | proposta (repetida) |
| Shorts com views quase zero após 2 dias: "Os magos deram ouro…" (rAJSMOCt-jQ, 3 views) e "Davi nem foi chamado pelo pai" (om6tGd3WnaE, 8 views), enquanto os vizinhos têm 140–600 | Mensageiro | não deu para saber daqui (sem acesso ao estado do vídeo) — pode ser não listado/restrito | conferir no YouTube Studio se estão públicos | proposta |
| Prévias conferidas sem defeito novo: Adão e Eva (#573), Salmo 57 (#568), Rute (#566), Jiangzhousaurus (#574), Lewisuchus, orações Salmo 25/131 | os dois | — | — | observação |

## 2026-12-25

Auditoria desde 23/12 (24–25/12): 9 produções, nenhuma falha; todas revisadas e publicadas no YouTube ou na fila. Capas conferidas: doc. 17 Aves do Terror, orações Salmo 96 e Salmo 98; prévias de todas as 9 produções.

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Orações de Natal fora do dia: na véspera (24/12) saiu a oração comum do Salmo 25; "Hoje nasceu o Salvador… noite de Natal" (Salmo 96, youtu.be/atIqpMMIIzA) saiu 25/12; "no dia de Natal" (Salmo 98, #581) vai sair 26/12 | Mensageiro | a oração feita de manhã só vai ao ar na noite seguinte (sempre há 1 oração revisada esperando) e o publicador das 20h31 pega a mais antiga; a regra "data: DD/12 só nesse dia" valia para o dia do ROTEIRO | REGRAS_FIXAS (bloco Natal): "data" = dia de ir ao ar, roteirizar na véspera; publicador escolhe a oração do dia; data vencida → "Título novo:" sem data. Pauta do Salmo 90 (31/12) marcada "roteirizar em 30/12" | corrigido (instrução) — vale já para o Ano Novo |
| Reenvio do Instagram cancelado por tempo de novo (25/12 20h00, 15 Issues) | Mensageiro | **voltou** (18/12): com o 2207076 em todos os envios a lista cresceu de 7 para 15 | `reenviar-instagram.yml`: limite 60 min e pausa de 20 s entre Issues | corrigido (causa) |
| Templo de Herodes desenhado como templo GREGO (colunas dóricas, frontão) e "rolinhas" como pombos de cidade em "Maria e José não tinham um cordeiro" (youtu.be/UzIxEGUkiY0, no ar) | Mensageiro | prompt "temple" sem descrição; o controle reprovou a cena 11 duas vezes e deixou passar | REGRAS_FIXAS (25/12): descrição do Templo de Herodes e das rolinhas para os prompts | corrigido (instrução) |
| Capa e ~20 cenas do doc. 17 (youtu.be/a-tBRzHdiSc): a "ave do terror" parece urubu/avestruz (cabeça pequena, bico fino) | Antes de Nós | o gerador não conhece a ave; prompt sem a anatomia | REGRAS_FIXAS (25/12): descrição anatômica e palavras proibidas. Tentei capa nova com prévia (3 seeds): o gerador desenhou o mesmo urubu, virado para o lado do texto — pior que a atual, **não apliquei** | corrigido (instrução) / capa mantida |
| Instagram 2207076 em todos os envios (#580, #585 e mais 13); só 1 passou na repetição (#523) | Mensageiro | lado da Meta (27º dia) | conferir a conta no Meta Business Suite | proposta (repetida) |
| Shorts com poucas views (rAJSMOCt-jQ 3, om6tGd3WnaE 8, z9ON9jZZrM4 6) | os dois | conferido pela API (status-video): todos públicos, processados, sem restrição nem "para crianças" — não é erro, é o algoritmo | proposta de 23/12 encerrada | observação |
| Conferidas sem defeito novo: capas Salmo 96 e 98; prévias Salmo 31, "Jesus nasceu em 25/12?", Titanossauro (ressalva da vértebra já anotada pelo Revisor), Willard e T. rex 36 graus | os dois | — | — | observação |

## 2026-12-29 (diretor)
| problema | canal | causa | correção | status |
|---|---|---|---|---|
| 3 dias sem nenhuma produção (26–29/12) | os 2 | as tarefas agendadas do Claude pararam de disparar sozinhas (nenhuma execução registrada); os crons do GitHub continuaram | disparo manual das rotinas; cada tarefa salva de novo com o mesmo horário, e o Revisor voltou a disparar sozinho às 14h43Z | corrigido |
| ninguém percebeu a parada por 3 dias | os 2 | todo alarme dependia das próprias tarefas do Claude | .github/workflows/vigia-producao.yml: cron do GITHUB, todo dia às 14h07, avisa o Eric no Telegram se passar 20 h sem produção | corrigido |

## 2026-12-30

Auditoria desde 29/12: nenhuma execução com falha; 5 produções (29–30/12). Publicados: doc. "Os Monstros do Mar" + isca, Shorts Joaquinraptor, Diadectes, Adão e Eva (maçã), Ano novo de Deus, Jesus carpinteiro, orações Salmo 98 e Salmo 112. Prévias conferidas: Diadectes, Jesus carpinteiro, oração Salmo 90 (capa "Última noite, entregue seu ano") — ok.

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Oração de Natal no ar em 29/12, 4 dias depois: "Se Hoje É Difícil Agradecer, Ore Isto Neste Natal" (youtu.be/x0rOCMZ06g4, #581) | Mensageiro | **voltou** (25/12): a regra "data vencida → Título novo" e "publicar a oração do dia" estava só nas instruções e o publicador das 20h31 pôs "aprovado" na mais antiga sem trocar o título | `publicar.py` (`trava_data_oracao`): oração com data no título só sai no dia; a oração revisada do dia passa na frente (testado: em 31/12, se aprovarem o Salmo 86 #592, sai o Salmo 90 "última noite do ano" #597); REGRAS_FIXAS (bloco Natal) | corrigido (causa) / trocar o título do vídeo já no ar = decisão do Eric |
| Short Crosspelta vetado 2x (#600 terópode, #601 ceratopsiano); Antes de Nós teve só 1 Short em 30/12 | Antes de Nós | o gerador não conhece anquilossauro; Revisor já corrigiu prompts e controle (3f2c123, dace74f) e não redisparou | — | observação |
| Instagram 2207076 em todos os envios (#599 e 10 Issues em fila-erro) | Mensageiro | lado da Meta (32º dia) | conferir a conta no Meta Business Suite | proposta (repetida) |
| Ressalvas da oração Salmo 90 (#597): cena "deserto" com coqueiros e grade de barco na cena 41 | Mensageiro | já anotadas e corrigidas pelo Revisor (filtro de barco) | — | observação |

## 2027-01-01

Auditoria desde 30/12 (31/12 e 01/01): 10 produções, nenhuma execução com falha. Publicados: doc. 19 "As Placas do Estegossauro" + Short-teaser, Shorts Praearcturus e Caiuajara, Salmo 3 e Salmo 118 narrados, Salomão e a flor, Josué no Jordão, orações Salmo 90 (31/12, no dia certo) e Salmo 86 (01/01). Capas conferidas: doc. 19, orações Salmo 147 e Salmo 3; prévias das 10 produções. Antes de Nós 2 vídeos/dia nos dois dias.

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Capa do doc. 19 (youtu.be/FBobbxLMh3E, no ar) com estegossauro de CABEÇA DE HADROSSAURO (focinho de pato, pescoço alto) | Antes de Nós | as 3 tentativas foram reprovadas por anatomia, mas `_capa_tentativas` só considerava grave deformidade/texto/moderno e usou a t0 como "reserva de defeito leve" | `kaggle_wan.py` (GRAVE_ANATOMIA): no documentário, bicho errado/híbrido não vira reserva e a capa sai da `cena_capa` (já aprovada na revisão) — commit 8739755; REGRAS_FIXAS 01/01 (enquadrar as placas, esconder a cabeça). Prévia com 3 seeds (redesenhar 53225964568): mesma cabeça e texto sobre o bicho — **não apliquei**, capa mantida | corrigido (causa) / capa mantida |
| Fila de orações com 2 de folga (Salmo 147 #604 e Salmo 3 #611 esperando; a do dia 29/12 saiu só em 01/01) | Mensageiro | produz 1 por dia e publica 1 por dia; a folga subiu de 1 para 2 | só observar; tema com data precisa roteirizar 2 dias antes | observação |
| Instagram 2207076 em todos os envios (#599, #603, #610, #613 e mais 10 em fila-erro) | Mensageiro | lado da Meta (34º dia) | conferir a conta no Meta Business Suite | proposta (repetida) |
| Tema "afastou de Deus" pela 4ª vez em um mês (Shorts 04/12 e 05/12, longo 30/11, oração Salmo 86 em 01/01) | Mensageiro | pauta sem checar repetição recente | observar; a oração teve isca com 930+ views antes, então não é defeito grave | observação |
| Conferidas sem defeito novo: capas "Coração partido? Ore comigo" e "Deus é escudo ao seu redor"; prévias Praearcturus, Caiuajara, teaser do estegossauro (#609 vetado e refeito pelo Revisor), Josué, Salomão | os dois | — | — | observação |
