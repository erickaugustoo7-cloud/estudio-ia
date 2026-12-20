"""Situação de vídeos no YouTube (processamento, visibilidade, restrições, views). VIDEOS=id1,id2 TOKEN_NOME=..."""
import json, os
import requests

tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_TOKEN"], "grant_type": "refresh_token"}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
ids = os.getenv("VIDEOS", "").strip()
if not ids or ids == "ultimos":  # sem ids: os 25 últimos envios do canal
    ch = requests.get("https://www.googleapis.com/youtube/v3/channels", headers=H, params={"part": "contentDetails", "mine": "true"}).json()
    pl = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    j = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", headers=H,
                     params={"part": "contentDetails", "playlistId": pl, "maxResults": 25}).json()
    ids = ",".join(i["contentDetails"]["videoId"] for i in j.get("items", []))
r = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=30, params={
    "part": "snippet,status,processingDetails,statistics,contentDetails", "id": ids})
print("status http", r.status_code)
for v in r.json().get("items", []):
    print("VIDEO", v["id"], "|", v["snippet"]["title"][:70])
    print("  publicado:", v["snippet"].get("publishedAt"), "| canal:", v["snippet"].get("channelTitle"))
    print("  status:", json.dumps(v.get("status"), ensure_ascii=False))
    print("  processamento:", json.dumps(v.get("processingDetails"), ensure_ascii=False))
    print("  stats:", json.dumps(v.get("statistics")), "| duração:", v["contentDetails"].get("duration"),
          "| restrições:", json.dumps(v["contentDetails"].get("regionRestriction")), "| contentRating:", json.dumps(v["contentDetails"].get("contentRating")))

if os.getenv("DETALHE"):
    for v in r.json().get("items", []):
        sn = v["snippet"]
        print("DETALHE", v["id"], "| cat", sn.get("categoryId"), "| lang", sn.get("defaultLanguage"), sn.get("defaultAudioLanguage"),
              "| tags", sn.get("tags"), "| madeForKids", v["status"].get("madeForKids"), "| selfDeclared", v["status"].get("selfDeclaredMadeForKids"))
        print("   DESC:", (sn.get("description") or "")[:500].replace("\n", " / "))
