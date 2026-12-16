"""SEO do canal: lê palavras-chave/descrição do canal, pesquisa as tags dos vídeos mais vistos do nicho (o que a vidIQ
mostra) e, com APLICAR=1, grava as palavras-chave do canal (brandingSettings.channel.keywords).
Env: TOKEN_ENV, BUSCAS="consulta1;consulta2", PALAVRAS='"oração para dormir" salmos ...', APLICAR."""
import collections, os, requests
API = "https://www.googleapis.com/youtube/v3"
tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ[os.getenv("TOKEN_ENV", "YT_REFRESH_TOKEN")], "grant_type": "refresh_token"}).json()
print("escopos:", tok.get("scope"))
H = {"Authorization": f"Bearer {tok['access_token']}"}
c = requests.get(f"{API}/channels", headers=H, params={"part": "brandingSettings,snippet", "mine": "true"}).json()["items"][0]
bs = c["brandingSettings"]
print("CANAL:", c["snippet"]["title"])
print("PALAVRAS-CHAVE ATUAIS:", bs.get("channel", {}).get("keywords", "(nenhuma)"))
print("DESCRIÇÃO ATUAL:", (bs.get("channel", {}).get("description") or "")[:400].replace("\n", " / "))
cont, canais = collections.Counter(), collections.Counter()
for q in [x for x in os.getenv("BUSCAS", "").split(";") if x.strip()]:
    s = requests.get(f"{API}/search", headers=H, params={"part": "snippet", "q": q, "type": "video", "order": "viewCount",
                     "regionCode": "BR", "relevanceLanguage": "pt", "maxResults": 25}).json()
    ids = [i["id"]["videoId"] for i in s.get("items", [])]
    if not ids:
        print("busca sem resultado:", q, str(s)[:150]); continue
    vs = requests.get(f"{API}/videos", headers=H, params={"part": "snippet,statistics", "id": ",".join(ids)}).json()["items"]
    print(f"\nBUSCA '{q}': {len(vs)} vídeos")
    for v in vs:
        canais[v["snippet"]["channelTitle"]] += 1
        for t in v["snippet"].get("tags", []):
            cont[t.lower().strip()] += 1
print("\nCANAIS QUE MAIS APARECEM:", canais.most_common(12))
print("\nTAGS MAIS USADAS PELOS VÍDEOS MAIS VISTOS:")
for t, n in cont.most_common(60):
    print(f"  {n:>3}  {t}")
if os.getenv("APLICAR") == "1" and (os.getenv("PALAVRAS") or os.getenv("DESCRICAO")):
    if os.getenv("PALAVRAS"):
        bs.setdefault("channel", {})["keywords"] = os.environ["PALAVRAS"][:500]
    if os.getenv("DESCRICAO"):
        bs.setdefault("channel", {})["description"] = os.environ["DESCRICAO"].replace("\\n", "\n")[:1000]
    r = requests.put(f"{API}/channels", headers=H, params={"part": "brandingSettings"},
                     json={"id": c["id"], "brandingSettings": {"channel": bs["channel"]}})
    print("\nAPLICAR palavras-chave:", r.status_code, r.text[:300] if not r.ok else "ok")
