"""MODO RESERVA (Eric, 29/12): a empresa continua publicando SEM o Claude (assinatura parada ou tarefas sem disparar).
Roda só no GitHub. Ativo quando existe dados/modo_reserva.txt (o vigia cria; o Revisor do Claude apaga ao voltar).

  python ferramentas/modo_reserva.py produzir <mensageiro|antes_de_nos>  -> dispara o próximo roteiro do banco
  python ferramentas/modo_reserva.py revisar                             -> revisão de reserva com Gemini
  python ferramentas/modo_reserva.py oracao                              -> publica a oração revisada da noite

Banco: roteiros_animados/banco/*.json + filas roteiros_animados/banco/fila_<canal>.txt (um arquivo por linha).
No modo reserva só saem Shorts, animações e orações (sem documentários): é o que o Gemini consegue revisar com segurança."""
import base64, json, os, re, subprocess, sys, datetime as dt
from pathlib import Path
import requests

REPO = os.environ.get("GITHUB_REPOSITORY", "erickaugustoo7-cloud/estudio-ia")
FLAG = Path("dados/modo_reserva.txt")
BANCO = Path("roteiros_animados/banco")


def gh(*a, inp=None):
    r = subprocess.run(["gh", "api", *a], capture_output=True, text=True, input=inp)
    if r.returncode:
        print("gh falhou:", " ".join(a)[:120], r.stderr[:200])
    return r.stdout


def ativo():
    if not FLAG.exists():
        print("modo reserva DESLIGADO (dados/modo_reserva.txt não existe): nada a fazer")
        return False
    print("modo reserva ATIVO:", FLAG.read_text().strip()[:200])
    return True


def git_push(msg):
    subprocess.run(["git", "config", "user.name", "estudio-bot"]); subprocess.run(["git", "config", "user.email", "estudio-bot@users.noreply.github.com"])
    subprocess.run(["git", "add", "-A", "roteiros_animados/banco", "dados/modo_reserva.txt"], capture_output=True)
    if subprocess.run(["git", "commit", "-qm", msg]).returncode == 0:
        for _ in range(3):
            if subprocess.run(["git", "pull", "-q", "--rebase"]).returncode == 0 and subprocess.run(["git", "push", "-q"]).returncode == 0:
                break


def produzir(canal):
    fila = BANCO / f"fila_{canal}.txt"
    linhas = [l.strip() for l in fila.read_text().splitlines() if l.strip() and not l.startswith("#")] if fila.exists() else []
    if not linhas:
        print(f"banco de {canal} VAZIO"); avisar(f"⚠️ estudio-ia (modo reserva): o banco de roteiros do {canal} acabou.")
        return
    alvo = BANCO / linhas[0]
    ok = subprocess.run([sys.executable, "ferramentas/validar_animacao.py", str(alvo)], capture_output=True, text=True)
    print(ok.stdout[-400:])
    restante = [l for l in fila.read_text().splitlines() if l.strip() != linhas[0]]
    fila.write_text("\n".join(restante) + "\n")
    if "OK" not in ok.stdout:
        git_push(f"reserva: {linhas[0]} reprovado no validador, pulado"); return
    gh("-X", "POST", f"repos/{REPO}/actions/workflows/kaggle-wan.yml/dispatches", "-f", "ref=main",
       "-f", f"inputs[roteiro]={alvo}", "-f", "inputs[maquina]=NvidiaTeslaT4")
    git_push(f"reserva: produzindo {linhas[0]} ({canal})")
    print("disparado:", alvo)


def avisar(texto):
    t, c = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if t and c:
        requests.post(f"https://api.telegram.org/bot{t}/sendMessage", data={"chat_id": c, "text": texto[:4000]}, timeout=30)


PERGUNTA = """Você revisa um vídeo do canal "{canal}" ANTES de ir ao ar. Título: "{titulo}".
As imagens são: a CAPA (primeira) e quadros do vídeo, cada um com a narração daquele momento:
{legendas}
VETE só por falha GRAVE: Jesus com rosto visível; nudez ou algo ofensivo; objeto/animal ERRADO no assunto principal
(ex.: arca desenhada como casa, dinossauro desenhado como ave, bicho com duas cabeças); letras ou letreiros na imagem;
rostos ou mãos deformados em destaque; algo moderno (carro, poste, prédio, luz elétrica) numa cena bíblica ou pré-histórica;
a MESMA imagem em 4+ quadros; mais de 1/3 dos quadros sem relação com a narração; capa que não mostra o tema do título.
Defeitos pequenos (uma cena fraca, detalhe ao fundo) NÃO vetam.
Responda só JSON: {{"aprovado": true|false, "motivos": ["..."]}}"""


def _gemini(partes):
    chave = os.environ["GEMINI_API_KEY"]
    for modelo in ("gemini-flash-latest", "gemini-flash-lite-latest"):
        r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                          params={"key": chave}, timeout=120,
                          json={"contents": [{"parts": partes}], "generationConfig": {"responseMimeType": "application/json"}})
        if r.ok:
            try:
                return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
            except Exception as e:  # noqa: BLE001
                print("resposta estranha:", str(e)[:100])
        else:
            print(modelo, r.status_code, r.text[:150])
    return None


def revisar():
    subprocess.run(["git", "fetch", "-q", "origin", "previas"])
    corte = (dt.datetime.utcnow() - dt.timedelta(hours=72)).isoformat()
    issues = json.loads(gh(f"repos/{REPO}/issues?state=open&per_page=50") or "[]")
    for i in issues:
        nomes = {l["name"] for l in i["labels"]}
        if i["created_at"] < corte or nomes & {"revisado", "vetado", "publicado", "aprovado"}:
            continue
        m = re.search(r"actions/runs/(\d+)", i["body"] or "")
        if not m:
            continue
        run = m.group(1)
        titulo_run = json.loads(gh(f"repos/{REPO}/actions/runs/{run}") or "{}").get("display_title", "")
        rot = re.search(r"(roteiros_animados/\S+\.json)", titulo_run)
        cenas = []
        if rot and Path(rot.group(1)).exists():
            cenas = json.load(open(rot.group(1))).get("cenas", [])
        if rot and "doc_antes_de_nos" in rot.group(1):
            print(f"#{i['number']}: documentário — no modo reserva não publica (aguarda o Revisor do Claude)"); continue
        arquivos = subprocess.run(["git", "ls-tree", "--name-only", f"origin/previas", f"previas/{run}/"],
                                  capture_output=True, text=True).stdout.split()
        prev = sorted([a for a in arquivos if re.search(r"previa_(\d+)\.jpg$", a)], key=lambda a: int(re.search(r"(\d+)\.jpg", a).group(1)))
        if not prev:
            print(f"#{i['number']}: sem prévias, fica para o Revisor do Claude"); continue
        passo = max(1, len(prev) // 12)
        escolha = prev[::passo][:12]
        partes, legendas = [], []
        capa = f"previas/{run}/thumb.jpg"
        for k, arq in enumerate(([capa] if capa in arquivos else []) + escolha):
            b = subprocess.run(["git", "show", f"origin/previas:{arq}"], capture_output=True).stdout
            if not b:
                continue
            partes.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b).decode()}})
            n = re.search(r"previa_(\d+)", arq)
            legendas.append(f"{k+1}. " + ("CAPA" if not n else (cenas[int(n.group(1))]["trecho"][:140] if cenas and int(n.group(1)) < len(cenas) else "cena")))
        canal = "Antes de Nós" if "canal:antes_de_nos" in nomes else "Mensageiro de Fé"
        v = _gemini([{"text": PERGUNTA.format(canal=canal, titulo=i["title"], legendas="\n".join(legendas))}] + partes)
        if v is None:
            print(f"#{i['number']}: Gemini indisponível, tenta na próxima hora"); continue
        n = i["number"]
        if v.get("aprovado"):
            labels = ["revisado"] + (["fila"] if not re.search(r"Oração para dormir", i["title"]) else [])
            gh("-X", "POST", f"repos/{REPO}/issues/{n}/labels", *sum((["-f", f"labels[]={l}"] for l in labels), []))
            gh("-X", "DELETE", f"repos/{REPO}/issues/{n}/labels/revisar")
            gh("-X", "POST", f"repos/{REPO}/issues/{n}/comments", "-f", "body=✅ Revisão de reserva (Gemini, modo reserva): aprovado.")
            print(f"#{n}: APROVADO")
        else:
            motivo = "; ".join(v.get("motivos", []))[:900]
            gh("-X", "POST", f"repos/{REPO}/issues/{n}/labels", "-f", "labels[]=vetado")
            gh("-X", "DELETE", f"repos/{REPO}/issues/{n}/labels/revisar")
            gh("-X", "POST", f"repos/{REPO}/issues/{n}/comments", "-f", f"body=⛔ Revisão de reserva (Gemini): vetado. {motivo}")
            print(f"#{n}: VETADO — {motivo}")


def oracao():
    issues = json.loads(gh(f"repos/{REPO}/issues?state=open&labels=canal:biblico&per_page=50") or "[]")
    ok = [i for i in issues if i["title"].startswith("[biblico] Oração para dormir")
          and {"revisado"} <= {l["name"] for l in i["labels"]} and not {"vetado", "aprovado", "publicado"} & {l["name"] for l in i["labels"]}]
    if not ok:
        print("nenhuma oração revisada para hoje"); return
    alvo = sorted(ok, key=lambda i: i["created_at"])[0]
    gh("-X", "POST", f"repos/{REPO}/issues/{alvo['number']}/labels", "-f", "labels[]=aprovado")
    # label posto pelo token do GitHub não dispara o publicar.yml: o próprio workflow de reserva publica em seguida
    print("oração escolhida:", alvo["number"], alvo["title"][:60])
    if os.getenv("GITHUB_OUTPUT"):
        open(os.environ["GITHUB_OUTPUT"], "a").write(f"issue={alvo['number']}\n")


if __name__ == "__main__":
    acao = sys.argv[1]
    if not ativo():
        sys.exit(0)
    {"produzir": lambda: produzir(sys.argv[2]), "revisar": revisar, "oracao": oracao}[acao]()
