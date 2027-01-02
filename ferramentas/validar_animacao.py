"""Confere um roteiro animado contra as regras fixas (docs/REGRAS_FIXAS.md). Uso: python ferramentas/validar_animacao.py <arquivo>"""
import json
import re
import sys

PESSOAS = r"\b(man|woman|women|men|person|people|jesus|mary|maria|disciples?|servants?|bride|groom|couple|guests?|" \
          r"angel|crowd|boy|girl|child|children|figure|figures|silhouettes?|bearded|robe)\b"
PERMITIDO = r"\b(hands?|arms?)\b|tiny distant|tiny winged|far away in the distance|tiny figures"
MODERNO = r"\b(glass|bottle|electric|bulb|plastic|modern)\b"

r = json.load(open(sys.argv[1], encoding="utf-8"))
erros = []
cenas = r.get("cenas", [])
palavras = sum(len(c["trecho"].split()) for c in cenas)
oracao = bool(r.get("cauda_musical_min")) or r.get("tipo") == "oracao"
estudo = r.get("tipo") in ("estudo", "documentario")  # estudos e documentários longos com vídeos reais/museus
novela = bool(r.get("moderno"))
if r.get("tipo") == "novela":  # novela cristã de hoje: personagens fixos com rosto, gancho no começo e "siga" no fim
    dialogo = any(c.get("personagem") for c in r.get("cenas", []))
    lim_c, lim_p, lim_t = ((8, 20), (140, 260), (2, 40)) if dialogo else ((8, 14), (150, 260), (6, 40))
    for c in r.get("cenas", []):  # novela com falas: toda fala precisa de uma voz definida
        q = (c.get("personagem") or "Narrador").split(" (")[0]
        if c.get("personagem") and q != "Narrador" and q not in r.get("vozes", {}):
            erros.append(f"personagem '{q}' sem voz em \"vozes\"")
    if not r.get("personagens_regra"):
        erros.append("novela sem personagens_regra (ficha visual fixa dos personagens)")
    if "sig" not in (r["cenas"][-1]["trecho"].lower() if r.get("cenas") else ""):
        erros.append("última cena precisa pedir para seguir (ex.: 'Siga para ver a parte 2')")
elif r.get("tipo") == "tiktok":  # curto do TikTok (docs/MANUAL_TIKTOK.md)
    if "sig" not in (r["cenas"][-1]["trecho"].lower() if r.get("cenas") else ""):
        erros.append("última cena precisa pedir para seguir (ex.: 'Siga para mais')")
    if sum(bool(c.get("animar")) for c in r.get("cenas", [])) > 1:
        erros.append("TikTok: no máximo 1 cena animada (a do gancho)")
    if r.get("plataformas") != ["facebook"]:
        erros.append('TikTok: plataformas deve ser ["facebook"] (TikTok é postado à mão; Instagram e YouTube ficam de fora)')
    if len(r.get("gancho_tela", "").split()) > 5 or not r.get("gancho_tela"):
        erros.append("TikTok: gancho_tela de 1 a 5 palavras")
elif r.get("tipo") in ("salmo", "historia") and "sig" not in (r["cenas"][-1]["trecho"].lower() if r.get("cenas") else ""):
    erros.append("última cena precisa convidar a seguir (ex.: 'Siga o Mensageiro de Fé para ouvir um salmo por dia')")
if r.get("tipo") == "novela":
    pass  # limites já definidos acima
elif r.get("tipo") == "tiktok":  # 15–30 s: gancho falado, 1 virada, convite a seguir
    lim_c, lim_p, lim_t = (4, 7), (35, 75), (4, 22)
elif r.get("tipo") == "historia":  # história narrada com a voz do Eric, sem GPU (70–90 s)
    lim_c, lim_p, lim_t = (7, 12), (140, 240), (6, 40)
elif r.get("tipo") == "salmo":  # Salmos narrados: texto bíblico corrido sobre poucas imagens (1–2 min)
    lim_c, lim_p, lim_t = (3, 8), (120, 420), (8, 120)
elif r.get("formato") == "horizontal":  # vídeo longo do YouTube (docs/MANUAL_LONGOS.md)
    lim_c, lim_p, lim_t, max_anim = ((40, 90), (1200, 1900), (6, 60), 0) if r.get("canal") == "e_se" else \
                                    ((30, 70), (1450, 1800), (12, 70), 6) if oracao else \
                                    ((30, 70), (1450, 1800), (12, 70), 0) if r.get("tipo") == "estudo" else \
                                    ((45, 70), (1700, 2200), (12, 90), 0) if r.get("tipo") == "documentario" else \
                                    ((60, 160), (2600, 6000), (12, 90), 0) if estudo else \
                                    ((60, 110), (900, 1400), (3, 30), 10)
    if estudo:
        if len(r.get("capitulos", [])) < 6:
            erros.append("estudo: faltam capitulos (um por parte da carta, mínimo 6)")
        if not any("inscrev" in c["trecho"].lower() for c in cenas[:12]):
            erros.append("estudo: convite para se inscrever no começo (até a cena 12)")
        if not any("inscreva" in c["trecho"].lower() for c in cenas[-3:]):
            erros.append("estudo: convite para se inscrever nas 3 últimas cenas")
        if r.get("tipo") != "documentario" and sum(bool(c.get("busca_video") or c.get("acervo")) for c in cenas) < len(cenas) * 0.8:
            erros.append("estudo: cada cena precisa de busca_video (Pixabay) ou acervo (museu), em inglês")
    # 01/01/2027 (análise): do ep. 12 ao 18, 1/4 a 1/3 das cenas viraram vídeo genérico de banco (praia, oceano,
    # deserto) e a retenção no meio do documentário caiu de ~28% (eps 5–9, quase sem banco) para 5–8%.
    # Documentário: 10–13 min, no máximo 6 cenas de banco, o resto imagem própria do bicho/lugar.
    if r.get("tipo") == "documentario":
        n_banco = sum(bool(c.get("busca_video")) for c in cenas)
        if n_banco > 6:
            erros.append(f"documentário: {n_banco} cenas de vídeo de banco (máx. 6) — o público sai quando o bicho some "
                         "da tela (eps 17–18: meio do vídeo a 5–8%). Troque por imagem própria (prompt_imagem).")
    for campo in ("titulo_youtube", "texto_capa", "cena_capa", "legenda", "hashtags"):
        if not r.get(campo) and r.get(campo) != 0:
            erros.append(f"falta o campo {campo}")
    if oracao and r.get("cauda_musical_min"):
        erros.append("oração: sem cauda de música (desde 16/11 o vídeo é 10–13 min de oração falada (decisão do Eric, 25/11)); apague cauda_musical_min")
    if oracao and len(r.get("capitulos", [])) < 4:
        erros.append("oração: faltam capitulos (4–8 partes, ex.: Acolhida, Pela mente, Pela família, Promessas, Bênção)")
    if not oracao and not estudo and len(r.get("capitulos", [])) < 3:
        erros.append("filme sem capitulos (mínimo 3) — veja docs/MANUAL_LONGOS.md")
    for linha in r.get("texto_capa", []):
        if len(linha.split()) > 3:
            erros.append(f"texto_capa longo demais: '{linha}' (até 3 palavras por linha)")
    longo = oracao or estudo
    if longo:  # ESTUDO DE RETENÇÃO (18/11): gancho do título, promessa→revelação, inscrição depois da 1ª entrega
        import re as _re
        primeira = _re.split(r"(?<=[.!?…])\s+", cenas[0]["trecho"].strip())[0]
        if len(primeira.split()) > 12:
            erros.append(f"gancho: a 1ª frase tem {len(primeira.split())} palavras (máx. 12) — frase forte e específica do título")
        abertura0 = cenas[0]["trecho"].lower()
        for ruim in ("se você está assistindo", "olá", "bem-vind", "mensageiro de fé", "antes de dormir, quero",
                     "neste vídeo", "no vídeo de hoje"):
            if ruim in abertura0:
                erros.append(f"gancho: abertura genérica proibida ('{ruim}') — comece pelo fato/dor específico do título")
        # 01/01/2027: orações que abrem repetindo o título como PERGUNTA ("A culpa não te deixa dormir?") seguram
        # 34–42% aos 30 s; as que abrem com um personagem bíblico num momento concreto ("Davi agradeceu a Deus no dia
        # mais humilhante da vida dele.") seguram 58–71%. A 1ª frase não pode ser pergunta.
        if oracao and primeira.rstrip().endswith("?"):
            erros.append("oração: a 1ª frase não pode ser pergunta que repete o título — abra com um personagem bíblico "
                         "num momento concreto e ligue à pessoa na frase seguinte (ex.: 'Davi agradeceu a Deus no dia "
                         "mais humilhante da vida dele. E talvez o seu dia também tenha sido pesado.')")
        # 16/12: a maior queda de retenção de 35 longos fica em 0:13–0:47, na frase de ANÚNCIO. Promessa só em meia frase.
        # 01/01/2027: nas orações a regra não se confirmou (as de "No fim desta oração, eu vou te mostrar qual é…"
        # foram as melhores, 58–71% aos 30 s): vale só para documentário e estudo.
        for i_c, c in enumerate(cenas[:5] if not oracao else []):
            for fr in _re.split(r"(?<=[.!?…])\s+", c["trecho"].strip()):
                f0 = fr.lower().lstrip("\"'“ ")
                if f0.startswith(("no fim deste", "no fim desta", "no final deste", "no final desta", "neste documentário",
                                  "nesta oração", "neste vídeo", "hoje nós vamos", "hoje vamos", "antes de começar")):
                    erros.append(f"cena {i_c}: frase de anúncio no começo ('{fr[:50]}…') — é onde o público abandona "
                                 "(REGRAS_FIXAS, primeiros 45 s). Cole a promessa num fato, em meia frase.")
        if any("inscrev" in c["trecho"].lower() for c in cenas[:5]):
            erros.append("inscrição cedo demais: o convite vem DEPOIS da 1ª entrega (entre a cena 6 e a 25), não no gancho")
        if not any("inscrev" in c["trecho"].lower() for c in cenas[5:26]):
            erros.append("falta o convite curto para se inscrever depois da 1ª entrega (entre a cena 6 e a 25)")
        rev = r.get("revelacao") or {}
        if not rev.get("o_que") or not isinstance(rev.get("promessa_cena"), int) or not isinstance(rev.get("entrega_cena"), int):
            erros.append('falta "revelacao": {"promessa_cena": N (até 3), "entrega_cena": N (no último terço), '
                         '"o_que": "o que se promete no começo e se revela no fim"} — veja MANUAL_LONGOS.md')
        else:
            if rev["promessa_cena"] > 3:
                erros.append("revelacao: a promessa precisa estar nas 4 primeiras cenas (até ~0:30)")
            if rev["entrega_cena"] < len(cenas) * 0.6:
                erros.append("revelacao: a entrega precisa ficar no último terço do vídeo")
        if (r.get("volume_musica") or 0) == 0 and any("música" in c["trecho"].lower() for c in cenas[-6:]):
            erros.append("o final fala de música, mas o vídeo não tem música")
        if oracao and sum(bool(c.get("emocao")) for c in cenas) < len(cenas) * 0.8:
            erros.append('oração: marque "emocao" nas cenas (muda o tom da voz por parte: mistério, história, ternura, revelação, paz)')
    if oracao and not any("inscreva" in c["trecho"].lower() for c in cenas[-3:]):
        erros.append("oração sem convite falado para se inscrever nas 3 últimas cenas (ex.: 'inscreva-se no canal')")
    tyt = r.get("titulo_youtube", "")
    if oracao and (not 40 <= len(tyt) <= 80 or "|" not in tyt or tyt.upper().startswith("ORAÇÃO")
                   or sum(ch.isupper() for ch in tyt) > len(tyt) * 0.5):
        erros.append("titulo_youtube: '[gancho emocional] | [tipo/referência]', 40–80 caracteres, Iniciais Maiúsculas, "
                     "sem começar por 'Oração' (MANUAL_LONGOS.md)")
    if oracao:  # tom humano (MANUAL_LONGOS.md, 16/11): acolhida falando com a pessoa + voz emocionada + capa de 3 linhas
        abertura = " ".join(c["trecho"] for c in cenas[:3]).lower()
        if "você" not in abertura:
            erros.append("oração: as 3 primeiras cenas devem falar com a PESSOA em 2ª pessoa (depois do gancho do título)")
        if not r.get("estilo_voz"):
            erros.append('oração: falta "estilo_voz" (ex.: "emocionado e íntimo, voz baixa, pausada, com ternura")')
        if len(r.get("texto_capa") or []) != 3:
            erros.append("oração: texto_capa com 3 linhas (curta / PALAVRA-CHAVE / complemento)")
        if "coment" not in " ".join(c["trecho"] for c in cenas).lower():
            erros.append("oração: convide a escrever o pedido de oração nos comentários")
    if oracao:  # Short isca: trecho forte da oração, ligado a ela pelo "Vídeo relacionado" (MANUAL_LONGOS.md)
        isca = r.get("short_isca") or {}
        ids = isca.get("cenas") or []
        if not ids:
            erros.append('falta short_isca {"cenas": [i], "texto_topo": "...", "titulo": "..."} (Short que leva à oração)')
        elif any(not (0 <= int(x) < len(cenas)) for x in ids) or max(ids) - min(ids) > 1:
            erros.append("short_isca.cenas: índices inválidos (no máximo 2 cenas seguidas)")
        else:
            texto = isca.get("trecho") or " ".join(cenas[int(x)]["trecho"] for x in range(min(ids), max(ids) + 1))
            if isca.get("trecho") and isca["trecho"] not in " ".join(cenas[int(x)]["trecho"] for x in
                                                                   range(min(ids), max(ids) + 1)):
                erros.append("short_isca.trecho precisa ser cópia exata de parte dessas cenas")
            if not 12 <= len(texto.split()) <= 45:
                erros.append(f"short_isca: {len(texto.split())} palavras (use 12–45, Short de 8–20 s)")
            if r.get("canal", "biblico") == "biblico":
                # análise de 23/11 (Eric aprovou): no Mensageiro, isca de CONSOLO falando com a pessoa rende 10x mais
                # que isca de mistério ("O detalhe que ninguém percebe" = 10–50 views; "Para quem está esperando…" = 987)
                misterio = ("ninguém percebe", "ninguem percebe", "escondid", "segredo", "detalhe", "vou te mostrar")
                if texto and not any(x in texto.lower() for x in ("você", "voce", "seu ", "sua ", "te ")):
                    erros.append("short_isca (Mensageiro): o trecho precisa FALAR COM A PESSOA (consolo direto, com "
                                 "'você'), não mistério — ver REGRAS_FIXAS 18")
                if any(x in (isca.get("titulo", "") + " " + isca.get("texto_topo", "")).lower() for x in misterio):
                    erros.append("short_isca (Mensageiro): título/texto_topo de mistério não funciona no canal — use "
                                 "frase de consolo ('Para quem está cansado de esperar…')")
            else:
                laco = ("?", "no final", "vou te mostrar", "vou te contar", "descobr", "ninguém", "segredo", "escond",
                        "cortou", "deixou de fora", "o que", "por que", "ninguem")
                if texto and not any(x in texto.lower() for x in laco):
                    erros.append("short_isca: o trecho precisa ser um LAÇO ABERTO (pergunta, segredo ou promessa de "
                                 "revelação) — é ele que leva a pessoa ao vídeo longo")
            if len(isca.get("texto_topo", "").split()) > 4 or not isca.get("texto_topo"):
                erros.append("short_isca.texto_topo: 1 a 4 palavras")
    if r.get("plataformas") != ["youtube"]:
        erros.append('plataformas deve ser ["youtube"]')
    if len(r.get("titulo_youtube", "")) > 100:
        erros.append("titulo_youtube com mais de 100 caracteres")
    anim = sum(bool(c.get("animar")) for c in cenas)
    if anim > max_anim:
        erros.append(f"{anim} cenas animadas (máx. {max_anim}: o Kaggle demora; o resto ganha movimento de câmera)")
elif r.get("canal") == "antes_de_nos":
    # 24/12 (E13): 6 Shorts de 13–25 s fizeram ~1.000–1.300 views cada; os de 60–70 s, 100–370. A regra de 20/12 estava
    # só no texto e a produção seguiu fazendo 60–70 s. Agora o validador barra: 30–65 palavras (~13–25 s), 4–8 cenas.
    lim_c, lim_p, lim_t = (4, 8), (30, 65), (4, 17)
else:
    lim_c, lim_p, lim_t = (8, 12), (100, 150), (6, 17)
if not lim_c[0] <= len(cenas) <= lim_c[1]:
    erros.append(f"{len(cenas)} cenas (use {lim_c[0]}–{lim_c[1]})")
if not lim_p[0] <= palavras <= lim_p[1]:
    erros.append(f"{palavras} palavras (use {lim_p[0]}–{lim_p[1]})")
for i, c in enumerate(cenas, 1):
    n = len(c["trecho"].split())
    if not lim_t[0] <= n <= lim_t[1]:
        erros.append(f"cena {i}: {n} palavras no trecho ({lim_t[0]}–{lim_t[1]})")
    p = c.get("prompt_imagem", "").lower()
    sem_neg = re.sub(r"\bno [a-z ,]+", "", p)  # ignora negações ("no faces, no people")
    sem_neg = re.sub(r"silhouettes? of (the )?(palm|tree|hill|mountain|city|temple|pyramid|ship|boat|wall|tower)\w*", "", sem_neg)
    if not novela and r.get("tipo") != "documentario" and re.search(PESSOAS, sem_neg) and not re.search(PERMITIDO, sem_neg):
        erros.append(f"cena {i}: pessoa como assunto da imagem → conte pela cena/objeto ({re.search(PESSOAS, sem_neg).group(0)})")
    if not novela and r.get("canal") != "e_se" and re.search(MODERNO, re.sub(r"\bno [a-z ]+", "", p)):
        erros.append(f"cena {i}: objeto moderno no prompt")
    # 11/12 (Revisor, #481 César/Belém): "warm glow of a clay oil lamp" virou luminária suspensa com bulbo de vidro;
    # a revisão recusou todas as opções e a cena do nascimento saiu com a imagem da cena anterior (coroa de louros).
    if re.search(r"\blamps?\b|\blanterns?\b", sem_neg) and "saucer" not in sem_neg:
        erros.append(f"cena {i}: lamparina vira luminária moderna → tire a luz de lamparina ou use "
                     "'a small open clay saucer lamp with one bare flame, no glass' sobre a mesa/chão")
    m = (c.get("prompt_movimento") or "").lower()
    if not novela and re.search(r"\b(turns?|walks?|raises?|bows?|looks? at|kneel|stands? up|sits? down)\b", m):
        erros.append(f"cena {i}: movimento de pessoa no prompt_movimento")
# 11/12 (Revisor, #476 Salmo 116): "clay oil lamps" na epoca_imagem pôs lamparina/jarro em TODAS as cenas,
# a revisão de imagens recusou 5 de 7 e o vídeo saiu com a mesma imagem (corda) em 5 cenas.
_obj = re.search(r"\b(lamps?|jars?|cups?|bread|pots?|bowls?|ropes?|scrolls?|tables?|candles?|baskets?|vessels?|volcano\w*)\b",
                 re.sub(r"\bno [a-z ,]+", "", (r.get("epoca_imagem") or "").lower()))
if _obj:
    erros.append(f"epoca_imagem com objeto de cenário ('{_obj.group(0)}'): ela é colada em TODAS as cenas — diga só lugar e época; "
                 "o objeto vai no prompt da cena que fala dele")
print("OK" if not erros else "PROBLEMAS:\n- " + "\n- ".join(erros))
sys.exit(1 if erros else 0)
