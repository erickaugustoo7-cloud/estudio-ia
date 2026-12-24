"""Publicador 100% gratuito.

- Instagram: publicação automática de Reels pela API oficial (Instagram API com login do Instagram).
  O vídeo sobe direto do GitHub Actions para a Meta (upload resumável) — não precisa hospedar em lugar nenhum.
- TikTok: o vídeo + legenda chegam no seu Telegram, prontos para salvar e postar no app (≈30 s).
"""
import json
import re
import os
import subprocess
import time
from pathlib import Path

import requests

from estudio.base import log

IG_API = "https://graph.instagram.com/" + os.getenv("IG_API_VERSION", "v26.0")


# ---------------- Telegram ----------------
def telegram_ativo() -> bool:
    return bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))


def telegram_mensagem(texto: str) -> None:
    if not telegram_ativo():
        return
    # 18/12 (melhoria contínua): a animação "Moisés bateu na rocha" (17/12) ficou pronta e foi perdida porque a conexão
    # caiu ao mandar a legenda. Um aviso que não chega nunca derruba a produção nem a publicação.
    for _ in range(3):
        try:
            requests.post(
                f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage",
                data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": texto, "disable_web_page_preview": True},
                timeout=30,
            )
            return
        except requests.RequestException as e:
            log("publicador", f"mensagem do Telegram falhou ({type(e).__name__}); tentando de novo")  # sem a URL (tem o token)
            time.sleep(5)


def telegram_video(video: Path, legenda_curta: str, texto_post: str) -> bool:
    """Envia o MP4 (toca direto no celular) e, em seguida, a legenda pronta para copiar."""
    if not telegram_ativo():
        log("publicador", "Telegram não configurado — pulando envio")
        return False
    tam_mb = video.stat().st_size / 1e6
    if tam_mb > 49:  # limite da Bot API é 50 MB: manda uma cópia comprimida (o original continua para publicar)
        import subprocess
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(video)], capture_output=True, text=True).stdout.strip() or 60)
        kbps = max(800, int(44e6 * 8 / dur / 1000) - 160)
        menor = video.with_name(video.stem + "_telegram.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-c:v", "libx264", "-b:v", f"{kbps}k",
                        "-maxrate", f"{kbps}k", "-bufsize", f"{2 * kbps}k", "-preset", "medium", "-c:a", "aac",
                        "-b:a", "128k", "-movflags", "+faststart", str(menor)], check=False)
        if menor.exists() and menor.stat().st_size / 1e6 <= 49:
            log("publicador", f"vídeo com {tam_mb:.0f} MB — enviando cópia comprimida ({menor.stat().st_size / 1e6:.0f} MB)")
            video = menor
        else:
            log("publicador", f"vídeo com {tam_mb:.0f} MB — acima do limite do Telegram")
            telegram_mensagem(f"{legenda_curta}\n⚠️ Vídeo com {tam_mb:.0f} MB, baixe pelo GitHub.")
            return False
    r = None
    for tentativa in range(2):  # rede instável no envio não pode derrubar um vídeo já pronto (2026-11-30)
        try:
            with open(video, "rb") as f:
                r = requests.post(
                    f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendVideo",
                    data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "caption": legenda_curta[:1000],
                          "supports_streaming": "true", "width": 1080, "height": 1920},
                    files={"video": (video.name, f, "video/mp4")},
                    timeout=300,
                )
            break
        except requests.exceptions.RequestException as e:
            log("publicador", f"Telegram: erro de rede no envio ({e.__class__.__name__}), tentativa {tentativa + 1}/2")
    if r is None:
        try:
            telegram_mensagem(f"{legenda_curta}\n⚠️ Não consegui enviar o vídeo ao Telegram (rede); baixe pelo GitHub.")
        except requests.exceptions.RequestException:
            pass
        return False
    if not r.ok:
        log("publicador", f"Telegram falhou: {r.text[:200]}")
        return False
    telegram_mensagem(texto_post)  # mensagem separada = fácil de copiar no celular
    log("publicador", "vídeo enviado ao Telegram")
    return True


# ---------------- Instagram ----------------
def instagram_reel(token: str, video: Path, legenda: str) -> dict:
    h = {"Authorization": f"Bearer {token}"}
    me = requests.get(f"{IG_API}/me", params={"fields": "user_id,username"}, headers=h, timeout=30)
    me.raise_for_status()
    ig_id = me.json()["user_id"]

    # 1) cria o container do Reel em modo de upload resumável
    c = requests.post(f"{IG_API}/{ig_id}/media", headers=h, timeout=60, data={
        "media_type": "REELS", "upload_type": "resumable", "caption": legenda, "share_to_feed": "true",
    })
    c.raise_for_status()
    cont = c.json()
    cont_id = cont["id"]
    uri = cont.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{IG_API.rsplit('/', 1)[1]}/{cont_id}"

    # 2) envia os bytes do vídeo direto para a Meta
    dados = video.read_bytes()
    up = requests.post(uri, data=dados, timeout=600, headers={
        "Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(dados)),
    })
    up.raise_for_status()

    # 3) espera a Meta processar
    for _ in range(40):
        time.sleep(15)
        st = requests.get(f"{IG_API}/{cont_id}", params={"fields": "status_code,status"}, headers=h, timeout=30).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            return {"status": "failed", "errorMessage": st.get("status", st.get("status_code"))}
    else:
        return {"status": "failed", "errorMessage": "Meta não terminou de processar em 10 min"}

    # 4) publica
    pub = requests.post(f"{IG_API}/{ig_id}/media_publish", data={"creation_id": cont_id}, headers=h, timeout=60)
    if not pub.ok:
        return {"status": "failed", "errorMessage": pub.text[:300]}
    media_id = pub.json()["id"]
    link = requests.get(f"{IG_API}/{media_id}", params={"fields": "permalink"}, headers=h, timeout=30).json()
    return {"status": "published", "publicUrl": link.get("permalink", "")}


# ---------------- Meta (chave da Página: publica no Instagram e na Página do Facebook) ----------------
FB_API = "https://graph.facebook.com/v23.0"


def meta_contas(token: str) -> tuple[str, str | None]:
    """Com a chave da Página, descobre o ID da Página e o da conta do Instagram ligada a ela."""
    r = requests.get(f"{FB_API}/me", params={"fields": "id,name,instagram_business_account",
                                               "access_token": token}, timeout=30)
    r.raise_for_status()
    d = r.json()
    return d["id"], (d.get("instagram_business_account") or {}).get("id")


def _esperar_container(token, cont_id) -> str | None:
    for _ in range(40):
        time.sleep(15)
        st = requests.get(f"{FB_API}/{cont_id}", params={"fields": "status_code,status", "access_token": token},
                          timeout=30).json()
        if st.get("status_code") == "FINISHED":
            return None
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            return st.get("status") or st.get("status_code")
    return "Meta não terminou de processar em 10 min"


def instagram_reel_meta(token: str, ig_id: str, video: Path, legenda: str) -> dict:
    c = requests.post(f"{FB_API}/{ig_id}/media", timeout=60, data={
        "media_type": "REELS", "upload_type": "resumable", "caption": legenda, "share_to_feed": "true",
        "access_token": token})
    c.raise_for_status()
    cont = c.json()
    dados = video.read_bytes()
    up = requests.post(cont.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v23.0/{cont['id']}",
                       data=dados, timeout=600,
                       headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(dados))})
    up.raise_for_status()
    erro = _esperar_container(token, cont["id"])
    if erro:
        return {"status": "failed", "errorMessage": erro}
    pub = requests.post(f"{FB_API}/{ig_id}/media_publish", data={"creation_id": cont["id"], "access_token": token},
                        timeout=60)
    if not pub.ok:
        return {"status": "failed", "errorMessage": pub.text[:300]}
    link = requests.get(f"{FB_API}/{pub.json()['id']}", params={"fields": "permalink", "access_token": token},
                        timeout=30).json()
    return {"status": "published", "publicUrl": link.get("permalink", "")}


def instagram_reel_por_url(token: str, ig_id: str, fb_video_id: str, legenda: str) -> dict:
    """Plano B: o Instagram baixa o vídeo do próprio Facebook (evita o envio direto, que falha em vídeos longos)."""
    src = None
    for _ in range(20):  # o Facebook pode levar alguns minutos para liberar o arquivo
        src = requests.get(f"{FB_API}/{fb_video_id}", params={"fields": "source", "access_token": token},
                           timeout=30).json().get("source")
        if src:
            break
        time.sleep(15)
    if not src:
        return {"status": "failed", "errorMessage": "o Facebook não liberou o arquivo do vídeo"}
    c = requests.post(f"{FB_API}/{ig_id}/media", timeout=60, data={
        "media_type": "REELS", "video_url": src, "caption": legenda, "share_to_feed": "true", "access_token": token})
    c.raise_for_status()
    cid = c.json()["id"]
    erro = _esperar_container(token, cid)
    if erro:
        return {"status": "failed", "errorMessage": erro}
    pub = requests.post(f"{FB_API}/{ig_id}/media_publish", data={"creation_id": cid, "access_token": token}, timeout=60)
    if not pub.ok:
        return {"status": "failed", "errorMessage": pub.text[:300]}
    link = requests.get(f"{FB_API}/{pub.json()['id']}", params={"fields": "permalink", "access_token": token},
                        timeout=30).json()
    return {"status": "published", "publicUrl": link.get("permalink", "")}


def facebook_reel(token: str, page_id: str, video: Path, descricao: str) -> dict:
    ini = requests.post(f"{FB_API}/{page_id}/video_reels", data={"upload_phase": "start", "access_token": token},
                        timeout=60)
    if not ini.ok:  # mostra o motivo que o YouTube devolveu (ex.: uploadLimitExceeded, invalidTags)
        raise RuntimeError(f"YouTube {ini.status_code}: {ini.text[:600]}")
    vid = ini.json()["video_id"]
    dados = video.read_bytes()
    up = requests.post(ini.json().get("upload_url") or f"https://rupload.facebook.com/video-upload/v23.0/{vid}",
                       data=dados, timeout=600,
                       headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(dados))})
    up.raise_for_status()
    fim = requests.post(f"{FB_API}/{page_id}/video_reels", timeout=60, data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED", "description": descricao,
        "access_token": token})
    if not fim.ok:
        return {"status": "failed", "errorMessage": fim.text[:300]}
    return {"status": "published", "publicUrl": f"https://www.facebook.com/reel/{vid}", "video_id": vid}


def _compativel(video: Path) -> Path:
    """Recodifica no padrão que o Instagram recomenda para Reels (H.264 High 4.1, GOP fechado de 2 s,
    áudio AAC 48 kHz 128 kbps, moov no início). Os vídeos longos falhavam com o arquivo original."""
    import subprocess as _sp
    saida = video.with_name("video_ig.mp4")
    try:
        _sp.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
                 "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "fast", "-crf", "22",
                 "-maxrate", os.getenv("IG_MAXRATE", "6M"), "-bufsize", "12M", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
                 "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                 "-movflags", "+faststart", str(saida)], check=True)
        log("publicador", f"vídeo recodificado para o padrão do Instagram ({saida.stat().st_size / 1e6:.1f} MB)")
        return saida
    except Exception as e:  # noqa: BLE001
        log("publicador", f"recodificação falhou ({e}); enviando o original")
        return video


# ---------------- YouTube ----------------
def youtube_ativo(token_env: str = "YT_REFRESH_TOKEN") -> bool:
    return all(os.getenv(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", token_env))


FONTE_CAPA = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


FONTES_CAPA = Path(__file__).resolve().parents[2] / "assets" / "fontes"


def _fonte(nome: str, tam: int):
    from PIL import ImageFont
    for f in (FONTES_CAPA / nome, Path(FONTE_CAPA)):
        try:
            return ImageFont.truetype(str(f), tam)
        except OSError:
            continue
    return ImageFont.load_default(size=tam)


def capa_youtube(origem: Path, linhas: list[str], destino: Path, segundo: float | None = None,
                 selo: str = "", rodape: str = "") -> Path | None:
    """Miniatura 1280x720 chamativa: imagem viva e contrastada, faixa escura à esquerda, selo colorido no topo,
    título enorme (1ª linha dourada, demais brancas) com contorno grosso e brilho, e um rodapé curto (ex.: "20 MIN").
    `origem` pode ser uma imagem ou o próprio vídeo (pega um quadro sem a faixa das legendas)."""
    try:
        from PIL import Image, ImageDraw, ImageFilter
        ent = ["-ss", f"{segundo:.1f}", "-i", str(origem), "-frames:v", "1"] if segundo is not None else ["-i", str(origem)]
        recorte = "crop=iw*0.8:ih*0.8:iw*0.1:ih*0.02," if segundo is not None else ""  # evita as legendas do rodapé
        filtros = [f"{recorte}scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
                   "eq=contrast=1.18:saturation=1.35:brightness=0.02:gamma=1.05", "unsharp=5:5:0.8"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-vf", ",".join(filtros), "-q:v", "2", str(destino)],
                       check=True)
        img = Image.open(destino).convert("RGB")
        # faixa escura à esquerda (some até o meio) + vinheta leve
        # 18/12 (melhoria contínua): era rotate(90), que escurecia a DIREITA — o rosto/bicho — e deixava o texto no claro
        grad = Image.linear_gradient("L").rotate(-90).resize((1280, 720)).point(lambda v: int(max(0, v - 40) * 1.05))
        img = Image.composite(Image.new("RGB", img.size, (8, 6, 4)), img, grad)
        linhas = [" ".join(x.replace("*", " ").split()).upper() for x in linhas if x.strip("*").strip()][:3]
        larg_max, x0 = 700, 56
        tam = 172 if max(len(x) for x in linhas) <= 8 else 150 if max(len(x) for x in linhas) <= 11 else 118
        fonte = _fonte("Anton-Regular.ttf", tam)
        medir = ImageDraw.Draw(img)
        while max(medir.textlength(x, font=fonte) for x in linhas) > larg_max and tam > 60:
            tam -= 6
            fonte = _fonte("Anton-Regular.ttf", tam)
        alt_l = int(tam * 1.08)
        y0 = int(372 - len(linhas) * alt_l / 2)
        # brilho atrás do texto
        brilho = Image.new("L", img.size, 0)
        db = ImageDraw.Draw(brilho)
        for k, txt in enumerate(linhas):
            db.text((x0, y0 + k * alt_l), txt, font=fonte, fill=255 if k == 0 else 120)
        brilho = brilho.filter(ImageFilter.GaussianBlur(22))
        img = Image.composite(Image.new("RGB", img.size, (255, 170, 40)), img, brilho.point(lambda v: int(v * 0.55)))
        d = ImageDraw.Draw(img)
        for k, txt in enumerate(linhas):
            y = y0 + k * alt_l
            d.text((x0 + 6, y + 8), txt, font=fonte, fill=(0, 0, 0))  # sombra
            d.text((x0, y), txt, font=fonte, fill=(255, 205, 60) if k == 0 else (255, 255, 255),
                   stroke_width=max(6, tam // 18), stroke_fill=(0, 0, 0))
        if selo:  # etiqueta no topo (ex.: ORAÇÃO PARA DORMIR / FILME BÍBLICO)
            fs = _fonte("Montserrat-Black.ttf", 34)
            w = int(d.textlength(selo.upper(), font=fs))
            d.rounded_rectangle((x0 - 4, 34, x0 + w + 36, 92), radius=14, fill=(200, 24, 32))
            d.text((x0 + 16, 44), selo.upper(), font=fs, fill=(255, 255, 255))
        if rodape:  # informação curta embaixo (ex.: 20 MIN DE MÚSICA / FILME COMPLETO)
            fr = _fonte("Montserrat-Black.ttf", 30)
            w = int(d.textlength(rodape.upper(), font=fr))
            d.rounded_rectangle((x0 - 4, 634, x0 + w + 32, 686), radius=12, fill=(0, 0, 0))
            d.text((x0 + 14, 642), rodape.upper(), font=fr, fill=(255, 205, 60))
        img.save(destino, quality=92)
        return destino
    except Exception as e:  # noqa: BLE001
        log("publicador", f"miniatura do YouTube não gerada: {e}")
        return None


COR_AZUL = (12, 30, 72)      # cores do canal (avatar/banner): azul-noite e dourado do pôr do sol
COR_DOURADO = (246, 190, 66)


def capa_emocional(origem: Path, linhas: list[str], destino: Path, subtitulo: str = "", marca: str = "MENSAGEIRO DE FÉ",
                   destaque_dourado: bool = True, cor_veu: tuple | None = None) -> Path | None:
    """Miniatura no estilo dos grandes canais de oração (ex.: "PRAY THIS / BEFORE / BED"): foto emocional de alguém
    orando à DIREITA, céu azul/dourado à esquerda com o texto branco limpo — 1 palavra ENORME (a linha mais curta),
    as outras médias — e um subtítulo espaçado (ex.: O R A Ç Ã O  D A  N O I T E). Sem contorno grosso, só sombra suave."""
    try:
        from PIL import Image, ImageDraw, ImageFilter
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(origem), "-vf",
                        "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,"
                        "eq=contrast=1.12:saturation=1.25:gamma=1.04,unsharp=5:5:0.7", "-q:v", "2", str(destino)], check=True)
        img = Image.open(destino).convert("RGB")
        # véu azul-noite à esquerda (onde fica o texto), sumindo até ~60% da largura
        grad = Image.linear_gradient("L").rotate(-90).resize((1280, 720))
        grad = grad.point(lambda v: int(max(0, min(255, (v - 70) * 1.6))))
        img = Image.composite(Image.new("RGB", img.size, cor_veu or COR_AZUL), img, grad.point(lambda v: int(v * 0.8)))
        linhas = [x.upper().strip() for x in linhas if x and x.strip()][:3]
        # 07/12 (melhoria contínua): "A *ARMADURA*" saía com os asteriscos na capa; * em qualquer ponto marca a linha
        marcada = [k for k, x in enumerate(linhas) if "*" in x]  # "*PALAVRA" escolhe a linha enorme
        linhas = [" ".join(x.replace("*", " ").split()) for x in linhas]
        grande = marcada[0] if marcada else min(range(len(linhas)), key=lambda k: (len(linhas[k]), abs(k - 1)))
        larg_max, x0 = 690, 58
        def caber(txt, tam, fonte_nome):
            f = _fonte(fonte_nome, tam)
            while ImageDraw.Draw(img).textlength(txt, font=f) > larg_max and tam > 40:
                tam -= 4
                f = _fonte(fonte_nome, tam)
            return f, tam
        blocos = []
        for k, txt in enumerate(linhas):
            f, tam = caber(txt, 200 if k == grande else 92, "Anton-Regular.ttf")
            blocos.append((txt, f, tam))
        sub_txt = "  ".join(" ".join(p) for p in subtitulo.upper().split()) if subtitulo else ""
        fs = _fonte("Montserrat-Black.ttf", 30)
        caixas = [f.getbbox(txt) for txt, f, _ in blocos]  # altura real das letras (Anton tem muito respiro em cima)
        gap = 16
        alturas = [b[3] - b[1] for b in caixas]
        total = sum(alturas) + gap * (len(blocos) - 1) + (70 if sub_txt else 0)
        y = max(84, int(372 - total / 2))
        sombra = Image.new("L", img.size, 0)
        ds = ImageDraw.Draw(sombra)
        pos = []
        for (txt, f, tam), b, h in zip(blocos, caixas, alturas):
            pos.append((txt, f, y - b[1]))
            ds.text((x0 + 4, y - b[1] + 6), txt, font=f, fill=255)
            y += h + gap
        y -= gap
        img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img,
                              sombra.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.75)))
        d = ImageDraw.Draw(img)
        for k, (txt, f, yy) in enumerate(pos):
            d.text((x0, yy), txt, font=f, fill=COR_DOURADO if (destaque_dourado and k == grande) else (255, 255, 255))
        if sub_txt:
            d.line((x0 + 4, y + 22, x0 + 250, y + 22), fill=COR_DOURADO, width=5)  # traço sob o título
            d.text((x0 + 2, y + 38), sub_txt, font=fs, fill=(235, 240, 255))
        if marca:  # assinatura discreta do canal no topo
            fm = _fonte("Montserrat-Black.ttf", 24)
            d.text((x0, 30), marca.upper(), font=fm, fill=(255, 255, 255))
            d.line((x0, 62, x0 + 60, 62), fill=COR_DOURADO, width=4)
        img.save(destino, quality=93)
        return destino
    except Exception as e:  # noqa: BLE001
        log("publicador", f"miniatura emocional não gerada: {e}")
        return None


def linhas_do_titulo(titulo: str) -> list[str]:
    """Quebra um título em até 3 linhas curtas para a capa (sem emojis, hashtags e referência)."""
    import re as _re
    t = _re.sub(r"#\S+", "", titulo.split("|")[0])
    if _re.search(r"Ep\. ?\d+:", t):  # novela: "Série — Ep. 3: Lucas não voltou para casa" → só o nome do episódio
        t = t.split(":", 1)[1]
    t = t.split(" — ")[0]
    t = _re.sub(r"[^\w\s'\"…,.!?-]", "", t).strip(" .,-")
    pal = t.split()
    if len(pal) <= 3:
        return pal or [t]
    alvo = len(t) / 3
    linhas, atual = [], []
    for w in pal:
        if atual and len(" ".join(atual + [w])) > alvo + 3 and len(linhas) < 2:
            linhas.append(" ".join(atual)); atual = [w]
        else:
            atual.append(w)
    linhas.append(" ".join(atual))
    return linhas[:3]


def capa_short(origem: Path, linhas: list[str], destino: Path, marca: str = "MENSAGEIRO DE FÉ",
               segundo: float | None = None) -> Path | None:
    """Capa vertical (1080x1920) no mesmo padrão das capas dos vídeos longos: véu azul-noite no alto, uma linha
    ENORME em dourado e as outras em branco, assinatura do canal. O texto fica no terço de cima, longe dos botões."""
    try:
        from PIL import Image, ImageDraw, ImageFilter
        entrada = ["-ss", f"{segundo:.2f}"] if segundo else []
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entrada, "-i", str(origem), "-frames:v", "1", "-vf",
                        "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                        "eq=contrast=1.12:saturation=1.25:gamma=1.04,unsharp=5:5:0.7", "-q:v", "2", str(destino)],
                       check=True)
        img = Image.open(destino).convert("RGB")
        grad = Image.linear_gradient("L").resize((1080, 1920))  # 0 no alto → 255 embaixo
        grad = grad.point(lambda v: int(max(0, min(255, (215 - v) * 1.7))))
        img = Image.composite(Image.new("RGB", img.size, COR_AZUL), img, grad.point(lambda v: int(v * 0.85)))
        linhas = [x.upper().strip() for x in linhas if x and x.strip()][:3]
        marcada = [k for k, x in enumerate(linhas) if x.startswith("*")]
        linhas = [x.lstrip("*").strip() for x in linhas]
        grande = marcada[0] if marcada else min(range(len(linhas)), key=lambda k: (len(linhas[k]), abs(k - 1)))
        larg_max, x0 = 960, 60
        blocos = []
        for k, txt in enumerate(linhas):
            tam = 250 if k == grande else 120
            f = _fonte("Anton-Regular.ttf", tam)
            while ImageDraw.Draw(img).textlength(txt, font=f) > larg_max and tam > 50:
                tam -= 6
                f = _fonte("Anton-Regular.ttf", tam)
            blocos.append((txt, f))
        caixas = [f.getbbox(txt) for txt, f in blocos]
        y, gap = 470, 22  # dentro do quadrado central: aparece mesmo quando o YouTube recorta a capa
        sombra = Image.new("L", img.size, 0)
        ds = ImageDraw.Draw(sombra)
        pos = []
        for (txt, f), b in zip(blocos, caixas):
            pos.append((txt, f, y - b[1]))
            ds.text((x0 + 5, y - b[1] + 8), txt, font=f, fill=255)
            y += (b[3] - b[1]) + gap
        img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img,
                              sombra.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * 0.75)))
        d = ImageDraw.Draw(img)
        for k, (txt, f, yy) in enumerate(pos):
            d.text((x0, yy), txt, font=f, fill=COR_DOURADO if k == grande else (255, 255, 255))
        fm = _fonte("Montserrat-Black.ttf", 36)
        d.text((x0, 120), marca.upper(), font=fm, fill=(255, 255, 255))
        d.line((x0, 170, x0 + 90, 170), fill=COR_DOURADO, width=6)
        img.save(destino, quality=93)
        return destino
    except Exception as e:  # noqa: BLE001
        log("publicador", f"capa do Short não gerada: {e}")
        return None


def _enviar_capa(auth: dict, video_id: str, capa: Path):
    try:
        r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}",
                          headers={**auth, "Content-Type": "image/jpeg"}, data=capa.read_bytes(), timeout=120)
        log("publicador", f"miniatura do YouTube: {'ok' if r.ok else r.text[:200]}")
    except Exception as e:  # noqa: BLE001
        log("publicador", f"miniatura do YouTube falhou ({e})")


def _traducoes_youtube(titulo: str, descricao: str, cristao: bool = True) -> dict:
    """Título e descrição em espanhol e inglês (YouTube "localizations"): quem busca "oración para dormir" ou
    "prayer before sleep" também encontra o vídeo. Desde 24/11: Qwen pela API gratuita do ModelScope primeiro
    (a cota de texto do Gemini acabava); Gemini fica de reserva. Falhou tudo, segue sem tradução."""
    tipo_video = "um vídeo cristão" if cristao else "um documentário de história (NÃO religioso: não acrescente nada de fé)"
    tom = "como os grandes canais de oração de cada idioma" if cristao else "como os grandes canais de documentário"
    pedido = (f"Traduza este título e esta descrição de {tipo_video} do YouTube para espanhol latino-americano (es) e "
              f"inglês (en). Tom natural, emocional, {tom}; mantenha o formato "
              "'[gancho] | [tipo]' no título (máx. 95 caracteres), emojis e hashtags (traduza as hashtags). "
              "NUNCA traduza nomes de canal (\"Antes de Nós\", \"Mensageiro de Fé\"), links e marcadores de tempo. "
              "Nos versículos, use a tradução bíblica tradicional de cada idioma (Reina-Valera 1960 / KJV) se reconhecer o texto. "
              "Responda SÓ JSON: {\"es\": {\"title\": \"...\", \"description\": \"...\"}, "
              "\"en\": {\"title\": \"...\", \"description\": \"...\"}}\n\n"
              f"TÍTULO: {titulo}\n\nDESCRIÇÃO:\n{descricao[:3000]}")

    def _montar(txt: str, quem: str) -> dict:
        m = re.search(r"\{.*\}", txt, re.S)
        dados = json.loads(m.group(0) if m else txt)
        loc = {}
        for lg in ("es", "en"):
            t = (dados.get(lg) or {})
            if t.get("title") and t.get("description"):
                loc[lg] = {"title": t["title"][:100], "description": t["description"][:4900]}
        if loc:
            log("publicador", f"YouTube: título e descrição traduzidos ({', '.join(loc)}) via {quem}")
        return loc

    tok = os.getenv("MODELSCOPE_TOKEN")
    for modelo in (("Qwen/Qwen3.8-27B", "Qwen/Qwen3.5-122B-A10B") if tok else ()):
        try:
            r = requests.post("https://api-inference.modelscope.ai/v1/chat/completions", timeout=120,
                              headers={"Authorization": f"Bearer {tok}"},
                              json={"model": modelo, "temperature": 0.4, "messages": [{"role": "user", "content": pedido}]})
            if r.ok:
                loc = _montar(r.json()["choices"][0]["message"]["content"], modelo)
                if loc:
                    return loc
        except Exception as e:  # noqa: BLE001
            log("publicador", f"tradução do YouTube falhou ({modelo}): {e}")
    chave = os.getenv("GEMINI_API_KEY")
    for modelo in (("gemini-flash-latest", "gemini-flash-lite-latest") if chave else ()):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                              params={"key": chave}, timeout=90,
                              json={"contents": [{"parts": [{"text": pedido}]}],
                                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.4}})
            if r.ok:
                loc = _montar(r.json()["candidates"][0]["content"]["parts"][0]["text"], modelo)
                if loc:
                    return loc
        except Exception as e:  # noqa: BLE001
            log("publicador", f"tradução do YouTube falhou ({modelo}): {e}")
    return {}


def youtube_upload(video: Path, titulo: str, descricao: str, tags: list[str] | None = None,
                   agendar: str | None = None, token_env: str = "YT_REFRESH_TOKEN", marca: str = "MENSAGEIRO DE FÉ") -> dict:
    """Envia o vídeo ao canal (OAuth com refresh token). Vertical e até 3 min = Short; acima disso, vídeo normal."""
    tok = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ[token_env], "grant_type": "refresh_token"})
    tok.raise_for_status()
    auth = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    # trava (29/11): o token pode ter sido gerado no canal errado (ex.: canal pessoal) — nunca enviar para outro canal
    ch = requests.get("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers=auth, timeout=30).json()
    nome_canal = (ch.get("items") or [{}])[0].get("snippet", {}).get("title", "")
    chave = "MENSAGEIRO" if "MENSAGEIRO" in marca.upper() else "ANTES DE N"
    if chave not in nome_canal.upper():
        raise RuntimeError(f"token {token_env} é do canal '{nome_canal}', não de {marca} — refaça o token escolhendo o canal certo")
    meta = {"snippet": {"title": titulo[:100], "description": descricao[:4900], "tags": [t.lstrip("#") for t in (tags or [])][:15],
                        "categoryId": "22", "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
            "status": {"privacyStatus": os.getenv("YT_PRIVACIDADE", "public"), "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    loc = _traducoes_youtube(titulo, descricao, cristao="MENSAGEIRO" in marca.upper()) if os.getenv("YT_TRADUZIR", "1") == "1" else {}
    if loc:
        meta["localizations"] = loc
    desejado = meta["status"]["privacyStatus"]
    if agendar:  # agendado: fica privado e o YouTube publica sozinho na hora marcada (ISO 8601, UTC)
        meta["status"].update(privacyStatus="private", publishAt=agendar)
        desejado = "private"
    ini = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status" + (",localizations" if loc else ""),
                        headers={**auth, "X-Upload-Content-Type": "video/mp4",
                                 "X-Upload-Content-Length": str(video.stat().st_size)}, json=meta, timeout=60)
    if not ini.ok:  # mostra o motivo que o YouTube devolveu (ex.: uploadLimitExceeded, invalidTags)
        raise RuntimeError(f"YouTube {ini.status_code}: {ini.text[:600]}")
    with open(video, "rb") as f:
        up = requests.put(ini.headers["Location"], headers={**auth, "Content-Type": "video/mp4"}, data=f, timeout=1800)
    up.raise_for_status()
    v = up.json()
    priv = v.get("status", {}).get("privacyStatus")
    url = f"https://youtu.be/{v['id']}"
    capa = video.parent / "thumb.jpg"
    try:  # 24/12: Short com thumb.jpg horizontal (16:9) é trocado pelo YouTube por um quadro automático; Short usa capa vertical
        _d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                   str(video)], capture_output=True, text=True).stdout or 0)
    except Exception:  # noqa: BLE001
        _d = 0
    if 0 < _d <= 180:
        capa = video.parent / "nao_existe.jpg"
    if not capa.exists():  # vídeo longo sem capa pronta: gera uma a partir de um quadro do próprio filme
        try:
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                        str(video)], capture_output=True, text=True).stdout or 0)
        except Exception:  # noqa: BLE001
            dur = 0
        if 0 < dur <= 180:  # Short: capa vertical no padrão dourado do canal
            capa = capa_short(video, linhas_do_titulo(titulo), video.parent / "thumb_short.jpg", segundo=dur * 0.3,
                              marca=marca)
        elif dur > 180:
            capa = capa_youtube(video, titulo.split("|")[0].strip().split(" ", 1) if len(titulo) > 12 else [titulo],
                                video.parent / "thumb.jpg", segundo=dur * 0.12)
    if capa and capa.exists():
        _enviar_capa(auth, v["id"], capa)
    if desejado == "public" and priv == "public":
        # o YouTube às vezes troca para "não listado" depois do processamento: confere e corrige por até 6 min
        import time
        for _ in range(12):
            time.sleep(30)
            try:
                st = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=auth,
                                  params={"part": "status", "id": v["id"]}, timeout=30).json()["items"][0]["status"]
            except Exception:  # noqa: BLE001
                continue
            if st.get("privacyStatus") == "unlisted":
                requests.put("https://www.googleapis.com/youtube/v3/videos", headers=auth, params={"part": "status"},
                             json={"id": v["id"], "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                                                             "embeddable": True, "publicStatsViewable": True}},
                             timeout=30)
                log("publicador", "YouTube deixou o vídeo não listado — corrigido para público")
    if priv != desejado:
        return {"status": "failed", "publicUrl": url,
                "errorMessage": f"o YouTube deixou o vídeo como '{priv}' (app ainda não auditado) — publique pelo Studio"}
    return {"status": "published", "publicUrl": url}


def publicar(canal: dict, video: Path, texto: str, pular: set = frozenset(), fb_video_id: str | None = None,
             titulo: str = "", tags: list[str] | None = None) -> dict:
    resultados_yt = {}
    if "youtube" in canal["publicar_em"] and "youtube" not in pular:
        token_env = canal.get("secret_token_youtube", "YT_REFRESH_TOKEN")  # cada canal do YouTube tem o próprio token
        if youtube_ativo(token_env):
            try:
                resultados_yt["youtube"] = youtube_upload(video, titulo or texto.splitlines()[0], texto, tags,
                                                          token_env=token_env, marca=canal.get("nome", "MENSAGEIRO DE FÉ"))
            except requests.HTTPError as e:
                resultados_yt["youtube"] = {"status": "failed", "errorMessage": f"{e} — {e.response.text[:300]}"}
            except Exception as e:  # noqa: BLE001 — ex.: limite de envios; não pode derrubar as outras redes
                resultados_yt["youtube"] = {"status": "failed", "errorMessage": str(e)[:400]}
            log("publicador", f"youtube: {resultados_yt['youtube']['status']}")
        else:
            log("publicador", f"youtube: segredos YT_CLIENT_* / {token_env} não configurados — pulando")
        canal = {**canal, "publicar_em": [x for x in canal["publicar_em"] if x != "youtube"]}
    if not canal["publicar_em"]:
        return resultados_yt
    return {**_publicar_meta(canal, video, texto, pular, fb_video_id), **resultados_yt}


def _publicar_meta(canal: dict, video: Path, texto: str, pular: set = frozenset(), fb_video_id: str | None = None) -> dict:
    video = _compativel(video)
    meta = os.getenv(canal.get("secret_token_meta", "") or "_")
    if meta:  # chave da Página: Instagram + Facebook com a mesma chave
        resultados = {}
        try:
            page_id, ig_id = meta_contas(meta)
        except requests.HTTPError as e:
            return {"meta": {"status": "failed", "errorMessage": f"chave da Página inválida — {e.response.text[:300]}"}}
        ordem = sorted([p for p in canal["publicar_em"] if p not in pular], key=lambda p: p != "facebook")
        for plat in ordem:
            try:
                if plat == "facebook":
                    resultados[plat] = facebook_reel(meta, page_id, video, texto)
                elif plat == "instagram":
                    if not ig_id:
                        resultados[plat] = {"status": "failed", "errorMessage": "Instagram não está ligado à Página"}
                    else:
                        try:
                            resultados[plat] = instagram_reel_meta(meta, ig_id, video, texto)
                        except requests.HTTPError as e:
                            resultados[plat] = {"status": "failed", "errorMessage": f"{e} — {e.response.text[:200]}"}
                        log("publicador", f"instagram direto: {resultados[plat]}")
                        fb_id = (resultados.get("facebook") or {}).get("video_id") or fb_video_id
                        if resultados[plat]["status"] != "published" and fb_id:
                            log("publicador", "instagram: envio direto falhou — usando o vídeo do Facebook")
                            resultados[plat] = instagram_reel_por_url(meta, ig_id, fb_id, texto)
            except requests.HTTPError as e:
                resultados[plat] = {"status": "failed", "errorMessage": f"{e} — {e.response.text[:300]}"}
            log("publicador", f"{plat}: {resultados[plat]['status']}")
        return resultados
    return _publicar_ig_antigo(canal, video, texto, pular)


def _publicar_ig_antigo(canal: dict, video: Path, texto: str, pular: set = frozenset()) -> dict:
    resultados = {}
    if "instagram" in canal["publicar_em"] and "instagram" not in pular:
        nome_secret = canal["secret_token_instagram"]
        token = os.getenv(nome_secret)
        if not token:
            resultados["instagram"] = {"status": "pulado", "errorMessage": f"secret {nome_secret} não configurado"}
        else:
            try:
                resultados["instagram"] = instagram_reel(token, video, texto)
            except requests.HTTPError as e:
                resultados["instagram"] = {"status": "failed", "errorMessage": f"{e} — {e.response.text[:300]}"}
        log("publicador", f"instagram: {resultados['instagram']['status']}")
    return resultados
