"""Fotografia da fábrica para o painel da empresa (produções, fila, publicações, métricas).
Uso: python ferramentas/painel_estado.py  → imprime um JSON compacto (< ~20 KB)."""
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = "erickaugustoo7-cloud/estudio-ia"
AGORA = datetime.now(timezone.utc)


def gh(caminho):
    r = subprocess.run(["gh", "api", caminho], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {}


def canal_do_titulo(t):
    t = t.lower()
    if "antes_de_nos" in t or "antes de nós" in t:
        return "antes_de_nos"
    if "espaco" in t or "curioso" in t:
        return "curioso"
    return "mensageiro"


def nome_roteiro(t):
    m = re.search(r"roteiros_animados/([\w\-]+)\.json", t)
    return m.group(1) if m else t[:60]


runs = gh(f"repos/{REPO}/actions/runs?per_page=40").get("workflow_runs", [])
producao, recentes = [], []
for r in runs:
    nome = r.get("name", "")
    if nome not in ("Animar", "Produzir vídeos", "kaggle-wan") and "Animar" not in r.get("display_title", "") and "roteiros" not in r.get("display_title", ""):
        continue
    item = {"titulo": nome_roteiro(r.get("display_title", "")), "canal": canal_do_titulo(r.get("display_title", "")),
            "inicio": r.get("run_started_at") or r.get("created_at"), "status": r["status"], "resultado": r.get("conclusion")}
    (producao if r["status"] in ("in_progress", "queued", "waiting") else recentes).append(item)

abertas = []
for p in (1, 2):
    abertas += gh(f"repos/{REPO}/issues?state=open&per_page=100&page={p}") or []
pend = {"mensageiro": 0, "antes_de_nos": 0, "curioso": 0}
fila, recentes_aprov = [], []
for i in abertas:
    labs = [l["name"] for l in i.get("labels", [])]
    c = "antes_de_nos" if "canal:antes_de_nos" in labs else "e_se" if "canal:e_se" in labs else "curioso" if "canal:espaco" in labs else "mensageiro"
    t = re.sub(r"^\[[^\]]+\]\s*", "", i["title"])
    if "fila" in labs:
        fila.append({"n": i["number"], "titulo": t[:70], "canal": c})
    elif "aprovacao" in labs and "vetado" not in labs and "aprovado" not in labs:
        pend[c] += 1
        if i["created_at"] > (AGORA - timedelta(days=3)).isoformat():
            recentes_aprov.append({"n": i["number"], "titulo": t[:70], "canal": c, "criado": i["created_at"]})

desde = (AGORA - timedelta(hours=36)).strftime("%Y-%m-%dT%H:%M:%SZ")
publicados = []
for i in gh(f"repos/{REPO}/issues?state=closed&labels=publicado&sort=updated&direction=desc&per_page=30&since={desde}") or []:
    labs = [l["name"] for l in i.get("labels", [])]
    c = "antes_de_nos" if "canal:antes_de_nos" in labs else "e_se" if "canal:e_se" in labs else "curioso" if "canal:espaco" in labs else "mensageiro"
    publicados.append({"n": i["number"], "titulo": re.sub(r"^\[[^\]]+\]\s*", "", i["title"])[:70], "canal": c,
                       "quando": i.get("closed_at")})

metricas = {}
for slug in ("mensageiro", "antes_de_nos"):
    f = Path(f"dados/analytics/{slug}.json")
    if f.exists():
        d = json.loads(f.read_text())
        longos = [v for v in d["lista"] if v["dur_s"] >= 300]
        metricas[slug] = {
            "gerado": d["gerado"], "inscritos": d["inscritos"], "views_total": d["views_total"], "videos": d["videos"],
            "horas_longos_90d": d["horas_longos"], "views_shorts_90d": d["views_shorts"], "views_longos_90d": d["views_longos"],
            "por_dia": [[r[0][5:], r[1], r[2], r[3]] for r in d.get("por_dia", [])][-21:],
            "top": [{"t": v["titulo"][:60], "v": v["views"], "r": v["retencao_pct"], "i": v["inscritos"], "longo": v["dur_s"] >= 300}
                    for v in sorted(d["lista"], key=lambda x: -x["views"])[:5]],
            "longos_recentes": [{"t": v["titulo"][:60], "v": v["views"], "r": v["retencao_pct"], "media_s": v["media_s"]}
                                for v in longos[:5]],
        }

print(json.dumps({"atualizado": AGORA.isoformat(timespec="minutes"), "producao": producao[:6], "recentes": recentes[:6],
                  "aguardando_aprovacao": pend, "aprovacao_recente": recentes_aprov[:6], "fila": fila[:6],
                  "publicados_36h": publicados[:8], "metricas": metricas}, ensure_ascii=False, separators=(",", ":")))
