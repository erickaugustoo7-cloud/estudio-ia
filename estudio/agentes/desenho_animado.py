"""Animação de recorte (cutout) para os vídeos em desenho 2D do canal "E Se…?" (30/11).

O Eric achou o piloto "sem animação alguma" (só zoom). Sem GPU e sem custo, este módulo:
  1. recorta os personagens/objetos da ilustração (rembg, modelo isnet-general-use, roda em CPU);
  2. separa cada objeto (componentes conexos) e preenche o buraco que ele deixa no cenário (inpaint);
  3. anima cada objeto como num desenho de recorte: entra com um "pop", respira/quica com squash & stretch,
     balança em torno dos pés e, se a narração fala de vento/voar/correr, é empurrado de lado e treme;
  4. a câmera faz um movimento lento no cenário (parallax: o fundo anda menos que os personagens);
  5. os personagens mudam de pose "em dois" (12 poses por segundo), como em desenho animado.

clipe_animado(img, destino, seg, W, H, idx, trecho) -> Path | None   (None = falhou; quem chama usa o zoom comum)
"""
from __future__ import annotations

import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

FPS = 24
VENTO = re.compile(r"vent|voa|voand|empurr|corre|leste|arranc|tranco|freia|freio|onda|tsunami|terremot|trem", re.I)
ALEGRE = re.compile(r"inscrev|sininho|feliz|pula|comemor|boa notícia|gostou|tchau|próximo", re.I)


@lru_cache(maxsize=1)
def _sessao():
    from rembg import new_session
    return new_session("isnet-general-use")


def _mascara(rgb: np.ndarray) -> np.ndarray:
    from PIL import Image
    from rembg import remove
    m = remove(Image.fromarray(rgb), session=_sessao(), only_mask=True)
    return np.array(m, dtype=np.float32) / 255.0


def _objetos(alpha: np.ndarray, H: int, W: int) -> list[dict]:
    """Componentes conexos da máscara que valem animar (nem poeira, nem o planeta inteiro)."""
    import cv2
    duro = (alpha > 0.5).astype(np.uint8)
    n, rot, est, _ = cv2.connectedComponentsWithStats(duro, 8)
    objs = []
    area_tot = H * W
    for k in range(1, n):
        x, y, w, h, a = est[k]
        if a < 0.004 * area_tot or a > 0.55 * area_tot:
            continue
        if w > 0.92 * W:  # faixa de chão/horizonte inteira: fica no cenário
            continue
        m = (rot == k).astype(np.float32)
        m = cv2.dilate(m, np.ones((3, 3), np.uint8))
        objs.append({"m": np.minimum(m, 1.0) * alpha, "box": (x, y, w, h), "a": a})
    objs.sort(key=lambda o: -o["a"])
    return objs[:6]


def _fundo(rgb: np.ndarray, objs: list[dict]) -> np.ndarray:
    """Cenário sem os objetos: inpaint em resolução baixa (rápido) só onde os objetos estavam."""
    import cv2
    H, W = rgb.shape[:2]
    buraco = np.zeros((H, W), np.uint8)
    for o in objs:
        buraco |= (o["m"] > 0.05).astype(np.uint8)
    buraco = cv2.dilate(buraco, np.ones((15, 15), np.uint8))
    esc = 480 / W
    p = cv2.resize(rgb, (480, int(H * esc)), interpolation=cv2.INTER_AREA)
    b = cv2.resize(buraco, (480, int(H * esc)), interpolation=cv2.INTER_NEAREST)
    f = cv2.inpaint(p, b, 7, cv2.INPAINT_TELEA)
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    f = cv2.GaussianBlur(f, (0, 0), 2)
    m3 = cv2.GaussianBlur(buraco.astype(np.float32), (0, 0), 4)[..., None]
    return (rgb * (1 - m3) + f * m3).astype(np.uint8)


def _ease(x: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, x)))


def clipe_animado(img: Path, destino: Path, seg: float, W: int, H: int, idx: int = 0, trecho: str = "") -> Path | None:
    import cv2
    try:
        src = cv2.imread(str(img))
        if src is None:
            return None
        # cobre a tela com folga de 8% para a câmera andar sem mostrar borda
        Wc, Hc = int(W * 1.08), int(H * 1.08)
        s = max(Wc / src.shape[1], Hc / src.shape[0])
        src = cv2.resize(src, (int(src.shape[1] * s), int(src.shape[0] * s)), interpolation=cv2.INTER_CUBIC)
        y0, x0 = (src.shape[0] - Hc) // 2, (src.shape[1] - Wc) // 2
        src = src[y0:y0 + Hc, x0:x0 + Wc]
        rgb = cv2.cvtColor(src, cv2.COLOR_BGR2RGB)
        alpha = _mascara(rgb)
        objs = _objetos(alpha, Hc, Wc)
        if not objs:
            return None
        fundo = _fundo(rgb, objs)
        vento = bool(VENTO.search(trecho))
        alegre = bool(ALEGRE.search(trecho))
        rng = np.random.default_rng(idx * 7919 + 17)
        for j, o in enumerate(objs):
            x, y, w, h = o["box"]
            o["piv"] = (float(x + w / 2), float(y + h))  # balança e estica a partir dos pés
            o["fase"] = rng.uniform(0, 2 * math.pi)
            o["freq"] = rng.uniform(1.1, 1.6) * (1.6 if alegre else 1.0)
            o["atraso"] = 0.08 * j                 # objetos entram um depois do outro
        cam = [(1.00, 1.05, 0.0, 0.0), (1.05, 1.00, 0.0, 0.0), (1.03, 1.03, -0.025, 0.025), (1.03, 1.03, 0.025, -0.025)][idx % 4]
        n = max(1, int(seg * FPS))
        proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19",
                                 "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", str(destino)],
                                stdin=subprocess.PIPE)
        rgbf = rgb.astype(np.float32)
        pose_cache = {}  # só a pose atual de cada objeto (guardar todas estourava a memória do runner)
        for f in range(n):
            t = f / FPS
            tp = math.floor(t * 12) / 12            # poses "em dois": 12 por segundo
            quadro = fundo.astype(np.float32)
            for o in objs:
                chave = (id(o), round(tp, 4))
                if chave not in pose_cache:
                    for k_ in [k_ for k_ in pose_cache if k_[0] == id(o)]:
                        del pose_cache[k_]
                    te = max(0.0, tp - o["atraso"])
                    # pop de entrada com leve exagero (0 → 1.08 → 1.0)
                    if te < 0.35:
                        k = te / 0.35
                        esc = 0.82 + 0.26 * math.sin(k * math.pi / 2) - 0.08 * k * k
                    else:
                        esc = 1.0
                    ciclo = math.sin(2 * math.pi * o["freq"] * te + o["fase"])
                    pulo = abs(ciclo) if alegre else 0.5 + 0.5 * ciclo
                    sy = esc * (1 + 0.035 * ciclo)      # squash & stretch
                    sx = esc * (1 - 0.025 * ciclo)
                    ang = 2.2 * math.sin(2 * math.pi * o["freq"] * 0.5 * te + o["fase"])
                    dx = dy = 0.0
                    dy -= (0.018 if alegre else 0.006) * H * pulo
                    if vento:
                        ang += 4.0 + 2.5 * math.sin(2 * math.pi * 3.0 * te)
                        dx += 0.05 * W * _ease(te / max(seg, 0.1)) + 3.5 * math.sin(2 * math.pi * 7 * te)
                    px, py = o["piv"]
                    M = cv2.getRotationMatrix2D((px, py), ang, 1.0)
                    M[:, :2] = M[:, :2] @ np.diag([sx, sy])
                    M[:, 2] = [px - (M[0, 0] * px + M[0, 1] * py) + dx, py - (M[1, 0] * px + M[1, 1] * py) + dy]
                    a = cv2.warpAffine(o["m"], M, (Wc, Hc), flags=cv2.INTER_LINEAR)
                    c = cv2.warpAffine(rgbf, M, (Wc, Hc), flags=cv2.INTER_LINEAR)
                    ys, xs = np.nonzero(a > 0.003)
                    if len(ys) == 0:
                        pose_cache[chave] = None
                    else:  # só a caixa do objeto (bem mais rápido que compor a tela inteira)
                        y1b, y2b, x1b, x2b = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
                        pose_cache[chave] = ((y1b, y2b, x1b, x2b), a[y1b:y2b, x1b:x2b, None], c[y1b:y2b, x1b:x2b])
                pc = pose_cache[chave]
                if pc is not None:
                    (y1b, y2b, x1b, x2b), a, c = pc
                    reg = quadro[y1b:y2b, x1b:x2b]
                    quadro[y1b:y2b, x1b:x2b] = reg * (1 - a) + c * a
            # câmera lenta sobre tudo (fundo + personagens)
            k = _ease(t / max(seg, 0.1))
            z = cam[0] + (cam[1] - cam[0]) * k
            cxm = Wc / 2 + cam[2] * W * (k - 0.5)
            cym = Hc / 2 + cam[3] * H * (k - 0.5)
            ww, hh = W / z * (Wc / W) / 1.08, H / z * (Hc / H) / 1.08
            x1, y1 = int(max(0, min(Wc - ww, cxm - ww / 2))), int(max(0, min(Hc - hh, cym - hh / 2)))
            corte = quadro[y1:y1 + int(hh), x1:x1 + int(ww)]
            out = cv2.resize(corte, (W, H), interpolation=cv2.INTER_LINEAR)
            proc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
        proc.stdin.close()
        proc.wait()
        return destino if proc.returncode == 0 and destino.exists() else None
    except Exception as e:  # noqa: BLE001
        print(f"[desenho_animado] cena {idx}: {e}")
        return None
