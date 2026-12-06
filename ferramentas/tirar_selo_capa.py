"""Tira o selo "FILME COMPLETO" (caixa preta com letras amarelas, canto inferior esquerdo) das capas já publicadas.
Varre os vídeos longos do canal, baixa a miniatura atual, detecta o selo e, se SECO != 1, reenvia a capa sem ele.
Env: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_TOKEN, SECO=1 (só lista)."""
import io, os
import numpy as np, requests, cv2
from PIL import Image

tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_TOKEN"], "grant_type": "refresh_token"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
API = "https://www.googleapis.com/youtube/v3"
up = requests.get(f"{API}/channels", headers=H, params={"part": "contentDetails,snippet", "mine": "true"}).json()["items"][0]
print("canal:", up["snippet"]["title"])
pl = up["contentDetails"]["relatedPlaylists"]["uploads"]
ids, page = [], None
while True:
    j = requests.get(f"{API}/playlistItems", headers=H, params={"part": "contentDetails", "playlistId": pl, "maxResults": 50, "pageToken": page}).json()
    ids += [i["contentDetails"]["videoId"] for i in j.get("items", [])]
    page = j.get("nextPageToken")
    if not page:
        break
def dur(s):
    import re
    h, m, sec = (int(x) if x else 0 for x in re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s).groups())
    return h * 3600 + m * 60 + sec
achados = 0
for k in range(0, len(ids), 50):
    for v in requests.get(f"{API}/videos", headers=H, params={"part": "snippet,contentDetails", "id": ",".join(ids[k:k + 50])}).json()["items"]:
        if dur(v["contentDetails"]["duration"]) < 240:
            continue
        th = v["snippet"]["thumbnails"]; url = (th.get("maxres") or th.get("standard") or th.get("high"))["url"]
        im = np.array(Image.open(io.BytesIO(requests.get(url, timeout=30).content)).convert("RGB").resize((1280, 720)))
        zona = im[640:682, 40:560].astype(int)
        preto = (zona.max(axis=2) < 40)
        amarelo = (zona[..., 0] > 200) & (zona[..., 1] > 160) & (zona[..., 2] < 110)
        cols = np.where(preto.mean(axis=0) > 0.55)[0]
        tem = 160 < len(cols) < 280 and amarelo.sum() > 250  # largura do "FILME COMPLETO" (outros selos ficam)
        print(("SELO " if tem else "ok   ") + v["id"], v["snippet"]["title"][:70], f"(preto {len(cols)}, amarelo {amarelo.sum()})")
        if not tem:
            continue
        achados += 1
        x1, x2 = 40 + cols.min() - 10, 40 + cols.max() + 14
        mask = np.zeros((720, 1280), np.uint8); mask[626:694, max(0, x1):min(1280, x2)] = 255
        bgr = cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
        out = cv2.inpaint(bgr, mask, 11, cv2.INPAINT_TELEA)
        nome = f"sem_selo_{v['id']}.jpg"; cv2.imwrite(nome, out, [cv2.IMWRITE_JPEG_QUALITY, 92])
        if os.getenv("SECO") == "1":
            continue
        r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={v['id']}",
                          headers={**H, "Content-Type": "image/jpeg"}, data=open(nome, "rb").read(), timeout=120)
        print("   capa:", r.status_code, r.text[:150])
print("total com selo:", achados)
