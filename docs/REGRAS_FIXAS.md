# Regras fixas do canal Mensageiro de Fé — decisões do Eric (valem para TODO roteiro e vídeo)

Antes de produzir qualquer vídeo, confira item por item. Se algum não for cumprido, NÃO produza.

## Imagem e animação
1. **Nenhum rosto, de ninguém** (Jesus, Maria, discípulos, servos, convidados, anjos). O vídeo deforma rostos.
2. **Pessoas não são o assunto da cena.** No máximo: mãos/braços em close, ou figuras minúsculas ao longe.
   Nada de "homem de costas", "mulher de véu", "casal", "discípulos" como figura principal — foi isso que gerou
   rostos e personagens virando para a câmera.
3. Nos prompts de imagem NÃO escreva "no people", "nobody", "silhouettes" (o gerador desenha gente quando lê
   essas palavras); descreva só o lugar e os objetos. A história é contada por **objetos e ambiente**: potes, mesa, lamparinas, pães, redes, barco, água, porta, estrada,
   céu, luz. Falas de personagens aparecem com uma imagem de ambiente/objeto ligada a elas.
4. **Nada moderno**: sem vidro, garrafa, taça, luz elétrica, construção moderna. Só barro, pedra, madeira, tecido.
5. Movimento só do ambiente: fogo, luz, água, vento em tecidos e folhas, câmera lenta. Nada de gente se mexendo.
6. Estilo das animações (aprovado 07/11): **cinematográfico realista**, planos abertos e altos, luz volumétrica,
   figuras minúsculas ao longe, arquitetura certa da época. Nunca "cartoon" infantil, objetos com rosto ou mascotes.
   Se um clipe continuar com defeito depois de refeito, ele é trocado pela imagem aprovada com zoom lento.

## Roteiro
7. História com contexto: onde, por que importava na época, falas do texto bíblico, detalhes concretos, virada,
   significado para "você". Nada inventado; versículos conferidos na web.
8. Animações: 8–12 planos, 100–150 palavras, cada plano 6–17 palavras.
9. Narração natural (sem aceleração), legenda palavra a palavra, música baixa, assinatura "MENSAGEIRO DE FÉ",
   selo da série quando houver.

## Processo
10. Nada é publicado sem a aprovação do Eric (etiqueta "aprovado" na Issue). A rotina diária produz sozinha, mas só
    depois de o roteiro passar pelo validador abaixo.
11. Rodar `python ferramentas/validar_animacao.py roteiros_animados/<arquivo>.json` — tem que dar OK.

## Títulos dos Shorts (dados do canal, 17/11)
12. Shorts de história/curiosidade bíblica têm mediana de 456 views; orações curtas, 173; títulos abstratos de 2–4
    palavras ("Terei confiança", "Pausa no meio do dia", "Coragem não é não ter medo") ficaram com 3–7 views.
    Todo título de Short precisa ter **uma pergunta, um fato surpreendente ou uma história com personagem**
    (ex.: "O diabo citou o Salmo 91 para Jesus", "O pão dos pobres nas mãos de Jesus", "Para quem está esperando
    uma resposta de Deus"). Nunca título abstrato curto, nunca só hashtags/emoji.
13. Volume: no máximo 3 Shorts por dia no YouTube do Mensageiro, todos no formato acima. Qualidade > quantidade.

## Ponte Short → vídeo longo (decisão do Eric, 17/11)
14. O vídeo longo do dia é, sempre que possível, a **versão completa do tema de um Short que já funcionou**
    (fila em pautas/pontes.txt). O título do longo retoma o gancho do Short, e a Issue/Telegram lembram o Eric de
    ligar o Short ao longo em "Vídeo relacionado".

## Shorts e Short isca — retenção (estudo do Eric, 18/11)
15. **Gancho no 1º segundo, dito E escrito na tela:** 5–10 palavras com o fato surpreendente ou a dor, nunca saudação
    ("Olá", "Você sabia…?" genérico, nome do canal). A maioria assiste o começo sem som: o gancho precisa estar no
    `gancho_tela`/texto do topo com as mesmas palavras.
16. **Primeira imagem = a mais forte** do vídeo (movimento ou rosto/emoção), nunca paisagem parada de abertura.
17. **Entrega antes do fim:** a resposta prometida chega até ~70% do tempo; a última frase **volta para o começo**
    (loop: quem chega ao fim quer ver de novo) ou abre a pergunta que o vídeo longo responde.
18. **Short isca — Mensageiro (decisão do Eric, 23/11):** o trecho é a frase de CONSOLO mais forte da oração, falando
    direto com a pessoa ("Se você está esperando uma resposta de Deus, ouça isto…"), 12–45 palavras; título e
    `texto_topo` no mesmo tom ("PARA QUEM ESTÁ ESPERANDO"). NADA de mistério ("o detalhe que ninguém percebe",
    "a palavra escondida"): rendeu 10–100 views contra ~1.000 dos Shorts de consolo. Antes de Nós: continua laço aberto.
19. **Uma chamada só no fim**, curta ("Siga para a parte 2", "A oração completa está no vídeo abaixo").

## Lições do controle de qualidade (rotina "Melhoria contínua") — valem para os DOIS canais
20. **`referencia` é curta (até ~60 caracteres) e só para versículo** ("Marcos 4:39"). Ela aparece ESCRITA na tela
    nos últimos 3 s. Nos Shorts do Antes de Nós deixe `"referencia": ""`: nota científica, espécie, formação e
    DOI vão em `fontes`/`legenda`. (29/11: Nyana e Tromerosaurus foram ao ar com um paredão de texto cobrindo a
    última cena. O código agora barra, mas não escreva assim.)
21. **Prompt de imagem sem negações de gente:** nada de "no people", "no hands", "nobody" em `prompt_imagem` nem em
    `epoca_imagem` — o gerador não tem prompt negativo e DESENHA o que foi citado (29/11: pessoinhas de calça jeans
    e mãos segurando objetos em 2 Shorts de dinossauro). Descreva só o que DEVE aparecer ("the animal alone in
    untouched wilderness"). Bicho com "tiny arms" é normal: o código já não trata como cena de mãos.
22. **Vídeo do banco (Pixabay) agora é conferido por imagem** (pessoa, prédio, trator, fio, texto → sai e vira
    imagem gerada). `busca_video` deve ser natureza/objeto simples ("stone wall", "candle flame"), nunca ofício ou
    lugar habitado ("leather tools" trouxe um homem com lenha; "prison stone wall", um prédio gótico).
23. **Short isca de canal sem banco de vídeos (30/11):** "E Se…?" (desenho), Antes de Nós (reconstituição) e qualquer
    roteiro com `fundo_video: "imagens"` NÃO usam Pixabay/Pexels no Short isca — o código agora só usa as imagens
    próprias (antes saía praia e nuvem real num desenho). No documentário, só a cena com `busca_video` vai ao banco.
24. **Cena que descreve lugar construído (casa, pátio, rua, sinagoga) sem `busca_video` cai em paisagem aleatória do
    Pixabay** (30/11: "casas de pedra negra com pátio" virou pernas de calça e tênis numa trilha). Nesses roteiros,
    marque a cena com `"sem_banco": true` para usar a imagem gerada (não use `reconstituicao` fora do Antes de Nós: liga o modo "bicho sozinho"); o revisor agora olha também o meio do clipe.
25. **Vídeo com defeito conhecido recebe o label `vetado` na hora (02/12).** Animações e salmos agora entram
    sozinhos na fila; a fila e o publicar.yml pulam Issues com `vetado` (antes não pulavam: o Short da sogra de Pedro,
    #395, foi ao ar em 01/12 com as pernas de calça jeans que a revisão de 30/11 tinha apontado). Quem achar o defeito
    (revisão de prévias, melhoria contínua, produtor) põe `vetado` — não basta escrever "Eric deve reprovar".
26. **Cena de lugar ou objeto feito pelo homem sem `busca_video` agora vai SEMPRE para imagem gerada (04/12).** O Short
    de Pedro na prisão (#422) saiu com lua, nuvem e céu do Pixabay em 9 de 12 cenas (porta, cela, correntes, rua,
    cenáculo) — a nº 24 pedia `sem_banco` e o roteiro não marcou. O código agora detecta sozinho (porta, cela, rua,
    casa, sala, muro, mesa, templo, Jerusalém…). Paisagem pura (mar, monte, campo, céu) continua no banco.
27. **Antes de Nós — ferramenta de pedra (04/12):** nunca escreva "hand axe"/"axe" no prompt: o gerador desenha
    machadinha de cabo em T (Short do Kalahari, youtu.be/Pt86uFTBG20, saiu assim). Escreva "almond-shaped palm-sized
    flaked stone biface, no handle" (o código já troca, mas escreva certo). `acervo` com 2–3 palavras ESPECÍFICAS
    ("Acheulean handaxe", "fossil camel skull"); busca genérica ("stone tools Africa") trouxe gravura de martelos de ferro.
28. **Cena de museu (`acervo`) que não achar peça vira imagem gerada DE MUSEU (04/12).** Antes ia com a época
    "natureza selvagem" e era reprovada em todas as rodadas → imagem repetida (camelo vampiro, cenas 7 e 8). Mesmo
    assim, no máximo 2 cenas de museu por Short; o resto mostra o animal vivo ou o fóssil na rocha onde foi achado.
29. **`epoca_imagem` do roteiro fala SÓ do mundo vivo; fóssil, museu, gravura e bicho de hoje são cenas à parte (07/12).**
    O doc. ep.9 dos dinossauros (youtu.be/VExLg7onZdE) saiu com 9 cenas repetidas: a época dizia "Mesozoic Earth…
    fossils in rock and museum skeletons; untouched wilderness" → o gerador espalhou esqueletos de museu no mato e o
    revisor reprovou o museu em toda cena. Nunca ponha "museum/skeleton/fossil" na `epoca_imagem`. O código agora dá
    época própria a cena de fóssil/museu/gravura e a bicho atual (dragão-de-komodo, pombo, ave). E não peça detalhe que
    o gerador ignora ("mouth closed", "lips covering teeth", "beside a hawk"): 3 cenas caíram só por isso. Mostre o
    bicho inteiro em ação simples; o detalhe fica na narração.
30. **Desde 09/12 o ModelScope recusa toda geração de imagem ("not supported on the international site") (10/12).**
    O doc. ep.10 dos insetos (youtu.be/dhoPWTT12eI) saiu com 15 cenas repetidas e quase só
    floresta vazia: tudo caiu no Pollinations, que perde o bicho pequeno no meio da mata. O código agora gera no Kaggle
    (mesmo Z-Image-Turbo) quando o ModelScope recusa. No roteiro do Antes de Nós: o `prompt_imagem` COMEÇA pelo bicho,
    grande no quadro ("a giant Arthropleura filling the frame, crawling on a log"), nunca "macro close-up of the legs"
    nem bicho minúsculo na paisagem. Se o log da produção disser "reserva Kaggle falhou", avise no relatório.
31. **No máximo 2 produções do MESMO roteiro por dia; sem cota, o redisparo espera a virada (12/12).** Entre 10/12
    18h e 11/12 16h o Short da "arca" de Durupınar foi produzido 6 vezes e o do Velociraptor 4 (#469–#484): cada
    rodada gasta a cota grátis de imagens (Cloudflare) e de revisão (Gemini), e o doc. de Madagascar e o Short da
    "galinha do inferno", que vieram depois, saíram do gerador mais fraco (casas de hoje, dinossauro como pássaro) e
    foram vetados. Antes de redisparar, olhe o log da última produção: se tiver "Workers Paid plan" (Cloudflare sem
    cota) E "Pollinations sem saldo (402)", NÃO redispare no mesmo dia — anote em `pautas/redisparar.txt` para depois
    das 00h UTC, quando a cota renova. ("Kaggle falhou (token vencido?)" aparece em toda produção desde 10/12 e sozinho
    não impede.)
32. **Short isca só vai para a fila depois que o vídeo longo dele for ao ar (14/12).** O isca "Se você está
    atravessando uma dor que não entende" (Cartas de Paulo Ep.7) foi publicado 2x (#500 em 13/12 e #508 em 14/12)
    porque cada redisparo do estudo gera um isca novo com o mesmo título, e o longo foi vetado nas duas vezes (o isca
    ficou apontando para um vídeo que não existe). Revisor: se o longo foi vetado, o isca recebe "vetado" junto; se o
    título do isca já saiu, não ponha "fila". O código (`estudio/publicar.py`) agora recusa título já publicado.
    **21/12 (melhoria contínua):** a regra não era cumprida nas orações: o isca saía de manhã e a oração só na noite
    seguinte (~35 h depois: #542, #552, #558), com o post dizendo "a oração completa está logo abaixo". Agora o código
    segura: isca com o longo ainda aberto fica na fila e sai na 1ª rodada depois do longo; longo vetado → isca vetado.
    Revisor pode pôr "fila" no isca normalmente.
33. **Uma produção de imagens por vez; doc. longo primeiro (14/12).** Às 09h45 UTC o Revisor redisparou 3 roteiros
    juntos: o Short da galinha gastou o saldo do ModelScope ("insufficient balance") e o doc. do T-Rex, ao mesmo
    tempo, caiu no Pollinations (39 de 78 cenas repetidas, vetado). Depois da virada (00h UTC): dispare o roteiro mais
    importante (doc. longo / estudo) sozinho, espere terminar, e só então o próximo. Com 3 ou mais produções vetadas
    no dia por falta de gerador, pare os redisparos e anote em `pautas/redisparar.txt`.
34. **Nunca peça animal ASSADO, cozido ou servido; mostre o bicho VIVO e inteiro (16/12).** No #522 ("Jesus na cruz:
    por que não quebraram as pernas dele?") o "whole roasted lamb" virou um frango/peru assado na cena "não quebrem
    osso algum do cordeiro" — a ponte do vídeo. O gerador transforma qualquer carne assada em ave. Para cordeiro
    pascal, sacrifício ou banquete, peça o cordeiro vivo ("a living young white lamb ... its four thin legs clearly
    visible") ao lado do fogo, do pão ázimo e das ervas; o "assado" fica só na narração.
35. **Não escreva "no houses / no roads / no museum / no pedestal" nos prompts nem na `epoca_imagem` (16/12, melhoria
    contínua).** O gerador (Z-Image) não entende negação: a palavra vira o objeto. O Short do pterossauro (#519) teve as
    cenas 7 e 8 reprovadas em todas as rodadas por casas e vilarejos ao fundo, e o doc. ep.12 do T. rex teve 14 cenas
    repetidas com pedestal/placa de museu ao lado do bicho vivo. Descreva só o que DEVE aparecer ("empty wild shore,
    only sand and conifer scrub"). O código agora tira essas negações e manda "pristine uninhabited land" no lugar;
    para bicho vivo não use a palavra "skull" sem dizer o que ele faz ("walking", "hunting").
36. **Estudo bíblico (Cartas de Paulo etc.): a capa mostra GENTE com a emoção do tema, nunca só um objeto (16/12).**
    Ep.4, Ep.5 e Ep.7 saíram com corrente, pergaminho e espelho sobre a mesa e ficaram abaixo de 10 views nas primeiras
    horas (Ep.4 e Ep.5 precisaram de capa nova). Preencha `capa_prompt` (inglês) com uma pessoa do 1º século vivendo o
    conflito do episódio (ex.: "a lonely old prisoner writing by lamp light in a stone cell"), sem nomes próprios,
    terminando com "no signs, no writing, no logos". Jesus nunca com rosto.
37. **Capa com bicho: a CABEÇA fica à direita e aponta para a direita, longe do texto (18/12, melhoria contínua).** Na
   capa do espinossauro, o bicho olhava para a esquerda e o "NADAVA?" cobriu pescoço e cabeça. No `capa_prompt` escreva
   "placed entirely at the far right side of the frame, head pointing to the right, the whole left half empty".

## CAPRICHO (pedido do Eric, 03/12) — vale para TODOS os roteiristas e produtores
O que vocês produzem vai ao ar sozinho, sem revisão humana. Antes de validar qualquer roteiro, releia tudo como um espectador exigente:
1. A 1ª frase prende em até 10–12 palavras e abre uma curiosidade ou toca uma dor concreta?
2. Cada cena tem uma imagem que mostra exatamente o que a narração diz naquele momento?
3. Existe alguma frase genérica sem conteúdo ("Deus é bom", "a ciência é incrível")? Troque por um fato concreto.
4. A promessa feita no começo é cumprida no fim?
5. Título e capa vendem a curiosidade (não um resumo nem uma aula), e a imagem da capa mostra o tema do título.
Se algum item falhar, corrija antes de produzir. É melhor 1 vídeo bom do que 2 fracos.

## DEZEMBRO = NATAL no Mensageiro (decisão do Eric, 07/12)
- As pautas (pautas/animacoes.txt e pautas/oracoes_longas.txt) começam com o bloco de Natal: use em ordem.
- Linha com "data: DD/12" só pode ser usada NESSE dia. Se hoje for o dia de uma delas, use-a antes de qualquer outra; se ainda não for, pule-a (deixe no arquivo) e use a próxima sem data.
- Visual de Natal bíblico: estábulo de pedra/caverna, manjedoura de madeira, lamparinas, céu estrelado do Oriente Médio, pastores ao longe. Nada de Papai Noel, neve, pinheiro, presentes embrulhados ou luzes modernas. Jesus (bebê ou adulto), Maria e José sem rosto visível.
- Capas de Natal: luz quente dourada + céu azul-noite; título fala com quem assiste ("Se Você Vai Passar o Natal Sozinho…").

## Antes de Nós — Shorts (experimento E2, 10/12)
A ÚLTIMA frase falada de todo Short do Antes de Nós é a promessa do canal, curta: "Se inscreva: todo dia um segredo da pré-história." (pode variar as palavras, nunca a promessa). Shorts têm ~1.000 views mas convertem 3x menos que os do Mensageiro, que fecha com promessa diária.

## Antes de Nós — Shorts: "dinossauro" no título (experimento E7, 13/12)
Todo título de Short do Antes de Nós tem a palavra "dinossauro(s)". Se o bicho não é dinossauro, ancore no tempo: "da época dos dinossauros", "antes dos dinossauros", "viveu com os dinossauros". Short de história humana (Egito, tumbas, machados) só entra se a pauta não tiver outro.
Por quê: com o mesmo alcance (~1.000 views), Shorts com "dinossauro" no título deram 4,9 inscritos por 1.000 views (12 Shorts) e os sem a palavra, 1,2 (17). Quem se inscreve quer "mais disso"; dinossauro é paixão que volta, curiosidade avulsa não. Melhor exemplo: "Acharam uma cobra da época dos dinossauros no meio de uma cidade" (1.430 views, +6).

## Antes de Nós — Documentários (experimento E4, 10/12)
Até 31/12, documentário só do universo dinossauros/animais pré-históricos (são os únicos que geram minutos: 2.085, 490, 359 min). Formato que mais segurou: desmentir uma ideia que todo mundo tem ("Como os Dinossauros Realmente Eram? O Que os Filmes Erraram" — 36% de retenção).

## ARCA DE NOÉ = BARCO (Eric, 10/12)
Nas imagens a arca saiu como casa/cabana (telhado, janelas de casa, palafitas). Todo prompt com a arca descreve um BARCO gigante: casco longo e curvo de navio, proa e popa pontudas, madeira escura com betume; "NOT a house, no cabin, no house windows, no pitched roof, no stilts". Nunca "rectangular" nem "box". Também "no mast, no sails" (a reserva de CPU desenhou caravela com velas, 11/12).

## NÃO É FILME (Eric, 10/12)
Nossos vídeos bíblicos longos são histórias narradas com imagens, não filmes. Nunca usar "Filme bíblico" em título, capa (selo) ou descrição. Use "História bíblica" ou a referência (ex.: "Gênesis 6–9").
Histórias bíblicas longas usam "fundo_video": "imagens": o padrão do sistema (vídeos de paisagem do Pixabay) pôs 48 de 78 cenas com pôr do sol, floresta e mar que não tinham nada a ver com a narração.

## NÃO REENVIAR O MESMO VÍDEO (diretor, 10/12)
O Short da Arca reenviado com imagens corrigidas ficou com 0 views em 1h40, enquanto os Shorts do canal fazem em média ~250. Reenviar o mesmo tema/narração pode marcar o canal como conteúdo repetido, o que pesa na revisão de monetização. Erro visual se corrige ANTES de publicar: olhe capa e prévias antes do "aprovado". Vídeo que já está no ar: corrija título e capa (redesenhar.yml) e não reenvie.

## PORTÃO DE QUALIDADE (Eric, 10/12: "você está prejudicando o canal, não é a primeira vez")
Histórico: capa com peixe em vídeo de dinossauro, letreiros fantasmas, selo "FILME COMPLETO", arca como casa, 48 cenas genéricas do Pixabay, Short reenviado. Todos foram ao ar sem ninguém olhar as imagens antes.
Regra: NADA vai ao ar sem que um agente olhe a capa e a folha de prévias com a narração de cada cena. Produções automáticas abrem a Issue com o label "revisar"; só o Revisor troca para "fila". Rotinas que aprovam ("aprovado") têm que olhar a capa e as prévias antes, sempre.
Reprova: imagem que não mostra o que a narração diz; cena genérica (pôr do sol, floresta, mar) sem ligação com a fala; objeto errado (arca como casa); letreiros, letras ou rostos deformados; nada moderno em cena bíblica ou pré-histórica; selo ou título falso ("Filme", "Filme completo"); capa que não mostra o tema do título. Também reprova: a MESMA imagem repetida em várias cenas seguidas (sinal de cota de imagens esgotada, 10/12).
- 10/12 (Revisor): vista aérea de "Jerusalem", "village/town seen from high above" desenha cidade moderna (prédios brancos de 3 andares, luz elétrica, Domo da Rocha, torres de igreja) — #448, #456, #467. Nunca escreva "Jerusalem"; templo = "a tall cream limestone sanctuary with a flat roof and a gold-plated facade on a vast walled stone platform"; vila = "a handful of one-story rough fieldstone huts with flat mud roofs", de perto. Salmo narrado usa "fundo_video": "imagens" e imagem ligada à fala (Salmo 100, #451, saiu com 5 de 7 paisagens do Pixabay). Isca de estudo/documentário não diz "oração completa" (#455; o código já corrige).
- 10/12 (Revisor): 18 animações/salmos bíblicos (#307–#442) foram ao ar com 4 a 12 cenas de paisagem do Pixabay (mar, floresta, neve, céu) no lugar da cena narrada. Agora toda história bíblica/salmo narrado do Mensageiro usa `"fundo_video": "imagens"` (o código põe sozinho se faltar); paisagem real só em oração. A fila-erro também só tenta de novo com "revisado".
- 10/12 (Revisor, #469 Durupınar): "boat-shaped mound/formation" virou cone/vulcão e o Pixabay ("soil samples", "rock layers mountain") trouxe chão rachado e pico alpino — nenhuma cena mostrou a "arca" nem as amostras. Forma de barco = "a long narrow ridge of earth shaped exactly like the hull of a ship, ten times longer than wide, pointed bow, raised rim"; Short do Antes de Nós sobre lugar/objeto específico usa `"fundo_video": "imagens"`.
- 10/12 (Revisor, #470 Durupınar, 2ª vez): `epoca_imagem` é colada em TODAS as cenas — "a snowy volcano on the horizon, untouched ancient landscape" pôs vulcão em 7 de 10 cenas e apagou testemunhos/sacos de amostra. `epoca_imagem` diz só lugar e época, nunca um objeto de cenário; o objeto da fala vem no começo do prompt da cena.
- 10/12 (Revisor, #471/#472): com Pollinations sem saldo e Cloudflare sem cota, o gerador de reserva desenha "feathered Velociraptor" como ave (bico, sem dentes) e "boat-shaped/ship hull" como barco de verdade (arca "real" na tela). Dinossauro com penas sempre diz "long low reptile snout full of sharp teeth, three clawed fingers, long stiff bony tail"; formação em forma de barco nunca usa as palavras boat/ship/hull: "long narrow oval mound of bare earth with a raised rim, pointed at both ends".
- 10/12 (Revisor, #473 Velociraptor, 2ª vez): mesmo com "reptile snout full of sharp teeth", as palavras "feathered/feathers/feathered arms/wings" fazem o gerador desenhar ave (bico, pescoço de garça, em pé). Dinossauro com penas = "built like a slim lizard running on two legs, body held horizontal, head like a small crocodile, short fuzzy down"; nunca "feathered arms/wings". Fóssil/esqueleto/animal vivo real (jacaré) vem do `acervo`.
- 10/12 (Revisor, #474 Durupınar, 4ª vez): login do Kaggle falhou + Gemini 429 + Pollinations 402 + Cloudflare sem cota → tudo saiu do Pollinations anônimo sem revisão (lavoura, cânion, duna, mesma imagem nas cenas 6 e 7). Com "login no Kaggle falhou" no log, NÃO redisparar: o resultado sai igual; renove o token do Kaggle primeiro.
- 10/12 (Revisor, #475 Velociraptor, 3ª vez; Kaggle ainda sem login): o gerador de reserva desenhou os raptores EM PÉ como gente/sapo, com orelhas de lobo e chifres de dragão, e "four dinosaurs in a row" virou quatro silhuetas humanas. Dinossauro bípede diz "leaning far forward, head low, tail straight back like a seesaw, never upright"; grupo = no máximo três, "running in single file, seen from the side"; crânio fóssil vem do `acervo`, não de reconstituição.
- 11/12 (Revisor, #476 Salmo 116): "clay oil lamps" na `epoca_imagem` pôs lamparina e jarro em todas as cenas; a revisão de imagens recusou 5 de 7 e o vídeo saiu com a MESMA imagem (corda enrolada) em 5 cenas, sem o monte das Oliveiras nem o túmulo vazio. `epoca_imagem` nunca leva objeto (lamparina, jarro, pão, mesa, corda) — o validador agora barra. Túmulo vazio = "a dark square doorway cut into a flat vertical rock cliff face, a huge round flat stone disc like a millstone leaning beside it".
- 11/12 (Revisor, #479 Durupınar 5ª vez / #480 Velociraptor 4ª vez): o revisor de imagens aplicava "nada moderno" a cenas de HOJE (museu, sacos de amostra, testemunho na mesa, Ararat com poste ao longe) → todas as opções reprovadas e a mesma imagem saiu em 2 a 4 cenas. Agora cena com época "today/present day/museum" aceita o cenário normal de hoje (revisor_visual.HOJE_ITEM1). E dinossauro NUNCA leva nome de mamífero nem pelagem no prompt: "the size of a coyote" e "short fuzzy down" desenharam um lobo/chacal com focinho de jacaré; use "small pebbly lizard-like scales, a thin line of short stiff quills along the back" e "about as long as a bicycle".
- 11/12 (Revisor, #481 César/Belém): "warm glow of a clay oil lamp" na gruta desenhou luminária suspensa com bulbo de vidro; a revisão recusou todas as opções e a cena "o verdadeiro Salvador nasceu em Belém" saiu com a coroa de louros da cena anterior. Prompt de cena não pede lamparina/lanterna: a luz vem de estrela, fogueira ou janela; se a lamparina for o assunto, "a small open clay saucer lamp with one bare flame, no glass", pousada na mesa/chão (o validador agora barra).
- 11/12 (Revisor, #482/#483 Madagascar): com ModelScope sem saldo o gerador de reserva desenhou cidade malgaxe de hoje (casas, telhados, galpões) atrás do Majungasaurus em "dry riverbank/floodplain" (cenas 0, 3, 11), um Majungasaurus de DUAS cabeças na cena 0 (gancho), crânio de museu/humano em "rock layers with fossil bones" e Simosuchus como mamífero sem placas; 30/31, 38/39 e 61/62 saíram com a mesma imagem. Documentário do Antes de Nós: `epoca_imagem` sempre termina com "untouched ancient wilderness with no buildings, no houses, no towns, no roads, no vehicles, no power lines, no people"; dinossauro protagonista = "one single <nome> ... with ONE head" e cenário "empty wild ... with only dry trees behind it"; fóssil no campo = "outdoors, no skulls, no museum"; crocodiliforme = "low wide body completely covered in rows of bony armor plates like a crocodile's back".
- 12/12 (Revisor, #489 Espinossauro, aprovado com ressalva): "long narrow crocodile-like snout/jaws" + "in a shallow muddy river" desenhou crocodilo QUADRÚPEDE com vela (cenas 5–7, 9) e casinhas na margem ao fundo; a cena 6 foi recusada e repetiu a imagem da 5/7. Espinossauro gerado = "a huge theropod dinosaur standing on two short strong hind legs, body leaning forward, small arms with big hooked thumb claws, long low narrow skull with straight conical teeth, tall sail of skin along the back, long deep paddle-like tail"; nunca as palavras "crocodile/crocodile-like" no prompt de dinossauro (só em crocodiliforme). Rio/margem = "empty wild riverbank with only ferns and dry trees, no huts, no houses, no buildings". Cena de Marrocos/comerciante usa paisagem do Kem Kem, não fóssil de outro animal.
- 12/12 (Revisor, #490 Pássaros de marfim, VETADO): "mammoth ivory bird carvings" desenhou DOIS ELEFANTINHOS de marfim na cena "cada uma mede dois centímetros" (e a revisão de imagens aprovou); a cena "uma parece uma ave deitada" foi recusada 5 vezes (museu com placa, porque `epoca_imagem` dizia "Ice Age art") e repetiu os elefantes. Também saíram pinturas rupestres nas falésias (cenas 1 e 9) e pedestal de museu dentro da caverna. Escultura pequena = "carved figurine of a small plump BIRD with a short beak ... made of old ivory, no elephants, no mammoths" — nunca "mammoth ivory" no prompt de objeto que não é mamute (o gerador desenha o mamute). `epoca_imagem` nunca diz "art/carvings/figurines" (regra 29); falésia/caverna = "bare grey limestone ... no paintings, no carvings"; cena de bicho vivo depois de cena de museu começa com "outdoors in the wild" e "no museum, no display cases, no signs".
- 12/12 (Revisor, #491 Pássaros de marfim, refação aprovada com ressalva): as aves de marfim saíram certas, mas "a few mammoth tusks and bones lying near the fire" desenhou um mamute VIVO dentro da caverna (cena 9) — presa/osso solto = "loose curved ivory tusks lying flat on the cave floor, no animals, no mammoths". A entrada da caverna e o ninho do lagópode foram recusados (museu ao fundo) e repetiram a cena anterior: cena de lugar ou bicho vivo logo depois de cena de museu começa com "outdoors in the wild" e termina com "no museum, no display cases, no pedestal". Escultura minúscula = acrescentar "worn, chipped, yellowed, very small, thumbnail-sized".
- 13/12 (Revisor, #501 crânio de Araeoscelis, VETADO): com Wikimedia em 429 e ModelScope/Pollinations sem cota, "fossil reptile skull the size of a strawberry" desenhou CRÂNIO HUMANO vermelho no gancho (cena 0) e no final (cena 10); "X-ray 3D scan of a small reptile skull" virou esqueleto humano com costelas (cena 6) e "tokay gecko" virou bicho com orelhas e cara de mamífero (cena 9). Crânio de réptil/lagarto gerado = "side view: a long, low, narrow LIZARD skull shaped like a small arrowhead, long pointed snout, one big round eye socket seen from the side, rows of tiny needle teeth, flat top, no forehead, NOT a human skull, no human face, no cranium dome"; tomografia = "scan of ONLY <crânio>, no body, no neck, no ribs, no skeleton"; lagartixa de hoje = "gecko LIZARD ... NO ears, NO fur, NO whiskers, wide flat lizard head, vertical pupils".
- 14/12 (Revisor, #504 galinha do inferno, aprovado com ressalva): mesmo com "no houses... no power lines" na `epoca_imagem`, cenários "slow muddy rivers"/"under a magnolia tree" puseram casas, estrada e postes ao fundo; 4 cenas foram recusadas e o vídeo repetiu a imagem da cena 4 em 3 cenas (4/7/9) e a da 11 em 3 (10/11/12). Em Short do Antes de Nós: cada cena de reconstituição traz o cenário DENTRO do próprio prompt ("in an empty wild fern forest, only ferns and dry trees behind it, no river, no houses, no road, no poles") e evita rio/margem/clareira aberta; não reaproveite o mesmo começo de prompt ("one single small dinosaur ...") em mais de 2 cenas — mude pose, enquadramento (close na cabeça, vista de cima, pegadas) e ação.
- 15/12 (Revisor, #513 Cartas de Paulo Ep.7, aprovado com ressalva): no gancho, "rolled papyrus letter ... on a rough wooden table, light from a small window" desenhou móveis/moldura modernos e "bronze hand mirror" desenhou DEDOS segurando o espelho; as duas foram recusadas e as cenas 0–2 (os primeiros 47 s) saíram com a mesma folha verde. A cena 30 ("por espelho em enigma") virou mãos deformadas. Objeto do gancho/revelação vem SOZINHO e sem móvel: "<objeto> lying alone on bare grey stone, no table, no furniture, no window, no hands, no fingers, no people"; nunca "hand mirror" (use "round polished bronze disc mirror"). Duas cenas seguidas com o mesmo objeto mudam o enquadramento (inteiro / close da superfície).
- 15/12 (Revisor, #516 aranhas-chicote do Ceará, VETADO): "whip spider (Amblypygi)" desenhou TARÂNTULA peluda (aranha de verdade) no gancho, nos espinhos (cena 5) e no final, inclusive na cena "não são aranhas de verdade"; os fósseis viraram carrapato/aranha. Só a ilustração de acervo (Koch) saiu certa. Bicho cujo nome popular é OUTRO bicho (aranha-chicote, escorpião-vinagre, peixe-boi, lobo-marinho) nunca leva esse nome no prompt: descreva a forma ("amblypygid (tailless whip scorpion), a smooth hairless shiny flat crab-shaped arachnid ... mantis-like spiny grabbing arms ... two extremely long antenna-like feeler legs"). Cena de fóssil "em detalhe" sem o bicho do tema mostra peixe/inseto comum da mesma rocha.
- 15/12 (Revisor, #515 Jacó e a escada, aprovado com ressalva): o final ("A escada de Jacó é Jesus") saiu como vale dourado SEM a escada e a cena 7 (Betel ao amanhecer) virou penhasco com pinheiros alpinos. No final que fecha a metáfora, repita o objeto-símbolo no começo do prompt ("the immense glowing golden stairway ... clearly visible from bottom to top"); paisagem de Canaã = "bare rocky limestone hills, olive and thorn bushes, no pine trees, no forest".
- 16/12 (Revisor, #519 pterossauro da gaveta, 2ª vez, VETADO): com ModelScope sem saldo (reserva Cloudflare), pterossauro "walking on all fours / standing on a rock, wings folded" virou DINOSSAURO SEM ASAS (cenas 9 e 10, esta o final); "3D scan of a pterosaur skull, toothless" virou crânio de terópode COM DENTES; "over shallow sea with low sandy islands" pôs cidade no horizonte do gancho. Pterossauro SEMPRE em voo, com a asa de pele visível no quadro (nunca pousado/andando/asas dobradas); cenário = "open ocean far from any land, only waves and sky" ou "only clear blue sky"; tomografia/molde = fóssil no aparelho, nunca crânio digital "reconstruído".
- 16/12 (Revisor, #520 T-Rex de verdade, aprovado com ressalva): `busca_video` de bicho/coisa ambígua no banco sai errado — "chicken" trouxe frango assado com flor (cena 19) e "tree rings" trouxe pombas num galho (cena 54). Use termos que só têm UM sentido visual ("live hen walking on farm grass", "cross section of tree trunk rings") ou deixe a cena para imagem gerada. Com ModelScope sem saldo, 6 trios de cenas repetiram a mesma imagem (limite de 3 do código segurou); paisagens genéricas (cenas 12, 26, 33, 34, 37, 45, 60, 64, 68, 71, 75) ficaram sem ligação com a fala — prefira cenas de fóssil/museu ou do animal a paisagem vazia.

- 17/12 (Revisor, #530 Megalodonte, aprovado com ressalva): "lemon shark" desenhou um COPO DE LIMONADA (cena 68, no meio da revelação) — regra 15/12 vale também para nome que é comida/objeto: tubarão-limão = "Negaprion brevirostris, a slender long yellowish-brown shark with a short blunt snout and two dorsal fins of similar size, no drinks, no glass, no fruit". "megalodon tooth" + "Miocene ocean" virou um objeto estranho em forma de crânio alongado, usado em 4 cenas (3, 10, 11, 22); dente fóssil = "ONE flat triangular serrated fossil shark tooth shaped like a spade, dark grey enamel, wide root, lying alone on dark stone, NOT a skull, NOT a jaw, NOT a bone", sem "ocean" no mesmo prompt. Vértebra gerada saiu pedra genérica na cena da revelação (65): na entrega, mostre o resultado (o tubarão longo e esguio), não o fóssil.
- 17/12 (Revisor, #531 Espinossauro, aprovado com ressalva): "tall curved scimitar-shaped bony crest rising from the top of the skull" + "tall sail of skin along the back" no mesmo prompt pintou a VELA de laranja e deixou a cabeça SEM crista nas cenas 64–67, justo quando a narração descreve a crista (só 69 e 70 acertaram). Traço novo na cabeça = close SÓ da cabeça e do pescoço ("extreme close-up of ONLY the head and neck, one tall curved blade-like crest standing on top of the skull between the eyes, back and body out of frame"), sem citar a vela no mesmo prompt. "wooden crates packed with ... broken fossil bones" desenhou CRÂNIOS HUMANOS (cena 8): caixa = "closed wooden crates with rope, no bones, no skulls". Acervo/vídeo que não acha resultado cai em pedra genérica no pedestal (9 cenas) ou em "Cretaceous North Africa" com neve/fumaça entre palmeiras (15, 16): cena `vazia` de época moderna (guerra, inverno russo) leva prompt próprio da época, nunca o prompt pré-histórico padrão.
- 18/12 (Revisor, #533 oração do Salmo 32, aprovada com ressalva): nas orações com fundo do Pixabay, o `prompt_imagem` deve trazer UM tema só. "soft rain over dry golden hills" virou folhas molhadas enquanto a voz dizia "sequei". Terra seca = "dry desert" (sem rain/hills); noite = "milky way" ou "moon" (sem forest/lake/sea). O código agora dá prioridade a terra seca, via láctea e aurora.
- 18/12 (Revisor, #537 Vividavenatrix, VETADO): a época automática das cenas de fóssil dizia "skeleton, skull" e desenhou um CRÂNIO HUMANO colado na garra (cena 3), logo antes de "só faltava o crânio"; "glossy black sickle claw" virou uma LÂMINA fincada no chão na cena da revelação (6). O código não cita mais osso nenhum na época. Garra = "hooked dark talon like an eagle talon, growing from the toe", em close de UM pé só; nunca "sickle" na cena em que a garra é o assunto.
- 18/12 (Revisor, #536 Davi e a água de Belém, aprovado com ressalva): sem GPU, acampamento filisteu e escudos na caverna viraram a mesma colina verde (cenas 2 e 7) e a cruz do final repetiu a água da cena 6. Com muitos objetos no prompt a reserva desenha só paisagem: peça UM objeto principal, no começo da frase ("one rough wooden cross on a bare rocky hill"; "three tall spears standing in front of one dark goat-hair tent").
- 18/12 (Revisor, #538 Atrociraptor, aprovado com ressalva): "stocky predatory dinosaur, wide heavy head, short deep jaws" virou um T. rex pequeno, sem a garra curva do pé, e farejando o chão ele andou de quatro. Raptor diz "slim light body the size of a wolf, long narrow low snout, slender long legs, one big hooked talon like an eagle talon, growing from the toe, held up off the ground on each foot"; para o "reforçado", só "thick neck, slightly wider snout". Cena farejando diz "standing on two hind legs only, both small forearms tucked against the chest, not touching the ground". Osso específico (do crânio, da mandíbula) sem foto no acervo: mostrar a paisagem do achado, nunca "osso" genérico, que sai como osso de perna.
- 19/12 (Revisor, #541 oração do Salmo 128, aprovada com ressalva): o banco não tem oliveira, broto nem videira: a explicação dos brotos de oliveira saiu com pinheiro (cena 36) e floresta nevada (cena 38). Agora o código manda oliveira, videira, figueira e vagalume para a imagem gerada. Em oração, a planta ou o objeto da metáfora central abre o `prompt_imagem` ("one old olive tree with young green shoots growing in a circle from its root").
- 19/12 (Revisor, #544 crânio de Araeoscelis, 2ª vez, VETADO): sem foto no acervo, o código trocava o prompt do roteiro por "one single real Araeoscelis skull fossil specimen" e o gerador desenhou crânio de MAMÍFERO (cão/urso) no gancho e no final; "back half of a lizard skull… no body" virou raio-X de um corpo inteiro (cena 7); "size of a strawberry" pôs morangos no crânio. Agora cena com "skull" mantém o prompt do roteiro. Crânio de bicho desconhecido = bicho de hoje parecido ("one small monitor lizard skull, seen exactly from the side, long and very low"), sem comparação de tamanho com comida; detalhe do ouvido = close da cabeça do bicho VIVO.
- 19/12 (Revisor, #543 Vividavenatrix, aprovado com ressalva): `acervo` de LUGAR ("Flaming Cliffs Mongolia") sem `epoca_imagem` virou uma pedra em pedestal na cena do deserto de Gobi. Paisagem de hoje não leva `acervo`, ou leva `epoca_imagem` própria ("today, untouched desert landscape"). Close de "foot" desenhou a perna inteira sem a garra erguida do 2º dedo: peça "one single toe with its long hooked talon, filling the frame".
- 19/12 (Revisor, #545 crânio de Araeoscelis, 3ª versão, aprovado com ressalva): "one small monitor lizard skull" acertou o réptil, mas o crânio saiu preso a corpo e cauda de lagarto, com olho dentro (cenas 0 e 10). Crânio isolado abre o prompt com "one single detached bare skull, only the head bone, cleanly ending behind the jaw, empty hollow eye socket" e só depois diz de que bicho é; o scan sobre fundo preto (cena 6) foi o que saiu melhor.
- 19/12 (Revisor, #546 jumenta de Balaão, aprovado com ressalva): o gancho foi reprovado 3 vezes (gente extra no caminho, jumenta com DUAS cabeças, espada ausente) e repetiu a imagem da cena 3. Animal "seen from the side" com objeto flutuando "in front of it" falhou; funcionou o plano de cima com o objeto de luz abrindo o prompt ("a blazing sword of white-gold light standing upright across a lonely dirt road…, one single donkey stopped small before it, seen from high above"). No gancho, o objeto sobrenatural vem primeiro na frase, e o animal depois, em plano aberto ou só a cabeça em close.
- 19/12 (Revisor, #547 pterossauros e isca #548, VETADOS): a REVELAÇÃO ("ele pulava com os braços") dependia de `acervo` ("pterosaur trackway footprints"); sem foto, virou sola de SAPATO, e "just after takeoff" desenhou dinossauro bípede correndo. Gancho, revelação e final NUNCA dependem de `acervo` nem de `busca_video`: levam imagem gerada do próprio bicho. Pterossauro decolando = visto do alto, voando baixo, com sombra e poeira no chão. Pessoa histórica ou fato humano (Collini, Cuvier, "cavavam uma vala", estudante no deserto) pede cena gerada com `epoca_imagem` própria: `acervo` com nome + ano virou pedra, "dry red soil" trouxe galinhas, "rocky desert canyon" trouxe cachoeira. Na isca vertical, "seen from directly below" virou pinguim: use de lado, corpo inteiro (campo `short_isca.prompts`, {"N": "prompt"}). O acervo agora espera o limite do Wikimedia (429).
- 19/12 noite (Revisor, #549 pterossauros, 2ª vez, VETADO; isca #550 caiu junto): só 8 das 27 fotos de acervo vieram (a busca da Wikimedia voltou 0 até para "bat skeleton") e 14 cenas de fóssil viraram esqueleto quadrúpede ou crânio de MAMÍFERO apresentados como pterossauro. Toda cena com `acervo` de espécie que o gerador não conhece leva também `prompt_reserva` (e `epoca_reserva` se for cena de hoje): o bicho VIVO, a lâmina de rocha ou o lugar, nunca "skeleton/fossil/skull". Em pterossauro, TODO prompt diz "very long slender toothless beak like a stork": na revelação (67 e 69) e no final (81) faltou a forma do bico e saiu cabeça de dinossauro de pescoço longo, num vídeo que se chama "não era dinossauro". No máximo ~1/4 das cenas de um documentário pode depender de `acervo`. `acervo` "vampire bat" trouxe cartaz de filme de 1932: use o nome científico.
- 20/12 (Revisor, #551 oração Salmo 127, aprovada com ressalva): paisagem vazia gerada saiu com pessoinhas ao longe (cenas 13, 15, 27, 32, 38, 39 e 50) porque a regra de pessoas do canal ("tiny figures far away") ia no prompt da imagem. O código agora não manda essa regra ao gerador nas cenas vazias de oração.
- 20/12 (Revisor, #553 Dasosaurus, aprovado com ressalva): "giant ground sloth ... standing on its hind legs", de corpo inteiro e de frente, saiu com cara de MACACO e um apêndice estranho entre as pernas (cena 1), e "thigh bone with rounded ends" virou osso de desenho animado, com duas pontas simétricas (cena 2). Preguiça-gigante = "bear-sized body, long narrow sloth head with small eyes, side view, on all fours, belly and hind legs hidden by tall grass, no ape face"; fêmur de saurópode = "one thick straight column-shaped bone partly buried, only the upper half visible, cracked dark brown stone", nunca o osso inteiro com as duas pontas.
- 20/12 (Revisor, #555 Bicharracosaurus, VETADO): "sauropod with front legs longer than hind legs ... neck raised almost vertical", de corpo inteiro, saiu com SEIS membros (quatro patas e mais dois braços soltos no peito). Nunca descreva o comprimento das patas da frente: para o tipo Giraffatitan/Braquiossauro, mostre só pescoço, cabeça e ombros acima da copa das árvores, ou "four thick pillar-like legs". Coluna fóssil descrita como "stone blocks like a chain" virou muro de pedras, e osso "column-shaped ... tree trunk" de pé virou TORA de madeira: use "fossil vertebrae, spool-shaped" e osso deitado, afundado na rocha.
- 20/12 (Revisor, #554 Moisés e a sarça, aprovado com ressalva): "leather sandals with simple straps" virou chinelo moderno com FIVELA (cena 4): use "thin leather sole with two thin leather cords, no buckle, no thick sole". Cenas com `vazia: true` do canal bíblico saíam com pessoinhas ao longe e o final foi reprovado 3 vezes por isso; o código agora não manda a regra de pessoas ao gerador nessas cenas.
- 22/12 (Revisor, #564 pterossauros 3ª vez e isca #565, APROVADOS com ressalva): as regras de 16 e 19/12 funcionaram (gancho, revelação e final certos). Sobrou: na isca vertical a asa saiu de MORCEGO, com vários dedos; todo prompt de pterossauro em voo leva "wing membrane attached to ONE single very long fourth finger, no bat fingers". Narração que cita OUTRO bicho (cena 45, "predador da família do espinossauro") precisa de prompt desse bicho, senão o gerador repete o pterossauro. "Skull"/"skeleton" sem espécie conhecida (cenas 11 e 35) ainda vira crânio de mamífero: use a lâmina de rocha com o fóssil achatado.

## OS PRIMEIROS 45 SEGUNDOS (diretor, 16/12, pela curva de retenção de 35 vídeos longos dos 2 canais)
O ponto em que o público mais abandona é o mesmo em quase todos os vídeos: entre 0:13 e 0:47. É logo depois do gancho, quando o narrador para de contar e passa a ANUNCIAR ("no fim eu vou te mostrar…", "neste documentário vamos entrar…") ou a dar datas e contexto. Em 30 s, o Mensageiro mantém em média ~53% do público e o Antes de Nós ~72%. Regra: depois do gancho vem a 2ª imagem forte (fato concreto, cena, personagem em ação), nunca um anúncio de agenda nem data. A promessa de revelação entra como meia frase colada num fato. Datas, períodos e contexto só depois de 1:00. Detalhes em MANUAL_LONGOS, tabela de retenção.

## QUEDA DE 15/12 — NADA DE SHORT COM CARA DE CÓPIA (diretor, 20/12)
Dados: de 11 a 14/12, as iscas do Mensageiro faziam 558–1.019 views cada (10 seguidas). A partir de 15/12 caíram para 25–276 (6 seguidas), com a mesma retenção. Logo antes da queda, o canal pôs no ar o MESMO Short duas vezes (13 e 14/12) e 3 cópias do Short da Arca (10/12). Também já tinha 21 iscas com o mesmo molde: "Se você…, ouça isto antes de dormir 🙏", com a mesma descrição. Causa provável: o YouTube leu o canal como conteúdo repetitivo e cortou a distribuição dos Shorts. As cópias foram tiradas do ar em 20/12.
Regras:
1. Isca do Mensageiro: varie a estrutura do título entre (a) "Se você…", (b) "Para quem…", (c) uma frase de Deus/da Bíblia direto ("Eu não te deixei. — Hebreus 13:5"), (d) uma pergunta ("Quem cuida de quem cuida de todo mundo?"). NUNCA a mesma estrutura em dois dias seguidos. "ouça isto antes de dormir" no máximo 1 vez por semana. A descrição muda junto: primeira frase própria, nunca o molde fixo.
2. Antes de Nós: Shorts de 13–25 s. Os 4 Shorts de 13–14 s fizeram 990–1.281 views; os 8 de 60–70 s fizeram 27–823. Um fato, uma imagem forte, um loop.

## SALMO COM PERSONAGEM, VOLTA PARA DEUS E CAPA SÓ NA ESTREIA (gerente de crescimento, 20/12)
1. **Mensageiro — salmo narrado (E14):** é o Short que mais converte (11,5 inscritos/1.000 views x 5,2 das outras animações, 03–17/12). Título = personagem conhecido nas 4 primeiras palavras + momento concreto + "(Salmo N)". Pauta em pautas/salmos_narrados.txt.
2. **Mensageiro — culpa / volta para Deus (E15):** iscas desse tema convertem 8,7/1.000 x 5,4 das outras (01–14/12). Em cada 2 orações longas, 1 é de culpa/volta (pautas/oracoes_longas.txt), nunca em dias seguidos e sempre com estrutura de título diferente (regra da queda de 15/12).
3. **Capa e título (E6 desfeito):** 16 de 16 trocas em vídeos com mais de 2 dias perderam views/dia; só as trocas no dia da estreia cresceram. Capa e título se acertam ANTES ou no dia da estreia. Não trocar capa/título de vídeo com mais de 48 h.
- 21/12 (Revisor, #560 Haolong, aprovado com ressalva): "back and flanks covered with quill-like spines" virou só uma CRISTA fina na linha das costas em quase todas as cenas de corpo inteiro (só o close mostrou espinhos no flanco). Quando os espinhos são o assunto, escreva "porcupine-like coat of long stiff spines sticking out from the shoulders, sides, hips and tail" e faça mais closes do flanco.
- 21/12 (Revisor, #561 Davi ungido, aprovado com ressalva): "one curved ram's horn" virou DOIS chifres fundidos em "V" despejando óleo (cena 9) e um chifre de três pontas no cocho (cena 11); "seven staffs" saiu com seis. Chifre de óleo diz "a single hollow horn, one closed pointed end and one open wide end, like a small drinking horn, shown whole from end to end, only one horn in the picture"; nunca close só da ponta. Grupo com número exato na fala não depende do gerador: use "a long row of". Porta em casa antiga diz "open doorway without a door" (saiu porta com maçaneta na cena 3).
- 23/12 (Revisor, #571 doc 16 saurópodes, aprovado com ressalva): "close-up of the mouth / peg-like teeth" e "sauropod eating leaves" saíram como TERÓPODE com dentes de carnívoro e foram recusados 3 vezes; o reaproveitamento pôs a mesma imagem dentuça nas cenas 65, 66 e 74 (justo onde a fala diz "os dentes só cortavam"). Boca de saurópode = "small head seen from the side, mouth closed, tiny blunt pencil-like teeth barely visible, long neck reaching into a conifer"; nunca close na boca aberta. Cenas de cientista/conta/estudo (ex.: "Martin Sander fez uma conta", "vértebra no Colorado") precisam de `prompt_imagem` concreto (fóssil na mesa, régua, vértebra) e `"sem_banco": true` — o Pixabay trouxe caracóis e uma perdiz. Saurópode adulto sempre com "very long neck, longer than its body"; vários saíram com pescoço curto.
