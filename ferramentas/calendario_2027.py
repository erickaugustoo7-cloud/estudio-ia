# Calendário editorial 2027 — fonte única: gera as pautas e docs/calendario_2027.md
MSG = [  # (data, tipo, tema)   tipo: A = animação (pautas/animacoes.txt), O = oração longa (pautas/oracoes_longas.txt)
# JANEIRO — "O que a Bíblia diz (ou não diz)" + Reis
("12/01/2027","A","Jonas ficou com raiva no fim da história. E não foi do peixe (Jonas 4:1-11)"),
("19/01/2027","A","Ninguém sabe o nome da mulher de Noé. Mas a Bíblia diz o que ela fez (Gênesis 7:7; 8:18)"),
("26/01/2027","A","A Bíblia não diz que eram três reis. Diz que eram magos — e o que isso significa (Mateus 2:1-2)"),
# FEVEREIRO — Heróis improváveis + Carnaval/Cinzas
("02/02/2027","A","Gideão estava escondido quando o anjo o chamou de valente (Juízes 6:11-12)"),
("09/02/2027","A","No Carnaval, a festa a que Jesus foi: o vinho acabou em Caná (João 2:1-11)"),
("10/02/2027","O","Quarta-feira de Cinzas: lembra-te que és pó — e amado por Deus (Salmo 103:13-14; Gênesis 3:19)"),
("16/02/2027","A","Moisés gaguejava e quis desistir. Deus mandou mesmo assim (Êxodo 4:10-12)"),
("23/02/2027","A","Raabe, a mulher de Jericó, está na genealogia de Jesus (Josué 2; Mateus 1:5)"),
# MARÇO — Quaresma → Semana Santa (Páscoa 28/03/2027)
("02/03/2027","A","Jesus jejuou 40 dias. O diabo esperou ele ter fome (Mateus 4:1-4)"),
("09/03/2027","A","Por que Jesus chorou sobre Jerusalém antes de entrar nela (Lucas 19:41-44)"),
("21/03/2027","A","Domingo de Ramos: Jesus escolheu um jumentinho, não um cavalo (Zacarias 9:9; Mateus 21:1-11)"),
("23/03/2027","A","Jesus lavou os pés de Judas também (João 13:1-11)"),
("25/03/2027","A","No Getsêmani, Jesus suou como gotas de sangue (Lucas 22:39-46)"),
("26/03/2027","O","Sexta-feira Santa: as sete palavras de Jesus na cruz (Lucas 23; João 19; Salmo 22)"),
("27/03/2027","A","Sábado de silêncio: o dia em que os discípulos acharam que tudo tinha acabado (Lucas 23:55-56)"),
("28/03/2027","O","Páscoa: Ele não está aqui, ressuscitou (Mateus 28:1-10)"),
("28/03/2027","A","A primeira pessoa a ver Jesus ressuscitado foi uma mulher que chorava (João 20:11-18)"),
# ABRIL — Depois da ressurreição
("06/04/2027","A","Dois discípulos caminharam 11 km com Jesus e não o reconheceram (Lucas 24:13-35)"),
("13/04/2027","A","Jesus comeu peixe na frente deles para provar que não era um fantasma (Lucas 24:36-43)"),
("20/04/2027","A","Pedro negou três vezes. Jesus perguntou três vezes: tu me amas? (João 21:15-17)"),
("27/04/2027","A","Jesus preparou peixe na brasa para quem o tinha abandonado (João 21:9-13)"),
# MAIO — Mães da Bíblia (09/05) + Pentecostes (16/05)
("04/05/2027","A","Joquebede pôs o filho num cesto no rio. Deus o devolveu para ela amamentar (Êxodo 2:1-10)"),
("07/05/2027","A","Ana orou tão forte que o sacerdote achou que ela estava bêbada (1 Samuel 1:9-20)"),
("09/05/2027","O","Dia das Mães: oração pelas mães e por quem sente falta da mãe (Provérbios 31; Isaías 66:13)"),
("09/05/2027","A","Maria guardava tudo no coração. A Bíblia conta duas vezes (Lucas 2:19, 51)"),
("16/05/2027","O","Pentecostes: o Espírito que não deixa ninguém sozinho (Atos 2:1-4; João 14:16-18)"),
("16/05/2027","A","No Pentecostes, cada um ouviu na própria língua (Atos 2:1-12)"),
("25/05/2027","A","Eunice e Loide: a fé de uma avó chegou até Timóteo (2 Timóteo 1:5)"),
# JUNHO — Amor e família (12/06 Dia dos Namorados)
("01/06/2027","A","Jacó trabalhou 14 anos por Raquel e pareceram poucos dias (Gênesis 29:18-20)"),
("12/06/2027","A","Dia dos Namorados: Rute e Boaz começaram com um gesto de cuidado (Rute 2:8-12)"),
("12/06/2027","O","Oração pelo casamento e pelo amor que esfriou (1 Coríntios 13:4-7)"),
("22/06/2027","A","Isaque saiu para orar no campo e viu Rebeca chegando (Gênesis 24:62-67)"),
# JULHO — Viagens da Bíblia (férias)
("06/07/2027","A","Abraão saiu sem saber para onde ia (Hebreus 11:8; Gênesis 12:1-4)"),
("13/07/2027","A","O povo andou 40 anos e as roupas não envelheceram (Deuteronômio 8:4)"),
("20/07/2027","A","Paulo naufragou e mesmo assim todos se salvaram (Atos 27:21-44)"),
("27/07/2027","A","Filipe e o etíope: uma conversa numa estrada no deserto (Atos 8:26-39)"),
# AGOSTO — Pais da Bíblia (08/08)
("03/08/2027","A","O pai do filho pródigo correu — e um homem velho correr era vergonha (Lucas 15:20)"),
("08/08/2027","O","Dia dos Pais: oração pelos pais e por quem não teve um pai presente (Salmo 68:5; Salmo 103:13)"),
("08/08/2027","A","José, o pai que acordou no meio da noite e fugiu com o menino (Mateus 2:13-15)"),
("17/08/2027","A","Jairo, um pai desesperado, ouviu: não temas, crê somente (Marcos 5:21-43)"),
("24/08/2027","A","Jacó chorou tanto por José que não quis ser consolado (Gênesis 37:33-35)"),
# SETEMBRO — Setembro Amarelo: esperança (descrição com o CVV 188)
("07/09/2027","A","Elias pediu para morrer. Deus mandou pão, água e sono (1 Reis 19:3-8)"),
("10/09/2027","O","Setembro Amarelo: oração para quem está cansado de lutar (Salmo 34:18; Mateus 11:28) — descrição com CVV 188"),
("14/09/2027","A","Davi disse: por que estás abatida, ó minha alma? (Salmo 42:5)"),
("21/09/2027","A","Jó perdeu tudo e seus amigos ficaram sete dias em silêncio com ele (Jó 2:11-13)"),
("28/09/2027","A","Jesus perguntou ao homem doente havia 38 anos: queres ficar são? (João 5:1-9)"),
# OUTUBRO — Crianças da Bíblia (12/10)
("05/10/2027","A","Samuel era menino quando Deus o chamou três vezes de noite (1 Samuel 3:1-10)"),
("12/10/2027","A","Dia das Crianças: os discípulos barraram as crianças e Jesus se indignou (Marcos 10:13-16)"),
("12/10/2027","O","Oração pelos filhos, de noite, antes de dormir (Salmo 127:3; Isaías 54:13)"),
("19/10/2027","A","Joás virou rei aos 7 anos, depois de crescer escondido no templo (2 Reis 11:1-3, 21)"),
("26/10/2027","A","Jesus aos 12 anos sumiu por três dias — estava no templo (Lucas 2:41-52)"),
# NOVEMBRO — Esperança e gratidão (02/11 Finados; 25/11 Ação de Graças)
("02/11/2027","O","Finados: oração para quem sente saudade de quem partiu (João 11:25-26; Apocalipse 21:4)"),
("02/11/2027","A","Davi jejuou pelo filho doente. Quando o menino morreu, levantou-se e comeu (2 Samuel 12:15-23)"),
("09/11/2027","A","Dez leprosos foram curados. Só um voltou para agradecer (Lucas 17:11-19)"),
("16/11/2027","A","Paulo cantou na prisão à meia-noite (Atos 16:22-26)"),
("25/11/2027","A","Ação de Graças: Ana agradeceu antes de ver a resposta (1 Samuel 1:18)"),
# DEZEMBRO — Advento, Dia da Bíblia (12/12), Natal, fim de ano
("05/12/2027","A","Simeão esperou a vida inteira para segurar o Messias no colo (Lucas 2:25-32)"),
("12/12/2027","A","Dia da Bíblia: o livro que foi escrito em três continentes por mais de 40 autores (2 Timóteo 3:16)"),
("19/12/2027","A","José ia deixar Maria em segredo, até um sonho mudar tudo (Mateus 1:18-24)"),
("24/12/2027","O","Noite de Natal: hoje vos nasceu o Salvador (Lucas 2:8-14)"),
("25/12/2027","A","Por que Jesus nasceu numa manjedoura? O detalhe da hospedaria (Lucas 2:7)"),
("31/12/2027","O","Última noite do ano: Ebenézer, até aqui nos ajudou o Senhor (1 Samuel 7:12)"),
]
ADN = [  # (mês, tipo, tema) tipo: DOC ou SHORT (ancora com data quando houver)
("01/2027","DOC","Brachiosaurus: como um animal de 50 toneladas bebia água?"),
("01/2027","DOC","Stegosaurus: para que serviam as placas das costas?"),
("01/2027","DOC","Allosaurus, o predador do Jurássico que reinou antes do T-Rex"),
("02/2027","DOC","Giganotosaurus: o gigante da Patagônia que rivalizou com o T-Rex"),
("02/2027","SHORT","data: 12/02/2027 | Dia de Darwin: os fósseis gigantes que Darwin desenterrou na Argentina"),
("02/2027","DOC","Utahraptor: o raptor de verdade, muito maior que o do cinema"),
("03/2027","DOC","Mosasaurus: o lagarto marinho que dominou os oceanos do Cretáceo"),
("03/2027","DOC","Dunkleosteus: o peixe blindado que mordia mais forte que um tubarão"),
("03/2027","DOC","Ictiossauros: répteis que pareciam golfinhos e davam à luz no mar"),
("04/2027","DOC","As 5 extinções em massa: a Terra já quase morreu cinco vezes"),
("04/2027","SHORT","data: 22/04/2027 | Dia da Terra: a extinção que matou 90% da vida, antes dos dinossauros"),
("04/2027","DOC","A Grande Morte do Permiano: o pior dia da história da vida"),
("05/2027","SHORT","data: 18/05/2027 | Dia Internacional dos Museus: o fóssil mais caro já vendido"),
("05/2027","DOC","Sue, o T-Rex mais completo do mundo, e a briga na justiça pelo esqueleto"),
("05/2027","DOC","Archaeopteryx: o fóssil que mostrou que as aves vieram dos dinossauros"),
("06/2027","DOC","Dinossauros do Brasil: os gigantes que viveram onde você mora"),
("06/2027","DOC","Irritator e Oxalaia: os espinossaurídeos brasileiros"),
("06/2027","DOC","Staurikosaurus: um dos primeiros dinossauros do mundo era brasileiro"),
("07/2027","DOC","A Era do Gelo: mamutes, tigres-dentes-de-sabre e preguiças gigantes"),
("07/2027","DOC","A megafauna brasileira: tatus do tamanho de carros e preguiças de 4 toneladas"),
("07/2027","DOC","Tigre-dentes-de-sabre: para que servia um dente de 28 cm?"),
("08/2027","DOC","Pteranodon: como um réptil de 7 metros de asas levantava voo?"),
("08/2027","DOC","Tupandactylus: o pterossauro brasileiro com a crista mais estranha do mundo"),
("08/2027","DOC","Os pterossauros não eram dinossauros: o que eles eram afinal?"),
("09/2027","DOC","Antes dos dinossauros: Dimetrodon e os répteis com vela nas costas"),
("09/2027","DOC","A explosão do Cambriano: os primeiros monstros dos oceanos"),
("09/2027","DOC","Anomalocaris: o primeiro grande predador da Terra"),
("10/2027","SHORT","data: 12/10/2027 | Dia das Crianças: dinossauros do tamanho de uma galinha"),
("10/2027","DOC","Os animais pré-históricos mais assustadores que existiram de verdade"),
("10/2027","SHORT","data: 31/10/2027 | O monstro pré-histórico mais assustador que já viveu"),
("10/2027","DOC","Aves do terror: os pássaros carnívoros gigantes da América do Sul"),
("11/2027","DOC","Dinossauros vivos: por que a galinha é parente do T-Rex"),
("11/2027","DOC","Celacanto: o peixe 'extinto' há 66 milhões de anos que foi pescado vivo"),
("11/2027","DOC","Crocodilos: os sobreviventes que viram os dinossauros nascerem e morrerem"),
("12/2027","DOC","O último dia dos dinossauros, contado pelos fósseis de Tanis"),
("12/2027","DOC","As maiores descobertas de dinossauros de 2027 (preencher com as notícias do ano)"),
]
if __name__ == "__main__":
    import collections, datetime as dt
    meses = "jan fev mar abr mai jun jul ago set out nov dez".split()
    with open("/home/claude/estudio-ia/pautas/animacoes.txt", "a") as f:
        f.write("\n# ===== CALENDÁRIO 2027 (diretor, 26/12/2026). Cada linha só vale NA DATA indicada (DD/MM/AAAA); fora dela, pule. docs/calendario_2027.md\n")
        for d, t, tema in MSG:
            if t == "A": f.write(f"Marcante | data: {d} | {tema}\n")
    with open("/home/claude/estudio-ia/pautas/oracoes_longas.txt", "a") as f:
        f.write("\n# ===== CALENDÁRIO 2027: 'data' = dia em que VAI AO AR (roteirize no dia anterior)\n")
        for d, t, tema in MSG:
            if t == "O": f.write(f"data: {d} | {tema}\n")
    with open("/home/claude/estudio-ia/pautas/antes_de_nos.txt", "a") as f:
        f.write("\n# ===== CALENDÁRIO 2027 (diretor, 26/12/2026). 'mês: MM/AAAA' = só use naquele mês, na ordem; 'data:' = só naquele dia.\n"
                "# Tendências do Radar e notícias de descobertas passam NA FRENTE. Todo DOC sai com o teaser de ~25 s.\n")
        for m, t, tema in ADN:
            f.write(f"{t} | mês: {m} | {tema}\n")
    by = collections.defaultdict(lambda: {"m": [], "a": []})
    for d, t, tema in MSG: by[int(d[3:5])]["m"].append(f"- **{d[:5]}** {'🙏 Oração longa' if t=='O' else 'Animação'}: {tema}")
    for m, t, tema in ADN: by[int(m[:2])]["a"].append(f"- {t}: {tema}")
    temas = {1:("O que a Bíblia diz (ou não diz) · Reis","Gigantes do Jurássico"),2:("Heróis improváveis · Carnaval e Cinzas","Predadores · Dia de Darwin"),
             3:("Quaresma → Semana Santa (Páscoa 28/03)","Mares pré-históricos"),4:("Depois da ressurreição","Extinções em massa · Dia da Terra"),
             5:("Mães da Bíblia (09/05) · Pentecostes (16/05)","Fósseis famosos · Dia dos Museus"),6:("Amor e família · Dia dos Namorados","Dinossauros do Brasil"),
             7:("Viagens da Bíblia (férias)","Era do Gelo e megafauna"),8:("Pais da Bíblia (08/08)","Pterossauros"),
             9:("Setembro Amarelo: esperança (CVV 188)","Antes dos dinossauros"),10:("Crianças da Bíblia (12/10)","Monstros reais · Dia das Crianças"),
             11:("Esperança e gratidão · Finados","Dinossauros vivos hoje"),12:("Advento · Dia da Bíblia · Natal","O último dia + retrospectiva 2027")}
    with open("/home/claude/estudio-ia/docs/calendario_2027.md", "w") as f:
        f.write("# Calendário editorial 2027\n\nFonte: ferramentas/calendario_2027.py (gera as pautas). Datas móveis conferidas: Carnaval 09/02, Cinzas 10/02, "
                "Ramos 21/03, Sexta-feira Santa 26/03, Páscoa 28/03, Mães 09/05, Pentecostes 16/05, Pais 08/08, Dia da Bíblia 12/12.\n"
                "Regras: datas valem só no dia; tendências e notícias passam na frente; os Shorts do dia a dia continuam saindo da pauta normal.\n")
        for m in range(1, 13):
            f.write(f"\n## {meses[m-1].capitalize()} — Mensageiro: {temas[m][0]} | Antes de Nós: {temas[m][1]}\n\n**Mensageiro**\n")
            f.write("\n".join(by[m]["m"]) + "\n\n**Antes de Nós**\n" + "\n".join(by[m]["a"]) + "\n")
    print(len(MSG), "itens Mensageiro;", len(ADN), "itens Antes de Nós")
