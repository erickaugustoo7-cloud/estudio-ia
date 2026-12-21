"""Views por dia e por fonte de tráfego (feed de Shorts, pesquisa, sugeridos...) dos últimos N dias.
A API não tem impressões nem CTR. A fonte SHORTS mostra se o YouTube parou de distribuir no feed."""
import os, datetime as dt, requests, collections
tok = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ[os.getenv("TOKEN_ENV", "YT_REFRESH_TOKEN")], "grant_type": "refresh_token"}).json()
H = {"Authorization": f"Bearer {tok['access_token']}"}
fim = dt.date.today(); ini = fim - dt.timedelta(days=int(os.getenv("DIAS", "28")))
q = lambda **p: requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, params={
    "ids": "channel==MINE", "startDate": ini.isoformat(), "endDate": fim.isoformat(), **p}).json()
r = q(dimensions="day,insightTrafficSourceType", metrics="views", sort="day")
if "rows" not in r:
    print("erro:", str(r)[:300]); raise SystemExit
tab = collections.defaultdict(dict); fontes = collections.Counter()
for d, f, v in r["rows"]:
    tab[d][f] = v; fontes[f] += v
cols = [f for f, _ in fontes.most_common(6)]
print("CANAL", os.getenv("TOKEN_ENV"), "| colunas:", cols)
for d in sorted(tab):
    print(d[5:], " ".join(f"{c[:12]}={tab[d].get(c, 0):>5}" for c in cols), "| total", sum(tab[d].values()))
r2 = q(dimensions="day,creatorContentType", metrics="views,engagedViews", sort="day")
print("\nPOR TIPO (views / engagedViews):", "rows" in r2 or str(r2)[:200])
for row in r2.get("rows", [])[-30:]:
    print("  ", row)
