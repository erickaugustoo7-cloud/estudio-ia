"""Revisor visual: o Gemini (gratuito) olha cada cena e confere se a imagem combina com o trecho narrado.

Se a imagem estiver fora do tema, tiver texto/letras escritas ou corpos deformados, a cena é
gerada de novo pela IA de imagem com um prompt corrigido (uma tentativa por cena).
Sem GEMINI_API_KEY ou em caso de erro, o vídeo segue normalmente (a revisão é só uma camada extra).
"""
import base64
import io
import json
import re
import os
import shutil
import subprocess
import time
from pathlib import Path

import requests

from estudio.base import gemini_flash, log
from estudio.agentes import visual

API = "https://generativelanguage.googleapis.com/v1beta"
MODELO = os.getenv("GEMINI_VISAO", "")

PERGUNTA = """Você revisa imagens de um vídeo vertical. Canal: {canal}.
Trecho narrado nesta cena: "{trecho}"
Descrição pedida para a imagem: "{prompt}"
Regras do canal: {regras}

A imagem serve para essa cena? Reprove somente se houver um problema claro:
- não tem relação com o trecho (lugar, época ou assunto errado);
- tem texto, letras, logotipo ou marca d'água visível;
- pessoas ou animais deformados (rostos derretidos, mãos/membros errados);
- quebra as regras do canal.
Responda só com JSON: {{"ok": true|false, "motivo": "curto", "novo_prompt": "prompt em inglês corrigido, se ok=false"}}"""


PERGUNTA_RIGOROSA = """Você é o controle de qualidade rigoroso de um filme bíblico cinematográfico. Canal: {canal}.
Trecho narrado nesta cena: "{trecho}"
Descrição pedida para a imagem: "{prompt}"
Época e lugar desta cena: {epoca}
Regras do canal: {regras}

Examine a imagem inteira com atenção, incluindo cantos, fundo e horizonte, e responda a cada item:
1. Há QUALQUER objeto moderno? Exemplos: poste de luz, luminária, fio elétrico, estrada asfaltada ou pavimentada,
   cerca de arame, banco ou mesa de madeira moderna, celular, telefone, papel/cartão, garrafa, copo de vidro,
   telhado vermelho de telha moderna, prédio, casa moderna, carro, roupa moderna (terno, jaqueta, calça jeans).
2. Há rosto humano visível, ou pessoa grande/em primeiro plano como assunto (mãos são permitidas só se pedidas)?
3. Há multidão, fila de pessoas ou gente que a descrição não pediu?
4. A arquitetura e a paisagem combinam com a época e o lugar DESTA cena (indicados acima)?
   Ex.: colunas egípcias numa cena no Egito estão certas; num acampamento de pastores em Canaã, não.
5. Há corpo, mão ou objeto deformado, texto, letras ou marca d'água?
6. A imagem representa o que a descrição pede (os elementos principais estão lá)?
Itens 1, 2, 3 e 5: na dúvida, reprove. Estátuas com rosto também contam como rosto.
Itens 4 e 6: reprove só se estiver claramente errado (cultura ou época trocada, elemento principal ausente).
Não exija nada além da descrição: a imagem não precisa contar a história inteira do trecho.
Responda só com JSON: {{"ok": true|false, "motivo": "curto, citando o item que falhou", "novo_prompt": "prompt em inglês corrigido e mais simples (sem mencionar pessoas que não devem aparecer), se ok=false"}}"""


# 11/12 (Revisor, #479 Durupınar e #480 Velociraptor): o item 1 ("nada moderno") era aplicado a cenas de HOJE
# (museu, amostras de solo, testemunho de sondagem, monte Ararat hoje) → todas as opções reprovadas e o vídeo saiu
# com a MESMA imagem em 2 a 4 cenas. Em cena de hoje, o cenário normal de hoje é permitido.
EPOCA_HOJE = re.compile(r"\b(today|present[- ]day|modern day|nowadays|museum|lab(?:oratory)?)\b|\bhoje\b", re.I)
HOJE_ITEM1 = """
ATENÇÃO: esta cena se passa HOJE (época acima). No item 1, objetos normais desse cenário NÃO são erro: vitrine, base ou
iluminação de museu, mesa, caixa, sacos e etiquetas lisas de amostra, testemunho de sondagem, ferramenta de campo,
estrada, cerca ou poste ao longe. Reprove no item 1 só o que contradiz a descrição (carro em primeiro plano, prédio
no lugar da paisagem pedida). Letras legíveis continuam proibidas (item 5) e gente continua proibida (itens 2 e 3)."""


# 18/12 (Revisor, #537): passou um CRÂNIO HUMANO ao lado do fóssil e uma "garra" que era uma lâmina solta no chão;
# e um dinossauro certo foi reprovado por "não ser filme bíblico".
# 30/12 (Revisor, #600 Crosspelta): o anquilossauro saiu como TERÓPODE dentuço sem placas nas 5 cenas e passou.
# 30/12 (Revisor, #601 Crosspelta 2ª): saiu ceratopsiano com babado, chifres e orelhas, e a cena 1 repetida 3x.
PRE_HISTORIA_ITEM6 = """
ATENÇÃO: este canal é um documentário de PRÉ-HISTÓRIA, não um filme bíblico: dinossauros, fósseis e bichos extintos são
o assunto normal. Reprove no item 6 se aparecer crânio ou esqueleto HUMANO que a descrição não pediu, ou se a parte do
bicho descrita (garra, dente, chifre) aparecer solta, como faca, lâmina ou ferramenta, em vez de presa ao corpo.
CONTE os membros e as cabeças do bicho: nenhum dinossauro, réptil ou mamífero tem mais de quatro membros. Reprove no item 6
se houver pata ou braço sobrando (ex.: saurópode de quatro patas com mais dois braços no peito) ou duas cabeças.
CONFIRA O TIPO DE CORPO pedido: se a descrição pede bicho de quatro patas, baixo, com bico ou armadura de placas
(anquilossauro, estegossauro), reprove no item 6 se a imagem mostrar boca cheia de dentes afiados, corpo em pé ou de
duas patas (como T. rex ou raptor) ou pele lisa sem as placas pedidas. Se a descrição pede ANQUILOSSAURO, reprove também
se houver babado (folho) no pescoço, chifre no focinho ou na testa (como Triceratops) ou ORELHAS: isso é ceratopsiano.
"""

PERGUNTA_STOCK = """Este é um quadro de um vídeo de banco de imagens (Pixabay) usado como fundo num vídeo do canal {canal}
({regras}). Trecho narrado: "{trecho}". Examine a imagem inteira, inclusive fundo e cantos.
Reprove SÓ se houver algo destes: pessoa (mesmo pequena ao fundo) ou parte do corpo; prédio, casa, igreja, castelo ou
qualquer construção; veículo ou máquina (carro, trator, barco a motor, avião), inclusive PARTE de barco ou navio
visto de dentro (convés, grade, corrimão, cabo de amarração); poste, fio elétrico, cerca, estrada
asfaltada; texto, letreiro, logotipo ou marca d'água. Paisagem natural, céu, mar, plantas e animais comuns estão OK.
Responda só com JSON: {{"ok": true|false, "motivo": "curto"}}"""


def _miniatura(img: Path, largura: int = 432) -> str:
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(img), "-vf", f"scale={largura}:-2",
                          "-q:v", "5", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout
    return base64.b64encode(out).decode()


PERGUNTA_NOVELA = """Você é o controle de qualidade de uma novela cristã ilustrada passada no Brasil de hoje. Canal: {canal}.
Trecho narrado nesta cena: "{trecho}"
Descrição pedida para a imagem: "{prompt}"
Época e lugar: {epoca}
Personagens e regras: {regras}
Responda com rigor, item por item:
1. Rostos, mãos ou corpos deformados (olhos tortos, dedos a mais, membros fundidos)? Se houver, reprove.
2. Texto, letras, logotipos ou marcas d'água na imagem? Se houver, reprove.
3. Os personagens pedidos aparecem e combinam com a descrição (idade, gênero, cabelo, roupa)? Reprove só se estiver claramente errado.
4. A cena mostra o que o trecho conta (lugar, ação, emoção)? Reprove só se estiver claramente diferente.
5. Algo impróprio para um canal cristão familiar (sensualidade, violência gráfica, símbolos de outras religiões em destaque)? Se houver, reprove.
Responda só JSON: {{"ok": true/false, "motivo": "curto, em português", "novo_prompt": "prompt corrigido em inglês, se reprovou"}}"""


PERGUNTA_DOCUMENTARIO = """Você é o controle de qualidade de um documentário histórico realista (estilo National Geographic). Canal: {canal}.
Trecho narrado nesta cena: "{trecho}"
Descrição pedida para a imagem: "{prompt}"
Época e lugar: {epoca}
Responda com rigor, item por item:
1. Há QUALQUER objeto moderno (roupa moderna, construção, estrada, poste, plástico, metal industrial, óculos, relógio)? Reprove.
2. Há nudez (seios, nádegas ou genitais visíveis)? Reprove — o canal precisa ser seguro para anúncios.
3. Rostos, mãos, corpos ou animais deformados (dedos a mais, membros fundidos, olhos tortos)? Reprove.
4. Texto, letras, logotipos ou marca d'água? Reprove.
5. A imagem mostra o que a descrição pede (época, lugar, ação)? Reprove só se estiver claramente diferente.
Pessoas pré-históricas realistas são PERMITIDAS e desejadas quando a descrição pede.
Responda só JSON: {{"ok": true/false, "motivo": "curto, em português", "novo_prompt": "prompt corrigido em inglês, se reprovou"}}"""


PERGUNTA_DESENHO = """Você é o controle de qualidade de um canal de vídeos explicativos em DESENHO 2D (cartum de traço grosso,
cores fortes, personagens simples de cabeça redonda). Canal: {canal}.
Trecho narrado nesta cena: "{trecho}"
Descrição pedida para a imagem: "{prompt}"
Mundo e regras: {epoca}. {regras}
Responda com rigor, item por item:
1. A imagem é um DESENHO 2D no estilo pedido (não foto, não 3D realista)? Se não for, reprove.
2. Texto, letras, números, logotipos ou marca d'água desenhados na imagem? Reprove.
3. Personagens com corpo quebrado (membros a mais, fundidos, cabeça cortada, rosto borrado)? Reprove.
4. A cena mostra o que o trecho conta (ação, lugar, emoção)? Reprove só se estiver claramente diferente.
5. Algo impróprio para todas as idades (sangue, violência gráfica, sensualidade)? Reprove.
Responda só JSON: {{"ok": true/false, "motivo": "curto, em português", "novo_prompt": "prompt corrigido em inglês, se reprovou"}}"""


def _avaliar(chave, canal, cena, img, rigoroso=False) -> dict:
    modelo_pergunta = PERGUNTA_STOCK if cena.get("stock") else PERGUNTA_DESENHO if canal.get("desenho") else \
        PERGUNTA_DOCUMENTARIO if canal.get("documentario") else \
        PERGUNTA_NOVELA if canal.get("moderno") else (PERGUNTA_RIGOROSA if rigoroso else PERGUNTA)
    epoca = cena.get("epoca_imagem") or canal.get("epoca_imagem", "a da narração")
    texto = modelo_pergunta.format(canal=canal["nome"], trecho=cena.get("trecho", ""), epoca=epoca,
                            prompt=cena.get("prompt_imagem", ""),
                            regras=canal.get("regra_visual_pessoas", "nenhuma"))
    if modelo_pergunta is PERGUNTA_RIGOROSA and (cena.get("museu") or EPOCA_HOJE.search(epoca)):
        texto += HOJE_ITEM1  # 11/12 (Revisor, #479/#480): cena de hoje reprovada por mesa, saco, poste, vitrine
    if modelo_pergunta is PERGUNTA_RIGOROSA and canal["nome"] == "Antes de Nós":
        texto += PRE_HISTORIA_ITEM6
    corpo = {"contents": [{"parts": [{"inline_data": {"mime_type": "image/jpeg", "data": _miniatura(img, 896 if rigoroso else 432)}},
                                     {"text": texto}]}],
             "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1}}
    # o "lite" responde bem mais rápido e basta para checar tema/texto/deformações
    modelos = [MODELO or "gemini-flash-lite-latest", gemini_flash(), "gemini-flash-latest"]
    if rigoroso:  # filmes: o modelo mais forte primeiro (o lite deixava passar poste, celular, terno)
        modelos = [gemini_flash(), "gemini-flash-latest", "gemini-flash-lite-latest"]
    r = None
    for modelo in dict.fromkeys(modelos):  # tenta o mais novo; se estiver sobrecarregado, outro
        for espera in (0, 8):
            time.sleep(espera)
            c = corpo
            if re.match(r"gemini-3", modelo):  # modelos 3.x pensam muito por padrão: checklist não precisa
                c = {**corpo, "generationConfig": {**corpo["generationConfig"], "thinkingConfig": {"thinkingLevel": "low"}}}
            try:
                r = requests.post(f"{API}/models/{modelo}:generateContent", params={"key": chave}, json=c,
                                  timeout=90 if rigoroso else 40)
                if r.status_code == 400 and c is not corpo:  # modelo não aceita thinkingLevel: manda sem
                    r = requests.post(f"{API}/models/{modelo}:generateContent", params={"key": chave}, json=corpo,
                                      timeout=90 if rigoroso else 40)
            except requests.RequestException:
                continue  # demorou: tenta de novo / outro modelo
            if r.ok:
                v = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                if isinstance(v, list):  # às vezes o Gemini devolve [ {...} ]
                    v = next((x for x in v if isinstance(x, dict)), {"ok": False, "motivo": "resposta inválida"})
                return v
            if r.status_code not in (429, 500, 503):
                break
    reserva = _avaliar_modelscope(texto, img, rigoroso)  # Gemini sem cota/fora do ar: revisor reserva (24/11)
    if reserva is not None:
        return reserva
    raise RuntimeError(f"HTTP {r.status_code}" if r is not None else "sem resposta do Gemini")


def _avaliar_modelscope(texto: str, img, rigoroso: bool = False):
    """Revisor reserva: Qwen3.5 (vê imagens) pela API gratuita do ModelScope. Devolve None se não der."""
    tok = os.getenv("MODELSCOPE_TOKEN")
    if not tok:
        return None
    url = f"data:image/jpeg;base64,{_miniatura(img, 896 if rigoroso else 512)}"
    for modelo in ("Qwen/Qwen3.5-35B-A3B", "Qwen/Qwen3.5-27B", "Qwen/Qwen3.5-122B-A10B"):
        try:
            r = requests.post("https://api-inference.modelscope.ai/v1/chat/completions", timeout=120,
                              headers={"Authorization": f"Bearer {tok}"},
                              json={"model": modelo, "temperature": 0.1, "messages": [{"role": "user", "content": [
                                  {"type": "image_url", "image_url": {"url": url}},
                                  {"type": "text", "text": texto + "\n\nResponda SÓ o objeto JSON pedido, sem ``` nem texto extra."}]}]})
            if not r.ok:
                continue
            bruto = r.json()["choices"][0]["message"]["content"]
            m = re.search(r"\{.*\}", bruto, re.S)
            v = json.loads(m.group(0)) if m else None
            if isinstance(v, dict) and "ok" in v:
                v["_revisor"] = modelo
                return v
        except Exception:  # noqa: BLE001
            continue
    return None


def revisar(canal: dict, cenas: list[dict], imagens: list[Path]) -> list[str]:
    """Revisa e corrige as cenas no lugar. Devolve avisos para a Issue."""
    chave = os.getenv("GEMINI_API_KEY")
    if not chave or os.getenv("SEM_REVISAO_VISUAL"):
        return []
    avisos, trocadas, falhas = [], 0, 0
    prazo = time.time() + 8 * 60  # a revisão nunca segura o vídeo por mais de ~8 minutos
    log("revisor-visual", f"modelo {MODELO or 'gemini-flash-lite-latest'} (reserva {gemini_flash()})")
    for i, (cena, img) in enumerate(zip(cenas, imagens)):
        if cena.get("imagem") or (i == 0 and canal.get("imagem_abertura")):
            continue  # imagem escolhida a dedo
        if time.time() > prazo:
            avisos.append(f"Revisão visual parou na cena {i + 1} por tempo — confira as cenas seguintes.")
            break
        try:
            v = _avaliar(chave, canal, cena, img)
        except Exception as e:  # noqa: BLE001
            log("revisor-visual", f"cena {i + 1}: não revisada ({e})")
            falhas += 1
            if falhas >= 2:  # Gemini fora do ar: não atrasa o vídeo
                avisos.append("Revisão visual não rodou (Gemini indisponível) — confira as imagens.")
                break
            continue
        falhas = 0  # só desiste após 2 falhas SEGUIDAS
        if v.get("ok", True):
            log("revisor-visual", f"cena {i + 1}: ok")
            time.sleep(4)  # respeita o limite gratuito por minuto
            continue
        log("revisor-visual", f"cena {i + 1}: reprovada ({v.get('motivo')}) — gerando outra")
        nova = dict(cena, prompt_imagem=v.get("novo_prompt") or cena.get("prompt_imagem", ""))
        tmp = img.with_name(img.stem + "_nova.jpg")
        if visual.gerar_uma(canal, nova, tmp, semente=int(time.time()) % 10**6):
            try:
                v2 = _avaliar(chave, canal, nova, tmp)
            except Exception:  # noqa: BLE001
                v2 = {"ok": True}
            if v2.get("ok", True):
                shutil.move(tmp, img)
                trocadas += 1
                log("revisor-visual", f"cena {i + 1}: substituída")
                continue
        avisos.append(f"Cena {i + 1}: a revisão visual apontou \"{v.get('motivo')}\" e não achou substituta — confira.")
        time.sleep(4)
    if trocadas:
        avisos.append(f"Revisor visual trocou {trocadas} cena(s) que estavam fora do tema.")
    return avisos
