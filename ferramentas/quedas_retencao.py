"""Curva de retenção dos vídeos LONGOS (YouTube Analytics, audienceWatchRatio por % do vídeo) e os trechos onde o
público mais abandona. Saída: dados/analytics/quedas_<canal>.json + resumo no log. Uso: TOKEN_ENV=... python este.py"""
import json, os, re
from datetime import date
import requests

tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ[os.getenv("TOKEN_ENV", "YT_REFRESH_TOKEN")], "grant_type": "refresh_token"}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
canal = "antes_de_nos" if "CURIOSO" in os.getenv("TOKEN_ENV", "") else "mensageiro"
lista = json.load(open(f"dados/analytics/{canal}.json"))["lista"]
longos = [v for v in lista if v["dur_s"] >= 240 and v["views"] >= int(os.getenv("MIN_VIEWS", "25"))]
saida = []
def mmss(s): return f"{int(s)//60}:{int(s)%60:02d}"
for v in sorted(longos, key=lambda v: -v["views"])[:int(os.getenv("MAX_VIDEOS", "25"))]:
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, params={
        "ids": "channel==MINE", "startDate": "2025-01-01", "endDate": date.today().isoformat(),
        "dimensions": "elapsedVideoTimeRatio", "metrics": "audienceWatchRatio,relativeRetentionPerformance",
        "filters": f"video=={v['id']};audienceType==ORGANIC"})
    rows = r.json().get("rows") if r.ok else None
    if not rows:
        print("sem curva:", v["id"], r.status_code, r.text[:120]); continue
    dur = v["dur_s"]
    pts = [(x[0], x[1], x[2]) for x in rows]  # (fração, quem ainda assiste, desempenho relativo)
    quedas = []
    for i in range(1, len(pts)):
        perda = pts[i - 1][1] - pts[i][1]
        quedas.append((perda, pts[i - 1][0] * dur, pts[i][0] * dur))
    # junta quedas vizinhas em trechos e pega as 3 maiores (ignora o 1º ponto, que é a saída natural do começo)
    top = sorted(quedas[1:], key=lambda q: -q[0])[:3]
    rec = {"id": v["id"], "titulo": v["titulo"], "dur": mmss(dur), "views": v["views"], "retencao_pct": v["retencao_pct"],
           "em_30s": round(next((p[1] for p in pts if p[0] * dur >= 30), pts[-1][1]) * 100),
           "no_meio": round(pts[len(pts) // 2][1] * 100), "no_fim": round(pts[-2][1] * 100),
           "quedas": [{"de": mmss(a), "ate": mmss(b), "perde_pp": round(p * 100, 1)} for p, a, b in sorted(top, key=lambda q: q[1])]}
    saida.append(rec)
    print(f"{v['id']} | {v['titulo'][:55]} | {rec['dur']} | 30s:{rec['em_30s']}% meio:{rec['no_meio']}% fim:{rec['no_fim']}% | quedas: "
          + ", ".join(f"{q['de']}-{q['ate']} (-{q['perde_pp']})" for q in rec["quedas"]))
os.makedirs("dados/analytics", exist_ok=True)
json.dump(saida, open(f"dados/analytics/quedas_{canal}.json", "w"), ensure_ascii=False, indent=1)
