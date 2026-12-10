"""Muda a visibilidade de vídeos do YouTube (tirar do ar sem apagar). VIDEOS=id1,id2 PRIVACIDADE=private|unlisted|public"""
import os
import requests

tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_TOKEN"], "grant_type": "refresh_token"}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
priv = os.getenv("PRIVACIDADE", "private")
assert priv in ("private", "unlisted", "public"), priv
for vid in [v.strip() for v in os.environ["VIDEOS"].split(",") if v.strip()]:
    atual = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H,
                         params={"part": "status", "id": vid}).json().get("items", [])
    if not atual:
        print("VIDEO", vid, "não encontrado neste canal"); continue
    st = atual[0]["status"]
    st["privacyStatus"] = priv
    st.pop("publishAt", None)
    r = requests.put("https://www.googleapis.com/youtube/v3/videos", headers=H, params={"part": "status"},
                     json={"id": vid, "status": st})
    print("VIDEO", vid, "->", priv, "| http", r.status_code, "" if r.ok else r.text[:300])
