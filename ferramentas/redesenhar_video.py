"""Designer: troca a capa e/ou o título de um vídeo JÁ PUBLICADO e registra o antes/depois para medir o efeito.
Env: VIDEO_ID, CANAL (biblico|antes_de_nos), NOVO_TITULO (opcional), CAPA_PROMPT (opcional, inglês),
     CAPA_TEXTO (3 linhas separadas por |, uma palavra com *), CAPA_SELO (opcional), ESTILO (emocional|classica)."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from estudio.agentes import publicador, visual  # noqa: E402
from estudio.base import carregar_canal  # noqa: E402

vid = os.environ["VIDEO_ID"]
slug = os.environ.get("CANAL", "biblico")
canal = carregar_canal(slug)
# capa SEM o LoRA do canal: ele foi treinado com quadros que tinham letreiro e "escreve" o nome do canal na imagem
os.environ.pop("MODELSCOPE_LORA", None); os.environ.pop("MODELSCOPE_GATILHO", None)
token_env = "YT_REFRESH_TOKEN_CURIOSO" if slug == "antes_de_nos" else "YT_REFRESH_TOKEN"
tok = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ[token_env], "grant_type": "refresh_token"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
API = "https://www.googleapis.com/youtube/v3"
v = requests.get(f"{API}/videos", headers=H, params={"part": "snippet,statistics", "id": vid}, timeout=30).json()["items"][0]
antes = {"titulo": v["snippet"]["title"], "views": int(v["statistics"].get("viewCount", 0))}
feito = {}

PREVIA = os.getenv("PREVIA") == "1"  # só gera 3 opções (artefato capa-nova) sem mexer no YouTube


def _capa(seed, thumb):
    base = Path(f"/tmp/capa_base_{seed}.png")
    cena = {"prompt_imagem": os.environ["CAPA_PROMPT"] + ", no text, no letters, no watermark", "largura": 1344, "altura": 768}
    if not (visual._modelscope(cena, base, set(), canal, seed) or visual.gerar_uma(canal, cena, base, seed)):
        return False
    linhas = [x.strip() for x in os.environ.get("CAPA_TEXTO", "").split("|") if x.strip()] or [antes["titulo"]]
    r = None
    if os.getenv("ESTILO", "emocional" if slug == "biblico" else "classica") == "emocional":
        r = publicador.capa_emocional(base, linhas, thumb, subtitulo=os.getenv("CAPA_SELO", ""), marca=canal.get("nome", ""),
                                      cor_veu=tuple(canal["cor_capa"]) if canal.get("cor_capa") else None)
    if not r:
        publicador.capa_youtube(base, linhas, thumb, selo=os.getenv("CAPA_SELO", "Documentário"), rodape="")
    return True


if os.getenv("CAPA_PROMPT") and PREVIA:
    pv = Path("dados/design/previas"); pv.mkdir(parents=True, exist_ok=True)
    for sd in (7, 21, 42):
        print("previa", sd, _capa(sd, pv / f"{vid}_{sd}.jpg"))
    sys.exit(0)

if os.getenv("CAPA_PROMPT"):
    thumb = Path("thumb_nova.jpg")
    if not _capa(int(os.getenv("SEED", "7")), thumb):
        sys.exit("não consegui gerar a imagem da capa")
    rr = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                       headers={**H, "Content-Type": "image/jpeg"}, data=thumb.read_bytes(), timeout=120)
    print("capa:", rr.status_code, rr.text[:200])
    feito["capa"] = rr.ok

if os.getenv("NOVO_TITULO"):
    sn = v["snippet"]
    corpo = {"id": vid, "snippet": {"title": os.environ["NOVO_TITULO"][:100], "categoryId": sn["categoryId"],
                                    "description": sn.get("description", ""), "tags": sn.get("tags", []),
                                    "defaultLanguage": sn.get("defaultLanguage", "pt-BR")}}
    rr = requests.put(f"{API}/videos?part=snippet", headers=H, json=corpo, timeout=30)
    print("título:", rr.status_code, rr.text[:200])
    feito["titulo"] = rr.ok

hist = Path("dados/design/historico.json")
hist.parent.mkdir(parents=True, exist_ok=True)
h = json.loads(hist.read_text()) if hist.exists() else []
h.append({"quando": datetime.now(timezone.utc).isoformat(timespec="minutes"), "canal": slug, "video": vid, "antes": antes,
          "novo_titulo": os.getenv("NOVO_TITULO"), "capa_texto": os.getenv("CAPA_TEXTO"), "feito": feito})
hist.write_text(json.dumps(h, ensure_ascii=False, indent=1))
# 12/12 (melhoria contínua): cópia da entrada para o workflow readicionar se o push der conflito no historico.json
Path(os.getenv("RUNNER_TEMP", "/tmp"), "redesenho.json").write_text(json.dumps(h[-1], ensure_ascii=False))
print("REDESENHO", json.dumps(h[-1], ensure_ascii=False))
