"""Publica o vídeo de uma issue aprovada e registra o resultado na própria issue.

Uso: python -m estudio.publicar --issue 12
"""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

from estudio.base import carregar_canal, log
from estudio.agentes import publicador
from estudio.produzir import MARCA_FIM, MARCA_INI


def gh(*args) -> str:
    return subprocess.run(["gh", *args], capture_output=True, text=True, check=True).stdout


def longo_da_isca(dados: dict) -> tuple[str, str] | None:
    """Short isca (pasta "isca_*"): acha a Issue do vídeo longo da mesma produção.

    Devolve (número, situação) com situação "publicado", "vetado" ou "esperando"; None se não for isca ou não achar.
    21/12 (melhoria contínua): os iscas das orações saíam de manhã e o longo só ~35 h depois (#542, #552, #558),
    com o post dizendo "a oração completa está logo abaixo". REGRAS_FIXAS nº 32 agora vale no código.
    """
    pasta = str(dados.get("pasta", ""))
    if not pasta.startswith("isca_"):
        return None
    alvo, run = pasta[len("isca_"):], str(dados.get("run_id", ""))
    try:
        lista = json.loads(gh("issue", "list", "--state", "all", "--label", "aprovacao", "--limit", "300",
                              "--search", run, "--json", "number,state,labels,body"))
    except Exception:  # noqa: BLE001
        return None
    for i in lista:
        corpo = i.get("body") or ""
        if f'"pasta": "{alvo}"' not in corpo or run not in corpo:
            continue
        nomes = {l["name"] for l in i["labels"]}
        if "publicado" in nomes:
            return str(i["number"]), "publicado"
        if nomes & {"vetado", "rejeitado"} or i["state"] != "OPEN":
            return str(i["number"]), "vetado"
        return str(i["number"]), "esperando"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue", required=True)
    n = ap.parse_args().issue

    info = json.loads(gh("issue", "view", n, "--json", "body,labels,state,comments,createdAt"))
    etiquetas = {l["name"] for l in info["labels"]}
    if "publicado" in etiquetas or info["state"] != "OPEN":
        log("publicar", "issue já publicada ou fechada — nada a fazer (evita post duplicado)")
        return

    # 18/12 (melhoria contínua): o reenvio automático do Instagram pôs no ar a #467, que o Revisor tinha vetado.
    # Vetado/rejeitado nunca é publicado, venha o pedido de onde vier (tirar a etiqueta libera de novo).
    if etiquetas & {"vetado", "rejeitado"}:
        subprocess.run(["gh", "issue", "edit", n, "--remove-label", "publicando"], capture_output=True)
        log("publicar", "issue vetada/rejeitada — não publico")
        return

    # 14/12 (melhoria contínua): o Short isca "Se você está atravessando uma dor que não entende" saiu 2x no YouTube
    # (#500 em 13/12 e #508 em 14/12, mesmo roteiro redisparado). A fila já pulava títulos repetidos, mas o Revisor
    # põe "fila" direto e pulava essa checagem. Agora a trava fica aqui, no único caminho de publicação.
    try:
        titulo_issue = json.loads(gh("issue", "view", n, "--json", "title"))["title"]
        ja = [i for i in json.loads(gh("issue", "list", "--state", "closed", "--label", "publicado", "--limit", "500",
                                        "--json", "number,title"))
              if i["title"].strip() == titulo_issue.strip() and str(i["number"]) != str(n)]
    except Exception:  # noqa: BLE001
        ja = []
    if ja:
        gh("issue", "comment", n, "--body",
           f"⏭️ Não publicado: o mesmo título já foi ao ar na #{ja[0]['number']}. Reenviar o mesmo vídeo marca o "
           "canal como conteúdo repetido (REGRAS_FIXAS, \"NÃO REENVIAR O MESMO VÍDEO\"). Se for mesmo outro vídeo, "
           "mude o título da Issue e aprove de novo.")
        subprocess.run(["gh", "label", "create", "vetado", "--color", "B60205", "--force"], capture_output=True)
        subprocess.run(["gh", "issue", "edit", n, "--add-label", "vetado"], capture_output=True)
        for et in ("aprovado", "fila", "fila-erro"):
            subprocess.run(["gh", "issue", "edit", n, "--remove-label", et], capture_output=True)
        log("publicar", f"título repetido (já publicado na #{ja[0]['number']}) — não publico de novo")
        return

    trecho = info["body"].split(MARCA_INI, 1)[1].split(MARCA_FIM, 1)[0]
    dados = json.loads(re.search(r"\{.*\}", trecho, re.S).group(0))

    longo = longo_da_isca(dados)
    if longo and longo[1] == "esperando":  # isca só depois do longo (nº 32); fica na fila e sai na rodada seguinte
        subprocess.run(["gh", "issue", "edit", n, "--remove-label", "publicando", "--remove-label", "aprovado"],
                       capture_output=True)
        log("publicar", f"Short isca: o longo (#{longo[0]}) ainda não foi ao ar — espero por ele")
        return
    if longo and longo[1] == "vetado":
        subprocess.run(["gh", "label", "create", "vetado", "--color", "B60205", "--force"], capture_output=True)
        for et in ("publicando", "aprovado", "fila", "fila-erro"):
            subprocess.run(["gh", "issue", "edit", n, "--remove-label", et], capture_output=True)
        subprocess.run(["gh", "issue", "edit", n, "--add-label", "vetado"], capture_output=True)
        gh("issue", "comment", n, "--body", f"⏭️ Não publicado: o vídeo longo deste isca (#{longo[0]}) foi vetado "
           "ou fechado sem ir ao ar, e o isca apontaria para um vídeo que não existe (REGRAS_FIXAS nº 32).")
        log("publicar", f"Short isca: longo #{longo[0]} vetado — isca vetado junto")
        return
    canal = carregar_canal(dados["canal"])

    # Plataformas que já saíram numa tentativa anterior não são publicadas de novo
    ja_feitas = {p for c in info.get("comments", []) for p in canal["publicar_em"]
                 if f"✅ **{p}**" in c.get("body", "")}
    if ja_feitas:
        canal = {**canal, "publicar_em": [p for p in canal["publicar_em"] if p not in ja_feitas]}
        log("publicar", f"já publicadas antes: {', '.join(sorted(ja_feitas))}")

    so = [x.strip() for x in os.getenv("PLATAFORMAS", "").split(",") if x.strip()]
    if so:  # publicar só nas plataformas pedidas (ex.: PLATAFORMAS=facebook)
        canal = {**canal, "publicar_em": [p for p in canal["publicar_em"] if p in so]}
        log("publicar", f"somente: {', '.join(canal['publicar_em'])}")

    subprocess.run(["gh", "label", "create", "publicando", "--color", "C5DEF5", "--force"], capture_output=True)
    gh("issue", "edit", n, "--add-label", "publicando")

    # Baixa o vídeo do artefato da execução que o produziu
    destino = Path("baixado") / n
    destino.mkdir(parents=True, exist_ok=True)
    try:
        try:
            gh("run", "download", dados["run_id"], "-n", dados["artefato"], "-D", str(destino))
        except subprocess.CalledProcessError:  # o kaggle-wan nomeia o artefato video-biblico-<run> em todos os canais
            gh("run", "download", dados["run_id"], "-n", f"video-biblico-{dados['run_id']}", "-D", str(destino))
    except subprocess.CalledProcessError as e:
        gh("issue", "edit", n, "--remove-label", "publicando", "--remove-label", "aprovado")
        gh("issue", "comment", n, "--body",
           f"❌ Não consegui baixar o vídeo (artefatos expiram em 14 dias). Detalhe: {e.stderr[:300]}")
        return
    video = next(destino.rglob(f"{dados['pasta']}/video.mp4"), None) or next(destino.rglob("video.mp4"))
    fb_ant = next((m.group(1) for c in info.get("comments", [])
                   for m in [re.search(r"facebook\.com/reel/(\d+)", c.get("body", ""))] if m), None)
    rot = video.parent / "roteiro.json"
    roteiro = json.loads(rot.read_text(encoding="utf-8")) if rot.exists() else {}
    if roteiro.get("plataformas"):  # ex.: filme longo vai só para o YouTube
        canal = {**canal, "publicar_em": [p for p in canal["publicar_em"] if p in roteiro["plataformas"]]}
        log("publicar", f"plataformas do vídeo: {', '.join(canal['publicar_em'])}")
    # Vídeos feitos antes de 09/11/2026 09:15 UTC usam trilhas da Pixabay, que o Content ID do YouTube reivindica:
    # com mais de 60 s o Short é bloqueado no mundo todo. Esses não vão para o YouTube (seguem para as outras redes).
    if "youtube" in canal["publicar_em"] and info.get("createdAt", "9") < "2026-11-09T09:15:00Z":
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(video)], capture_output=True, text=True).stdout.strip() or 0)
        if dur > 60:
            canal = {**canal, "publicar_em": [p for p in canal["publicar_em"] if p != "youtube"]}
            log("publicar", f"música antiga (Pixabay) e {dur:.0f}s: fora do YouTube para não ser bloqueado")
    # Curtos de versículo sobre imagem (pasta "curto_*"): o Instagram marcou a conta por "conteúdo não original"
    # (12/11/2026) por causa deles, e no YouTube o mesmo modelo repetido é o motivo nº 1 de recusa na monetização.
    # Esses vão só para o Facebook (e TikTok manual). Histórias, salmos com voz do Eric e orações seguem normais.
    if str(dados.get("pasta", "")).startswith("curto_"):
        canal = {**canal, "publicar_em": [p for p in canal["publicar_em"] if p not in ("instagram", "youtube")]}
        log("publicar", "curto de versículo: fora do Instagram e do YouTube (originalidade)")
    titulo = roteiro.get("titulo_youtube") or roteiro.get("titulo", "")
    # Título trocado depois da produção: comentário "Título novo: ..." na Issue (vale o último)
    for c in info.get("comments", []):
        m = re.search(r"^\s*T[íi]tulo novo:\s*(.+?)\s*$", c.get("body", ""), re.M | re.I)
        if m:
            titulo = m.group(1).strip()[:100]
    if titulo:
        log("publicar", f"título: {titulo}")
    res = publicador.publicar(canal, video, dados["texto_post"], fb_video_id=fb_ant,
                              titulo=titulo,
                              # 16/12: tags padrão do canal (5–7, nicho) + as específicas do vídeo, sem repetir
                              tags=list(dict.fromkeys([t.lstrip("#") for t in (roteiro.get("hashtags") or [])]
                                                      + canal.get("tags_fixas", []))))

    linhas = ["## 📤 Resultado da publicação"]
    sucesso = True
    for plat, r in res.items():
        st = r.get("status")
        if st == "published":
            linhas.append(f"- ✅ **{plat}**: publicado {r.get('publicUrl', '')}")
        else:
            sucesso = False
            linhas.append(f"- ❌ **{plat}**: {st} — {r.get('errorMessage', '')}")
    linhas.append("- 📱 **tiktok**: postagem manual com o vídeo do Telegram")
    gh("issue", "comment", n, "--body", "\n".join(linhas))
    if sucesso:
        publicador.telegram_mensagem("📤 Publicado!\n" + "\n".join(
            f"• {p}: {r.get('publicUrl', '')}" for p, r in res.items()) + "\nFalta só o TikTok (vídeo e legenda acima).")
    subprocess.run(["gh", "label", "create", "publicado", "--color", "0E8A16", "--force"], capture_output=True)
    if sucesso and so:
        gh("issue", "edit", n, "--remove-label", "publicando", "--remove-label", "aprovado")
    elif sucesso:
        gh("issue", "edit", n, "--add-label", "publicado", "--remove-label", "publicando")
        gh("issue", "close", n)
    else:
        gh("issue", "edit", n, "--remove-label", "publicando", "--remove-label", "aprovado")
        log("publicar", "houve falha — confira o comentário na issue e aprove de novo se fizer sentido")


if __name__ == "__main__":
    main()
