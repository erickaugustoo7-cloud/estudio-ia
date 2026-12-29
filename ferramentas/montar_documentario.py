"""Converte um roteiro de documentário (markdown com "## seções") + plano visual (yaml) no JSON de produção."""
import json
import re
import sys
from pathlib import Path

import yaml

_HOJE = re.compile(r"\b(giraffes?|elephants?|whales?|herons?|geese|goose|sparrows?|birds?|rhinos?|hippos?|horses?|cows?|"
                   r"lions?|bears?|deer|snails?|dolphins?|sharks?|ostrich(?:es)?|crocodiles?|lizards?)\b", re.I)
# 29/12 (Revisor, doc 18): reserva de lugar/paisagem ("Paris old buildings", "badlands Kansas", "limestone cave tunnel")
# com "reconstruction + época" ganhava dinossauros terrestres andando no meio; sem bicho no termo, a reserva é paisagem vazia.
_BICHO = re.compile(r"saur|dino|ichthy|ictio|plesio|mosa|reptile|animal|creature|fish|skeleton|fossil|bone|skull|jaw", re.I)

md, plano, saida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
meta = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8")) if len(sys.argv) > 4 else {}
texto = md.read_text(encoding="utf-8")
secoes = [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"^## (?:[\w.]+\. )?(.+?)\n(.*?)(?=^## |\Z)", texto, re.S | re.M)]
visuais = yaml.safe_load(plano.read_text(encoding="utf-8"))
assert len(visuais) == len(secoes), f"plano visual tem {len(visuais)} seções, roteiro tem {len(secoes)}"
cenas, caps = [], []
for (titulo, corpo), plano_s in zip(secoes, visuais):
    caps.append({"cena": len(cenas), "titulo": titulo})
    frases = [f.strip() for f in re.split(r"(?<=[.!?])\s+", " ".join(l.strip() for l in corpo.splitlines() if l.strip())) if f.strip()]
    buf, k = [], 0
    def fecha():
        global k
        if not buf:
            return
        item = plano_s[k % len(plano_s)]; k += 1
        tipo, termo = next(iter(item.items())) if isinstance(item, dict) else [x.strip() for x in item.split(":", 1)]
        c = {"trecho": " ".join(buf), "prompt_imagem": f"documentary reconstruction, {termo}, {meta.get('epoca_curta', 'prehistoric')}, natural light",
             "vazia": True, "animar": False}
        if tipo == "i":  # reconstituição gerada por IA (Kaggle): o termo já é o prompt completo
            c["prompt_imagem"] = termo
            c["vazia"] = False
        else:
            c["busca_video" if tipo == "v" else "acervo"] = termo
            if tipo == "v" and _HOJE.search(termo):  # 23/12: bicho atual de comparação não leva a época pré-histórica
                c["prompt_imagem"] = f"documentary photo, {termo}, today, natural light"
            elif not _HOJE.search(termo) and not _BICHO.search(termo):  # 29/12: lugar sem bicho não ganha dinossauro
                c["prompt_imagem"] = f"documentary photo, {termo}, empty scene, no animals, no dinosaurs, no people, natural light"
        cenas.append(c); buf.clear()
    for f in frases:
        buf.append(f)
        if len(" ".join(buf).split()) >= 26:
            fecha()
    if buf and len(" ".join(buf).split()) < 14 and cenas and len(cenas) > caps[-1]["cena"]:
        cenas[-1]["trecho"] += " " + " ".join(buf); buf.clear()
    fecha()
r = {**meta, "cenas": cenas, "capitulos": caps}
saida.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(cenas), "cenas,", sum(len(c["trecho"].split()) for c in cenas), "palavras,", len(caps), "capítulos;",
      sum("acervo" in c for c in cenas), "cenas de museu")
