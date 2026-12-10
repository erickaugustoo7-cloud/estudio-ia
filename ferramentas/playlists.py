"""Mantém playlists temáticas no canal (o tráfego de 'vídeos relacionados' é a maior fonte de minutos dos longos;
playlists fazem o YouTube encadear um vídeo no outro). Cria a playlist se não existir e adiciona os vídeos que casam
com as palavras-chave e ainda não estão nela. Env: YT_*, CANAL (biblico|antes_de_nos)."""
import os, re
import requests

REGRAS = {
    "antes_de_nos": [
        ("Dinossauros e Animais Pré-Históricos | Documentários", r"dinossaur|t-rex|tiranossaur|predador|megalodon|insetos? (eram )?gigante|animais gigantes|antes dos dinossauros|extinç", True),
        ("Primeiras Civilizações e a Pré-História Humana | Documentários", r"cidade|pirâmide|egíp|blocos|humanos|roupas|sapiens", True),
    ],
    "biblico": [
        ("Orações Para Dormir | Mensageiro de Fé", r"dormir|antes de dormir|esta noite|à noite", True),
        ("Natal: O Caminho Até o Natal | Mensageiro de Fé", r"natal|belém|manjedoura|pastores|magos|isaías 9|emanuel|maria|josé|isabel|zacarias|simeão|advento|milagre neste fim de ano", False),
        ("As Cartas de Paulo | Estudos Bíblicos", r"cartas de paulo", True),
    ],
}
tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_TOKEN"], "grant_type": "refresh_token"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
API = "https://www.googleapis.com/youtube/v3"
ch = requests.get(f"{API}/channels", headers=H, params={"part": "contentDetails", "mine": "true"}).json()["items"][0]
up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
def todos(pl):
    out, page = [], None
    while True:
        j = requests.get(f"{API}/playlistItems", headers=H, params={"part": "contentDetails,snippet", "playlistId": pl, "maxResults": 50, "pageToken": page}).json()
        out += j.get("items", []); page = j.get("nextPageToken")
        if not page: return out
videos = [(i["contentDetails"]["videoId"], i["snippet"]["title"]) for i in todos(up)]
durs = {}
for k in range(0, len(videos), 50):
    for v in requests.get(f"{API}/videos", headers=H, params={"part": "contentDetails", "id": ",".join(x[0] for x in videos[k:k + 50])}).json()["items"]:
        m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", v["contentDetails"]["duration"]).groups()
        durs[v["id"]] = int(m[0] or 0) * 3600 + int(m[1] or 0) * 60 + int(m[2] or 0)
mine = requests.get(f"{API}/playlists", headers=H, params={"part": "snippet", "mine": "true", "maxResults": 50}).json().get("items", [])
for nome, rx, so_longos in REGRAS[os.environ["CANAL"]]:
    pl = next((p["id"] for p in mine if p["snippet"]["title"] == nome), None)
    if not pl:
        r = requests.post(f"{API}/playlists?part=snippet,status", headers=H, json={"snippet": {"title": nome, "defaultLanguage": "pt"}, "status": {"privacyStatus": "public"}})
        print("criada:", nome, r.status_code, r.text[:120]); pl = r.json().get("id")
        if not pl: continue
    ja = {i["contentDetails"]["videoId"] for i in todos(pl)}
    novos = [(vid, t) for vid, t in reversed(videos) if re.search(rx, t, re.I) and vid not in ja and (durs.get(vid, 0) >= 240 or not so_longos)]
    for vid, t in novos:
        r = requests.post(f"{API}/playlistItems?part=snippet", headers=H, json={"snippet": {"playlistId": pl, "resourceId": {"kind": "youtube#video", "videoId": vid}}})
        print(f"  + {nome[:30]} <- {t[:60]}: {r.status_code}")
    print(f"{nome}: {len(ja)} já estavam, {len(novos)} novos")
