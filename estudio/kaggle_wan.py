"""Anima as cenas de um roteiro animado com o Wan 2.2 (FastWan 5B) na GPU grátis do Kaggle.

1. Gera a ilustração de cada cena (estilo desenho) com as fontes de imagem do sistema.
2. Monta um "kernel" do Kaggle (script Python) com as imagens embutidas e o envia pela API.
3. O Kaggle instala o Wan2GP (open source), baixa o modelo e anima cada imagem (~4 s por cena).
4. Espera terminar, baixa os clipes e manda a sequência para o Telegram.

Uso:  python -m estudio.kaggle_wan roteiros_animados/tempestade.json
Precisa dos segredos KAGGLE_USERNAME e KAGGLE_KEY (conta com telefone verificado).
"""
import base64
import shutil
import hashlib
import json
import re
import os
import random
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

from estudio.base import SAIDA, carregar_canal, log
from estudio.agentes import publicador, visual

ESTILO = ("cinematic photorealistic epic film still, dramatic volumetric god rays, floating dust particles, deep chiaroscuro, "
          "muted earthy tones, vertical 9:16")
REGRA = ("Jesus and all people only seen from behind, as dark silhouettes or tiny figures far away, faces never visible. "
         "Only the characters described, no crowd, no extra people in the background. "
         "Strictly first century objects: clay and stone only, no glass cups, no bottles, nothing modern. "
         "Reject random objects that were not requested (bottles, potted plants, hanging lamps, furniture, statues) "
         "and architecture from the wrong culture or period (for example Chinese pagodas in Babylon)")
SLUG = "estudio-animacao"
# assinatura no rodapé, igual à dos outros vídeos (branca 70%, espaçada)
ESTILO_ASSINATURA = ("Style: Sig,DejaVu Sans,30,&H4DFFFFFF,&H4DFFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,6,0,1,2,1,2,"
                     "70,70,110,1")

SCRIPT_KAGGLE = r'''
import base64, shutil, json, os, subprocess, sys, time
from pathlib import Path
t0 = time.time()
def sh(cmd, **kw):
    print(">>", cmd if isinstance(cmd, str) else " ".join(cmd), flush=True)
    r = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True, **kw)
    if r.returncode:
        print(r.stdout[-4000:], r.stderr[-4000:], flush=True)
        raise SystemExit(f"falhou: {cmd}")
    return r.stdout
print(sh("nvidia-smi"), flush=True)
CENAS = json.loads(base64.b64decode("__CENAS__"))
OUT = Path("/kaggle/working/clipes"); OUT.mkdir(parents=True, exist_ok=True)
TMP = Path("/kaggle/temp"); TMP.mkdir(parents=True, exist_ok=True)
ROOT = TMP / "Wan2GP"
sh(["git", "clone", "-q", "--depth", "1", "https://github.com/deepbeepmeep/Wan2GP.git", str(ROOT)])
sh("apt-get update -qq && apt-get install -y -qq --no-install-recommends ffmpeg libglib2.0-0 libgl1 libportaudio2")
import torch
cons = TMP / "constraints.txt"
linhas = [f"torch=={torch.__version__.split('+')[0]}"]
for nome in ("torchvision", "torchaudio"):
    try:
        linhas.append(f"{nome}=={__import__(nome).__version__.split('+')[0]}")
    except Exception:
        pass
cons.write_text("\n".join(linhas) + "\n")
env = {**os.environ, "PIP_NO_CACHE_DIR": "1", "HF_HOME": str(TMP / "hf"), "XDG_CACHE_HOME": str(TMP / "cache")}
os.environ.update(env)
sh([sys.executable, "-m", "pip", "install", "-q", "-r", str(ROOT / "requirements.txt"), "-c", str(cons)], env=env)
alvo = ROOT / "preprocessing/matanyone/tools/interact_tools.py"
if alvo.exists():
    alvo.write_text(alvo.read_text().replace("matplotlib.use('TkAgg')", "matplotlib.use('Agg')"))
print(f"instalação ok em {time.time() - t0:.0f}s", flush=True)
os.chdir(ROOT); sys.path.insert(0, str(ROOT))
from shared.api import init
session = init(root=ROOT, output_dir=OUT, cli_args=["--attention", "sdpa", "--profile", "5"])
rel = {}
for i, c in enumerate(CENAS):
    ini = time.time()
    if c.get("tipo") == "imagem":  # ilustração com o Z-Image Turbo (Apache 2.0)
        s = {"model_type": c.get("modelo", "z_image"), "prompt": c["prompt"], "resolution": c.get("resolucao", "768x1344"),
             "num_inference_steps": c.get("passos", 8), "guidance_scale": 0, "seed": c.get("seed", 42), "batch_size": 1}
    else:  # animação com o Wan 2.2 FastWan
        img = TMP / f"cena_{i}.jpg"
        img.write_bytes(base64.b64decode(c["img"]))
        try:
            from PIL import Image
            w, h = (int(x) for x in c.get("resolucao", "704x1280").split("x"))
            Image.open(img).convert("RGB").resize((w, h), Image.LANCZOS).save(img, quality=95)
        except Exception as e:
            print("ampliar imagem:", e, flush=True)
        s = {"model_type": "ti2v_2_2_fastwan", "prompt": c["prompt"], "image_prompt_type": "S",
             "image_start": str(img), "resolution": c.get("resolucao", "704x1280"), "video_length": c.get("quadros", 97),
             "num_inference_steps": c.get("passos", 4), "guidance_scale": 1, "flow_shift": 3, "seed": c.get("seed", 42),
             "negative_prompt": c.get("negativo", "")}
    try:
        res = session.submit_task(s).result()
    except Exception as e:
        print(f"item {i}: exceção {e}", flush=True)
        rel[i] = {"ok": False, "erro": str(e)[:300]}
        continue
    arqs = [str(f) for f in getattr(res, "generated_files", [])]
    print(f"item {i} ({c.get('tipo', 'video')}): ok={res.success} {time.time() - ini:.0f}s {arqs}", flush=True)
    if not res.success:
        for e in res.errors:
            print("  erro:", e.message, flush=True)
    nome = c.get("nome", f"clipe_{i}")
    for f in arqs:
        ext = Path(f).suffix.lower()
        if ext in (".mp4", ".png", ".jpg", ".jpeg", ".webp"):
            Path(f).rename(OUT / f"{nome}{ext}")
            break
    rel[i] = {"ok": res.success, "segundos": round(time.time() - ini)}
(OUT / "relatorio.json").write_text(json.dumps({"total_s": round(time.time() - t0), "cenas": rel}))
print("FIM", json.dumps(rel), flush=True)
'''


def _rodar_modal(cenas: list, pasta: Path, etapa: str = "imagens") -> tuple[Path, str]:
    """Mesmo contrato do _rodar_kaggle, só para imagens (Z-Image Turbo no Modal — Kaggle suspenso em 21/11)."""
    itens = [c for c in cenas if c.get("tipo") == "imagem"]
    entrada = pasta / f"modal_{etapa}.json"
    entrada.write_text(json.dumps(itens))
    saida = pasta / f"modal_{etapa}"
    t = time.time()
    r = subprocess.run([sys.executable, "-m", "modal", "run", str(Path(__file__).parent / "modal_imagens.py"),
                        "--entrada", str(entrada), "--saida", str(saida)], capture_output=True, text=True)
    print((r.stdout + r.stderr)[-3000:])
    log("wan", f"Modal ({etapa}): {len(list(saida.glob('*.png'))) if saida.exists() else 0}/{len(itens)} imagens "
               f"em {(time.time() - t) / 60:.1f} min (código {r.returncode})")
    rel = saida / "relatorio.json"
    return saida, rel.read_text() if rel.exists() else ""


def _rodar_modelscope(cenas: list, pasta: Path, etapa: str = "imagens") -> tuple[Path, str]:
    """Mesmo contrato do _rodar_kaggle: Z-Image-Turbo pela API-Inference gratuita do ModelScope (Alibaba)."""
    if (Path(__file__).resolve().parents[1] / "dados" / "modelscope_pausado.txt").exists():
        os.environ["MODELSCOPE_SEM_SALDO"] = "1"  # Magicubes reservados (ex.: treino de estilo) — vai direto à reserva
    import requests
    from concurrent.futures import ThreadPoolExecutor
    tok = os.environ["MODELSCOPE_TOKEN"]
    bases = [b for b in (os.getenv("MODELSCOPE_BASE"), "https://api-inference.modelscope.ai") if b]  # conta é do .ai
    saida = pasta / f"modelscope_{etapa}"
    saida.mkdir(parents=True, exist_ok=True)
    itens = [c for c in cenas if c.get("tipo") == "imagem"]
    H = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}

    def gerar(c):
        w, h = (int(x) for x in c.get("resolucao", "768x1344").split("x"))
        corpo = {"model": os.getenv("MODELSCOPE_MODELO", "Tongyi-MAI/Z-Image-Turbo"), "prompt": c["prompt"][:2000],
                 "size": f"{w}x{h}", "seed": int(c.get("seed", 42)), "steps": c.get("passos", 9)}
        if os.getenv("MODELSCOPE_LORA"):
            corpo["loras"] = os.environ["MODELSCOPE_LORA"]
            if os.getenv("MODELSCOPE_GATILHO") and not corpo["prompt"].startswith(os.environ["MODELSCOPE_GATILHO"]):
                corpo["prompt"] = f"{os.environ['MODELSCOPE_GATILHO']}, {corpo['prompt']}"[:2000]
        for base in bases:
            try:
                r = requests.post(f"{base}/v1/images/generations", headers={**H, "X-ModelScope-Async-Mode": "true"},
                                  json=corpo, timeout=60)
                if r.status_code >= 400:
                    log("wan", f"ModelScope {base[-3:]}: {r.status_code} {r.text[:200]}")
                    if r.status_code in (402, 429) or any(x in r.text.lower() for x in ("quota", "magicube", "balance", "insufficient")):
                        os.environ["MODELSCOPE_SEM_SALDO"] = "1"  # não insiste: o resto da produção vai direto à reserva
                    if "not supported on the international site" in r.text.lower():
                        # 09/12: o site internacional passou a recusar TODA geração de imagem (todos os modelos)
                        os.environ["MODELSCOPE_SEM_SALDO"] = os.environ["MODELSCOPE_INDISPONIVEL"] = "1"
                    continue
                tid = r.json()["task_id"]
                for _ in range(90):
                    time.sleep(4)
                    st = requests.get(f"{base}/v1/tasks/{tid}", headers={**H, "X-ModelScope-Task-Type": "image_generation"},
                                      timeout=30).json()
                    if st.get("task_status") == "SUCCEED":
                        url = st["output_images"][0]
                        (saida / f"{c['nome']}.png").write_bytes(requests.get(url, timeout=60).content)
                        (saida / f"{c['nome']}.url").write_text(url)  # para consertar com o Qwen-Image-Edit
                        return True
                    if st.get("task_status") == "FAILED":
                        log("wan", f"ModelScope falhou {c['nome']}: {str(st)[:200]}")
                        break
            except Exception as e:  # noqa: BLE001
                log("wan", f"ModelScope erro {c['nome']}: {e}")
        return False

    _cpu = {}
    _cpu_lock = __import__("threading").Lock()

    def _cpu_sdxl(cena, destino, **_):
        # 11/12: reserva SEM COTA — SDXL-Turbo na CPU do próprio runner do GitHub (~55 s por imagem, custo zero).
        # Testado em 11/12 (ferramentas/teste_imagem_cpu.py): bem melhor que o Pollinations anônimo, que desenhava
        # dinossauro como ave e repetia imagens. Fica antes do Pollinations.
        if os.getenv("SEM_CPU_SDXL"):
            return False
        with _cpu_lock:
            if "pipe" not in _cpu:
                try:
                    import torch
                    from diffusers import AutoPipelineForText2Image
                    torch.set_num_threads(os.cpu_count() or 4)
                    _cpu["pipe"] = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo",
                                                                            torch_dtype=torch.float32).to("cpu")
                    log("wan", "reserva CPU (SDXL-Turbo) carregada")
                except Exception as e:  # noqa: BLE001
                    os.environ["SEM_CPU_SDXL"] = "1"
                    log("wan", f"reserva CPU indisponível: {str(e)[-200:]}")
                    return False
            w, h = cena.get("largura", 768), cena.get("altura", 1344)
            esc = 768 / max(w, h)  # SDXL-Turbo rende bem até ~768 px; o vídeo amplia depois
            w2, h2 = max(256, int(w * esc) // 8 * 8), max(256, int(h * esc) // 8 * 8)
            img = _cpu["pipe"](prompt=cena["prompt_imagem"], num_inference_steps=2, guidance_scale=0.0,
                               width=w2, height=h2).images[0]
            img.resize((w, h)).save(destino, quality=93)
            return True

    def gerar_com_reserva(c):
        # 24/11: a API de imagem do ModelScope consome "Magicubes" (~200/dia grátis). Sem saldo ou com erro,
        # a imagem sai pela Cloudflare (cota diária própria) em vez de derrubar a produção.
        if not os.getenv("MODELSCOPE_SEM_SALDO") and gerar(c):
            return True
        try:
            from estudio.agentes import visual
            w, h = (int(x) for x in c.get("resolucao", "768x1344").split("x"))
            jpg = saida / f"{c['nome']}.jpg"
            for nome, fonte in (("Cloudflare", visual._cloudflare), ("CPU SDXL-Turbo", _cpu_sdxl), ("Pollinations", visual._pollinations)):
                try:
                    ok = fonte(cena={"prompt_imagem": c["prompt"], "largura": w, "altura": h}, destino=jpg,
                               usados=set(), canal={}, seed=int(c.get("seed", 42)))
                except Exception as e:  # noqa: BLE001
                    log("wan", f"reserva {nome} falhou {c['nome']}: {e}")
                    ok = False
                if ok:
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(jpg), str(saida / f"{c['nome']}.png")],
                                   check=True)
                    log("wan", f"{c['nome']}: ModelScope sem saldo/erro → {nome}")
                    return True
        except Exception as e:  # noqa: BLE001
            log("wan", f"reserva Cloudflare falhou {c['nome']}: {e}")
        return False

    def via_kaggle(lista):
        # 10/12 (melhoria contínua): com o ModelScope fora, tudo caía no Pollinations (Cloudflare sem cota) e o doc.
        # ep.10 saiu com 15 cenas repetidas e floresta vazia no lugar dos bichos. Reserva de qualidade: o MESMO
        # Z-Image-Turbo na GPU do Kaggle. Se o Kaggle falhar, segue a reserva antiga (Cloudflare/Pollinations).
        if not lista or not os.getenv("KAGGLE_USERNAME") or os.getenv("SEM_KAGGLE_RESERVA"):
            return
        try:
            teste = _kaggle("kernels", "list", "--mine", "--page-size", "1", check=False).lower()
            if any(x in teste for x in ("401", "403", "unauthorized", "forbidden", "error")):
                raise RuntimeError(teste[-200:])
            s_k, _ = _rodar_kaggle(lista, pasta, f"{etapa}_kaggle")
            n = 0
            for c in lista:
                arq = next((x for x in s_k.rglob(f"{c['nome']}.*") if x.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")), None)
                if arq:
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(arq), str(saida / f"{c['nome']}.png")],
                                   check=True)
                    n += 1
            log("wan", f"ModelScope indisponível → Kaggle (mesmo Z-Image-Turbo): {n}/{len(lista)} imagens")
            if not n:
                os.environ["SEM_KAGGLE_RESERVA"] = "1"
        except Exception as e:  # noqa: BLE001
            os.environ["SEM_KAGGLE_RESERVA"] = "1"  # não tenta de novo nas próximas rodadas
            log("wan", f"reserva Kaggle falhou: {str(e)[-300:]}")

    t = time.time()
    if itens and not os.getenv("MODELSCOPE_SEM_SALDO"):
        gerar(itens[0])  # sonda: descobre já na 1ª imagem se o ModelScope está gerando
    if os.getenv("MODELSCOPE_INDISPONIVEL"):
        via_kaggle([c for c in itens if not (saida / f"{c['nome']}.png").exists()])
    faltam = [c for c in itens if not (saida / f"{c['nome']}.png").exists()]
    with ThreadPoolExecutor(int(os.getenv("MODELSCOPE_PARALELO", "3"))) as ex:
        list(ex.map(gerar_com_reserva, faltam))
    res = [(saida / f"{c['nome']}.png").exists() for c in itens]
    rel = {"total_s": round(time.time() - t), "cenas": {i: {"ok": ok} for i, ok in enumerate(res)}}
    (saida / "relatorio.json").write_text(json.dumps(rel))
    log("wan", f"ModelScope ({etapa}): {sum(res)}/{len(itens)} imagens em {(time.time() - t) / 60:.1f} min")
    return saida, json.dumps(rel)


def _editar_modelscope(url: str, instrucao: str, destino: Path, W: int, H: int) -> Path | None:
    """Conserta uma imagem reprovada com o Qwen-Image-Edit (API gratuita do ModelScope) em vez de gerar outra."""
    if (Path(__file__).resolve().parents[1] / "dados" / "modelscope_pausado.txt").exists():
        os.environ["MODELSCOPE_SEM_SALDO"] = "1"  # Magicubes reservados (ex.: treino de estilo) — vai direto à reserva
    import requests
    tok = os.getenv("MODELSCOPE_TOKEN")
    if not tok or not url or os.getenv("MODELSCOPE_SEM_SALDO"):
        return None
    H_ = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
    base = "https://api-inference.modelscope.ai"
    try:
        r = requests.post(f"{base}/v1/images/generations", headers={**H_, "X-ModelScope-Async-Mode": "true"}, timeout=60,
                          json={"model": "Qwen/Qwen-Image-Edit", "prompt": instrucao[:800], "image_url": [url]})
        if not r.ok:
            log("wan", f"Qwen-Image-Edit recusou: {r.status_code} {r.text[:150]}")
            return None
        tid = r.json()["task_id"]
        for _ in range(75):
            time.sleep(4)
            st = requests.get(f"{base}/v1/tasks/{tid}", headers={**H_, "X-ModelScope-Task-Type": "image_generation"},
                              timeout=30).json()
            if st.get("task_status") == "SUCCEED":
                bruto = destino.with_suffix(".edit.png")
                bruto.write_bytes(requests.get(st["output_images"][0], timeout=60).content)
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(bruto), "-vf",
                                f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-q:v", "2",
                                str(destino)], check=True)  # a edição devolve outra proporção: volta ao quadro da cena
                return destino
            if st.get("task_status") == "FAILED":
                return None
    except Exception as e:  # noqa: BLE001
        log("wan", f"Qwen-Image-Edit falhou: {e}")
    return None


def _kaggle(*args, check=True) -> str:
    r = subprocess.run([sys.executable, "-m", "kaggle", *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"kaggle {' '.join(args)}: {r.stdout[-800:]} {r.stderr[-800:]}")
    return r.stdout + r.stderr


def _ts(t: float) -> str:
    h, m = int(t // 3600), int(t % 3600 // 60)
    return f"{h}:{m:02d}:{t % 60:05.2f}"


def _dur(arq: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                                capture_output=True, text=True).stdout.strip() or 0)


def _rodar_kaggle(cenas: list, pasta: Path, etapa: str = "video") -> tuple[Path, str]:
    usuario = os.environ["KAGGLE_USERNAME"]
    kdir = pasta / f"kernel_{etapa}"
    kdir.mkdir()
    pacote = base64.b64encode(json.dumps(cenas).encode()).decode()
    (kdir / "script.py").write_text(SCRIPT_KAGGLE.replace("__CENAS__", pacote), encoding="utf-8")
    meta = {"id": f"{usuario}/{SLUG}", "title": SLUG, "code_file": "script.py", "language": "python",
            "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True,
            "machine_shape": os.getenv("KAGGLE_MAQUINA", "NvidiaTeslaT4"),
            "dataset_sources": [], "competition_sources": [], "kernel_sources": []}
    (kdir / "kernel-metadata.json").write_text(json.dumps(meta))
    log("wan", f"script: {(kdir / 'script.py').stat().st_size / 1024:.0f} KB")
    # Se uma sessão anterior (ex.: produção cancelada no GitHub) ainda roda no Kaggle, o push é recusado (400):
    # espera ela terminar antes de enviar.
    for _ in range(45):
        st = _kaggle("kernels", "status", f"{usuario}/{SLUG}", check=False).lower()
        if not any(x in st for x in ("running", "queued")):
            break
        log("wan", f"sessão anterior ainda ativa no Kaggle ({st.strip()[-40:]}) — aguardando")
        time.sleep(120)
    for tentativa in range(6):
        try:
            saida_push = _kaggle("kernels", "push", "-p", str(kdir)).strip()
            log("wan", saida_push)
            if "quota" in saida_push.lower() or "push error" in saida_push.lower():
                # sem isso o código lia a saída da sessão ANTERIOR do Kaggle como se fosse desta
                raise RuntimeError(f"Kaggle recusou a sessão: {saida_push}")
            break
        except RuntimeError as e:
            if tentativa == 5:
                raise
            log("wan", f"push recusado ({str(e)[-200:]}); nova tentativa em 5 min")
            if tentativa == 1:  # sem escolher a GPU (o Kaggle escolhe a disponível)
                meta.pop("machine_shape", None)
                (kdir / "kernel-metadata.json").write_text(json.dumps(meta))
            time.sleep(300)
    inicio, status, repush, na_fila = time.time(), "", 0, None
    while time.time() - inicio < float(os.getenv("WAN_LIMITE_MIN", "150")) * 60:
        time.sleep(60)
        status = _kaggle("kernels", "status", f"{usuario}/{SLUG}", check=False)
        log("wan", f"{(time.time() - inicio) / 60:.0f} min — {status.strip()[-60:]}")
        if "queued" in status.lower():  # parado na fila do Kaggle: uma nova versão costuma destravar
            na_fila = na_fila or time.time()
            if time.time() - na_fila > 20 * 60 and repush < int(os.getenv("WAN_REPUSH", "0")):  # reenvio criava sessão duplicada (José, 14/11)
                repush += 1
                log("wan", f"20 min na fila do Kaggle — reenviando (tentativa {repush}/1)")
                _kaggle("kernels", "push", "-p", str(kdir), check=False)
                na_fila = time.time()
        else:
            na_fila = None
        if any(x in status.lower() for x in ("complete", "error", "cancel")):
            break
    saida = pasta / f"kaggle_{etapa}"
    saida.mkdir()
    _kaggle("kernels", "output", f"{usuario}/{SLUG}", "-p", str(saida), check=False)
    for lg in saida.glob("*.log"):
        texto = lg.read_text(errors="ignore")
        try:  # o log do Kaggle vem em JSON (lista de {stream_name, data})
            texto = "".join(x.get("data", "") for x in json.loads(texto))
        except Exception:  # noqa: BLE001
            pass
        (pasta / f"kaggle_log_{etapa}.txt").write_text(texto)
        print("\n".join(texto.splitlines()[-40:]))
    rel = next(saida.rglob("relatorio.json"), None)
    log("wan", f"status final: {status.strip()[-60:]} · {len(list(saida.rglob('*.*')))} arquivo(s)")
    return saida, rel.read_text() if rel else ""


MOVIMENTO_PERGUNTA = """You write motion prompts for an image-to-video model (Wan 2.2) that animates THIS exact image.
Desired feel for the scene: "{desejado}"
Rules: describe ONLY elements that are clearly visible in the image; never add people, animals or objects that are not
there; people must stay completely still and keep facing the same direction (never turning around, never looking at the
camera, no head movement, no new poses, no bending, no splitting); prefer gentle natural motion: cloth and hair
in the breeze, light and rays, clouds, water, leaves, particles, a slow camera push-in. One short English sentence, max 45 words.
Answer only JSON: {{"movimento": "..."}}"""


def _movimento(img: Path, desejado: str) -> str:
    """O Gemini olha a ilustração pronta e descreve um movimento só com o que está nela (evita o Wan inventar gente)."""
    chave = os.getenv("GEMINI_API_KEY")
    if not chave:
        return desejado
    try:
        import requests
        from estudio.agentes.revisor_visual import API, _miniatura
        from estudio.base import gemini_flash
        corpo = {"contents": [{"parts": [{"inline_data": {"mime_type": "image/jpeg", "data": _miniatura(img)}},
                                         {"text": MOVIMENTO_PERGUNTA.format(desejado=desejado)}]}],
                 "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
        for modelo in dict.fromkeys(["gemini-flash-lite-latest", gemini_flash(), "gemini-flash-latest"]):
            r = requests.post(f"{API}/models/{modelo}:generateContent", params={"key": chave}, json=corpo, timeout=40)
            if r.ok:
                mov = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])["movimento"]
                log("wan", f"movimento ({img.stem}): {mov}")
                return mov
    except Exception as e:  # noqa: BLE001
        log("wan", f"prompt de movimento automático falhou ({e})")
    return desejado


CLIPE_PERGUNTA = """These are 3 frames (start, middle, end) of a short animated clip for a Christian channel.
Intended scene: "{cena}"
Reject (ok=false) if ANY frame shows: a visible human face (front or profile) or a deformed/melted face or body,
a person turning toward the camera, people or animals appearing that are not in the first frame, extra or melted limbs,
ANY modern object anywhere in the frame (lamp posts, street lights, electric wires, paved or asphalt roads, phones,
paper cards, glass cups, bottles, modern benches or tables, modern buildings or red tile roofs, cars),
modern clothing (suits, jackets, jeans), crowds or lines of people not described in the scene,
text or watermark, or heavy flicker/morphing between frames. Check corners and background carefully.
Small dark silhouettes seen from behind are fine. Answer only JSON: {{"ok": true/false, "motivo": "curto, em português"}}"""


def _checar_clipe(clipe: Path, cena: str) -> dict:
    """O Gemini olha 3 quadros do clipe animado e reprova rostos, gente surgindo, deformações e objetos modernos."""
    chave = os.getenv("GEMINI_API_KEY")
    if not chave:
        return {"ok": True}
    try:
        import requests
        from estudio.agentes.revisor_visual import API
        from estudio.base import gemini_flash
        d = _dur(clipe)
        partes = []
        for k, frac in enumerate((0.1, 0.5, 0.92)):
            q = clipe.with_name(f"{clipe.stem}_q{k}.jpg")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{d * frac:.2f}", "-i", str(clipe), "-frames:v", "1",
                            "-vf", "scale=640:-1", "-q:v", "3", str(q)], check=True)
            partes.append({"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(q.read_bytes()).decode()}})
        corpo = {"contents": [{"parts": partes + [{"text": CLIPE_PERGUNTA.format(cena=cena)}]}],
                 "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
        for modelo in dict.fromkeys([gemini_flash(), "gemini-flash-latest", "gemini-flash-lite-latest"]):
            r = requests.post(f"{API}/models/{modelo}:generateContent", params={"key": chave}, json=corpo, timeout=60)
            if r.ok:
                v = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
                if isinstance(v, list):
                    v = next((x for x in v if isinstance(x, dict)), {"ok": False})
                return v
    except Exception as e:  # noqa: BLE001
        log("wan", f"checagem do clipe falhou ({e})")
    return {"ok": False, "motivo": "checagem indisponível — por segurança vira ilustração com movimento de câmera"}


_SEM_GENTE = re.compile(r",?\s*\b(no people|no humans?|no hands?|nobody[^,.]*|no faces?|faces? (?:not|never) visible|no crowd|no extra people[^,.]*|"
                        r"(?:tiny |small )?(?:distant )?(?:dark )?silhouettes? of [^,.]*|seen from behind|no modern objects|no glass)\b", re.I)


_NEGACAO_BICHO = re.compile(r",?\s*(?:\bNOT (?:an? )?[^,.:;]+|\bno (?:human )?(?:skulls?|brains?|feathers?|beaks?|teeth|dragons?|birds?|bats?)\b)")


# 16/12 (melhoria contínua): "no houses, no towns, no roads, no power lines" (na época do Antes de Nós) e "no museum
# display base, no pedestal" (no prompt do T. rex vivo) faziam o Z-Image DESENHAR casas, postes e pedestais de museu:
# Short do pterossauro (cenas 7 e 8 reprovadas em todas as rodadas) e doc. ep.12 do T. rex (14 cenas repetidas).
_NEGACAO_OBRA = re.compile(
    r",?\s*\b(?:with\s+)?(?:no|without)\s+(?:modern\s+|human\s+)?(?:buildings?|houses?|huts?|towns?|villages?|cities|city|roads?|"
    r"vehicles?|cars?|power lines?|poles?|towers?|boats?|ships?|fences?|farms?|fields? of crops|museum|pedestals?|"
    r"display|exhibit|vitrines?|glass cases?|signs?|labels?|plaques?)\b[^,.;]*", re.I)
_OBRA_HUMANA = re.compile(r"building|house|hut|town|village|cit|road|vehicle|car|power|pole|tower|boat|ship|fence|farm|crop",
                          re.I)


def _tirar_obras(txt: str) -> tuple[str, bool]:
    """Tira as negações de construções/objetos de museu. Devolve (texto, tirou_construção_humana)."""
    tiradas = _NEGACAO_OBRA.findall(txt or "")
    limpo = _NEGACAO_OBRA.sub("", txt or "").replace(" ,", ",").replace(";,", ";").replace(",,", ",").strip(" ,;")
    return limpo, any(_OBRA_HUMANA.search(t) for t in tiradas)


_MACHADO_MAO = re.compile(r"\b(?:stone |acheulean |prehistoric )*hand[- ]?axes?\b", re.I)


def _prompt_imagem(base: str, estilo: str, vazia: bool = True,
                   epoca: str = "Strictly first century objects of clay, stone, wood and cloth", moderno: bool = False,
                   animal: bool = False) -> str:
    # 04/12 (melhoria contínua): "hand axe" virava machadinha de cabo em T (Short dos machados do Kalahari)
    base = _MACHADO_MAO.sub("almond-shaped palm-sized flaked stone biface tool with no handle", base)
    base, sem_obra_b = _tirar_obras(base)
    epoca, sem_obra_e = _tirar_obras(epoca)
    if (sem_obra_b or sem_obra_e) and "uninhabited" not in epoca:
        epoca = f"{epoca}, pristine uninhabited land untouched by humans".strip(" ,")
    if moderno:  # novela: a descrição já traz os personagens; só junta lugar/época e estilo
        return f"{base.strip(' ,.')}. {epoca}. {estilo}"
    """O Z-Image não tem prompt negativo: escrever "no people" faz ele DESENHAR gente. Tira essas menções e descreve
    a cena como vazia (natureza-morta/ambiente) quando não há mãos em cena."""
    limpo = _SEM_GENTE.sub("", _NEGACAO_BICHO.sub("", base)).replace(" ,", ",").strip(" ,.")
    # 14/12 (Revisor, #510): pelo mesmo motivo, "NOT a bird" virou pterossauro com PENAS (cenas 7 e 9) e
    # "no human skull" desenhou crânio humano (cena 8). Tira essas negações; o resto do prompt já descreve o certo.
    # 2026-11-29 (melhoria contínua): a época também vinha com "no people, no hands" (virava gente/mão na imagem)
    epoca = _SEM_GENTE.sub("", epoca).replace(" ,", ",").replace(";,", ";").strip(" ,.;")
    if animal:  # bicho extinto (Antes de Nós): "tiny arms" do T. rex virava "mãos em close" e o plano aberto
        # pedia "figuras minúsculas ao longe" → mãos humanas e pessoinhas de calça jeans em 2 Shorts de 29/11
        extra = ("wildlife photograph, the animal alone in untouched wilderness" if not vazia
                 else "untouched wilderness, landscape only")
    elif re.search(r"\bhands?\b|\barms?\b", limpo, re.I):
        extra = "close-up framing on the hands and objects only, cropped at the wrists"
    elif vazia:
        extra = "empty deserted scene, still life, environment only"
    else:  # cena aberta com figuras minúsculas ao longe (plano alto, estilo cinematográfico)
        extra = "very wide high-angle establishing shot, every figure tiny and far away"
    return f"{limpo}. {extra}. {epoca}. {estilo}"


# 04/12 (melhoria contínua): cena que descreve lugar/objeto feito pelo homem (porta, cela, rua, casa, correntes…) não
# tem vídeo equivalente no banco de paisagens — o Pixabay devolvia lua, nuvem ou céu qualquer. Vai para imagem gerada.
_LUGAR_CONSTRUIDO = re.compile(
    r"\b(doors?|doorway|gates?|gateway|prison|cells?|dungeon|corridor|chains?|shackles?|streets?|alley|houses?|"
    r"courtyard|rooms?|upper room|walls?|palace|towers?|ramparts?|city|town|village|temple|synagogue|tomb|roofs?|"
    r"market|tables?|altar|stairs?|window|tent|inn|stable|throne|jerusalem|ruins?)\b", re.I)


# 19/12 (Revisor, #541): "old olive branches", "olive branches full of fruit" e "vineyard" caíam em "forest", "field" ou
# "tree" (o 1º tema que casa) e a revelação dos brotos de oliveira saiu com pinheiro e neve. Planta que a fala NOMEIA
# vem da imagem gerada, que desenhou as oliveiras certas nas outras cenas do mesmo vídeo.
_PLANTA_NOMEADA = re.compile(r"\b(olives?|vineyards?|grapevines?|fig trees?|fireflies)\b", re.I)


def _quadros(seg: float) -> int:
    """Wan 2.2 5B gera a 24 fps, com 4k+1 quadros; teto de 145 (~6 s)."""
    n = int(seg * 24) + 1
    n = n + (1 - n % 4) % 4
    return max(49, min(145, n))


def _norm(w: str) -> str:
    return re.sub(r"[^\wà-ú]", "", w.lower())


# 18/12 (Revisor, #525 e #533): o primeiro tema que casa vence; "soft rain over dry golden hills" virava folha molhada
# na fala "sequei", e "northern lights over a calm lake" virava lago de dia. Terra seca e céu raro vêm antes.
PEXELS_TEMAS = [("cracked", "desert dunes sunset"), (" dry ", "desert dunes sunset"),
                ("milky way", "milky way night sky"), ("northern lights", "northern lights"),
                ("waterfall", "waterfall nature"), ("cachoeira", "waterfall nature"), ("sea", "ocean waves sunset"),
                ("ocean", "ocean waves"), ("beach", "beach waves sunset"), ("forest", "forest sunlight"),
                ("lake", "calm lake mountains"), ("river", "river forest"), ("stream", "forest stream"),
                ("mountain", "mountains clouds nature"), ("star", "starry night sky"), ("milky way", "milky way night sky"),
                ("aurora", "northern lights"), ("northern lights", "northern lights"), ("field", "flower field sunset"),
                ("lavender", "lavender field"), ("sunflower", "sunflower field"), ("sunrise", "sunrise nature"),
                ("sunset", "sunset nature"), ("moon", "moon night clouds"), ("cloud", "clouds sky timelapse"),
                ("rain", "rain on leaves"), ("valley", "green valley nature"), ("hill", "green hills meadow"),
                ("canyon", "canyon sunset"), ("dock", "lake dock sunrise"), ("pier", "lake dock sunrise"),
                ("palm", "tropical beach palm trees"), ("wheat", "wheat field sunset"), ("bay", "ocean coast nature"),
                ("snow", "snowy forest"), ("meadow", "meadow flowers"), ("tea plantation", "green hills fog"),
                ("blossom", "cherry blossom"), ("dew", "dew grass morning"), ("tree", "tree field sunset"),
                ("desert", "desert dunes sunset"), ("olive", "olive trees"), ("wilderness", "desert dunes"),
                # roteiros em português (vídeos bíblicos curtos)
                ("cachoeira", "waterfall nature"), ("mar ", "calm sea waves"), ("mar,", "calm sea waves"),
                ("mar.", "calm sea waves"), ("barco", "boat lake sunrise"), ("pesca", "boat lake sunrise"),
                ("tempestade", "storm clouds sea"), ("deserto", "desert dunes sunset"), ("montanha", "mountains clouds nature"),
                ("monte", "mountains clouds nature"), ("rio", "river forest"), ("lago", "calm lake mountains"),
                ("estrela", "starry night sky"), ("noite", "starry night sky"), ("lua", "moon night clouds"),
                ("sol", "sunrise nature"), ("manhã", "sunrise nature"), ("luz", "sun rays clouds"),
                ("céu", "clouds sky timelapse"), ("chuva", "rain on leaves"), ("campo", "wheat field sunset"),
                ("trigo", "wheat field sunset"), ("pão", "wheat field sunset"), ("flor", "flower field sunset"),
                ("árvore", "tree field sunset"), ("oliveira", "olive trees"), ("jardim", "garden flowers morning"),
                ("caminho", "path forest sunlight"), ("estrada", "country road sunset"), ("vento", "wind grass field"),
                ("fogo", "campfire night"), ("água", "water stream forest"), ("ovelha", "sheep meadow")]
PADROES_PAZ = ["sunrise nature", "clouds sky timelapse", "calm sea waves", "mountains clouds nature", "sun rays clouds",
               "forest sunlight", "calm lake mountains", "wheat field sunset"]


def _pexels_video(prompt: str, seg: float, destino: Path, usados: set) -> Path | None:
    """Vídeo REAL de paisagem em pé (Pexels: uso comercial grátis, sem atribuição obrigatória; precisa PEXELS_API_KEY)."""
    chave = os.getenv("PEXELS_API_KEY")
    if not chave:
        return None
    import requests
    p = prompt.lower()
    termo = next((q for k, q in PEXELS_TEMAS if k in p), "peaceful nature landscape")
    try:
        res = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": chave}, timeout=30,
                           params={"query": termo, "orientation": "portrait", "size": "medium", "per_page": 30}).json()
        videos = [v for v in res.get("videos", []) if v["id"] not in usados and v.get("duration", 0) >= seg]
        random.shuffle(videos)
        for v in videos:
            arqs = sorted([f for f in v["video_files"] if f.get("height") and f["height"] >= f.get("width", 0)
                           and 1280 <= f["height"] <= 2160], key=lambda f: abs(f["height"] - 1920))
            if not arqs:
                continue
            r = requests.get(arqs[0]["link"], timeout=120)
            if r.ok and len(r.content) > 100_000:
                destino.write_bytes(r.content)
                usados.add(v["id"])
                log("wan", f"short isca: vídeo real Pexels #{v['id']} ('{termo}', {v.get('duration')}s)")
                return destino
    except Exception as e:  # noqa: BLE001
        log("wan", f"short isca: Pexels falhou ({e})")
    return None


_PIXABAY_CACHE: dict = {}


def _clipe_vivo(video: Path) -> bool:
    """Confere 3 quadros: a paisagem precisa ter detalhe (contraste) e não pode ser escura demais."""
    try:
        from PIL import Image, ImageStat
        dur = _dur(video) or 6
        for k, t in enumerate((0.5, dur / 2, max(0.6, dur - 1))):
            q = video.with_name(f"{video.stem}_q{k}.jpg")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
                            "-vf", "scale=320:-1", str(q)], check=True)
            st = ImageStat.Stat(Image.open(q).convert("L"))
            if st.stddev[0] < 28 or st.mean[0] < 35:
                return False
        return True
    except Exception:  # noqa: BLE001
        return True


def _pixabay_video(prompt: str, seg: float, destino: Path, usados: set, horizontal: bool = False,
                   busca: str | None = None) -> Path | None:
    """Vídeo REAL de paisagem do Pixabay (licença de uso comercial grátis, sem atribuição; precisa PIXABAY_API_KEY).
    A maioria é deitada: prefere 4K/1080p para recortar o centro em 9:16 sem perder nitidez."""
    chave = os.getenv("PIXABAY_API_KEY")
    if not chave:
        return None
    import requests
    p = f" {prompt.lower()} "
    termo = busca or next((q for k, q in PEXELS_TEMAS if k in p), None) or random.choice(PADROES_PAZ)
    try:
        if termo not in _PIXABAY_CACHE:
            _PIXABAY_CACHE[termo] = requests.get("https://pixabay.com/api/videos/", timeout=30,
                                                 params={"key": chave, "q": termo, "video_type": "film", "per_page": 100,
                                                         "safesearch": "true"}).json()
        res = _PIXABAY_CACHE[termo]
        proibidas = ("people", "woman", "man", "girl", "boy", "person", "text", "city", "building", "town", "urban",
                     "street", "car", "traffic", "architecture", "house", "castle", "church", "tower", "bridge",
                     "skyline", "downtown", "road", "highway", "village", "people", "crowd", "logo", "animation", "3d",
                     "skyscraper", "dubai", "metropolis", "emirates", "uae", "abu dhabi", "hotel", "resort", "construction",
                     # cenas internas (o "homem na cadeira" olhando a janela): nada a ver com os dois canais
                     "window", "chair", "desk", "lamp", "indoor", "indoors", "table", "armchair", "sitting", "office",
                     "computer", "laptop", "television", "tv", "interior", "room", "bed", "bedroom", "kitchen",
                     # 2026-11-29 (melhoria contínua): trator no 1º quadro do TikTok "perfume de alabastro" ('wheat field')
                     "tractor", "harvester", "combine", "truck", "vehicle", "jeep", "machine", "machinery", "motorcycle",
                     "bicycle", "airplane", "aircraft", "railway", "wind turbine", "windmill", "power line", "pylon",
                     # 2026-12-17 (Revisor, #526): surfista sem camisa com prancha no Short isca "não consegue dormir"
                     "surf", "surfer", "surfing", "surfboard", "swim", "swimmer", "bikini", "tourist", "hiker",
                     "silhouette", "child", "family", "couple", "kite", "sport", "beach volleyball",
                     # 2026-12-21 (Revisor, #557): rastro de navio na cena "profundezas" da oração
                     "ship", "cruise", "ferry", "yacht", "vessel", "wake",
                     # 2026-12-31 (Revisor, #605/#604): veleiros de marina atrás do cisne no Short isca do Salmo 147
                     # e um gato no meio da floresta na oração: barco/porto e bicho doméstico não entram
                     "boat", "boats", "sailboat", "sailboats", "sailing", "sail", "marina", "harbor", "harbour", "port",
                     "pier", "dock", "jetty", "lighthouse", "cat", "kitten", "dog", "puppy", "pet")
        natureza = ("nature", "landscape", "water", "sea", "ocean", "forest", "tree", "mountain", "lake", "river",
                    "waterfall", "sky", "cloud", "sunset", "sunrise", "beach", "wave", "field", "flower", "grass",
                    "star", "night", "moon", "desert", "meadow", "hill", "rain", "valley", "aurora", "fog", "mist")
        if busca:  # estudo bíblico: busca livre (vela, pergaminho, ruínas...), mas nunca pessoas, texto ou cidade moderna
            proibidas = ("people", "woman", "man", "girl", "boy", "person", "text", "city", "urban", "street", "car",
                         "traffic", "skyline", "downtown", "highway", "crowd", "logo", "animation", "3d", "business",
                         "face", "portrait", "selfie", "computer", "phone", "office", "skyscraper", "dubai",
                         "metropolis", "building", "hotel", "construction", "hand", "hands", "finger", "scientist",
                         "researcher", "doctor", "student", "reading", "tourist", "hiker", "walking", "vehicle", "jeep",
                         "truck", "laundry", "clothesline", "vinyl", "record", "music", "volcano", "lava", "eruption",
                         "horse", "farrier", "worker", "child", "family", "couple", "surf", "surfer", "surfing",
                         "surfboard", "swim", "swimmer", "bikini", "silhouette", "sport",
                         # nada feito pelo homem moderno num documentário de outras épocas
                         "umbrella", "living room", "interior", "sofa", "couch", "furniture", "pillow", "cushion",
                         "home", "house", "apartment", "room", "shop", "store", "records", "torii", "shrine", "temple",
                         "japan", "cow", "cows", "cattle", "dairy", "tulip", "tulips", "farm", "farmland", "agriculture",
                         "road", "bridge", "tractor", "fence", "railway", "train", "boat", "ship", "lighthouse", "pier",
                         "plane", "airplane", "drone shot of city", "christmas", "decoration", "toy", "plastic",
                         "window", "chair", "desk", "lamp", "indoor", "indoors", "table", "armchair", "sitting",
                         "laptop", "television", "tv", "bed", "bedroom", "kitchen")
        hits = [h for h in res.get("hits", []) if h["id"] not in usados and h.get("duration", 0) >= seg
                and not any(x in h.get("tags", "").lower().split(", ") or f" {x}" in f" {h.get('tags', '').lower()}"
                            for x in proibidas)
                and (busca or any(x in h.get("tags", "").lower() for x in natureza))]
        if busca and hits:  # só clipes cujas etiquetas falam do que a cena pede; os mais aderentes primeiro
            pal = [w for w in busca.lower().split() if len(w) > 2]
            def _ader(h):
                tg = h.get("tags", "").lower()
                return sum(w.rstrip("s") in tg for w in pal) / max(len(pal), 1)
            # 17/12 (Revisor, #528): "great white shark" trazia o pássaro chapim (great tit): só "great" e "white"
            # batiam. Agora o substantivo da busca (palavra que não é adjetivo genérico) tem de estar nas etiquetas.
            _adj = {"great", "white", "big", "large", "small", "old", "ancient", "deep", "dark", "blue", "red", "green",
                    "golden", "calm", "wild", "beautiful", "swimming", "underwater", "ocean", "sea", "close", "slow"}
            nucleo = [w for w in pal if w not in _adj]
            hits = sorted([h for h in hits if _ader(h) >= 0.5
                           and (not nucleo or any(w.rstrip("s") in h.get("tags", "").lower() for w in nucleo))],
                          key=lambda h: -_ader(h))
        if busca and not hits:  # nada bom para a busca: volta para paisagem de paz
            if os.getenv("SEM_PAISAGEM_RESERVA"):  # documentário: melhor imagem de IA/museu do que paisagem aleatória
                log("wan", f"Pixabay sem clipe para '{busca}' — cena vai para imagem gerada")
                return None
            log("wan", f"Pixabay sem clipe para '{busca}', usando paisagem")
            return _pixabay_video(prompt, seg, destino, usados, horizontal)
        random.shuffle(hits)
        for h in hits:
            ordem = ("medium", "large") if horizontal else ("large", "medium")  # deitado: 1080p basta; em pé: recorta do 4K
            opcoes = [h["videos"][k] for k in ordem if h["videos"].get(k, {}).get("url")]
            opcoes = [o for o in opcoes if max(o.get("height", 0), o.get("width", 0)) >= 1920
                      and (not horizontal or o.get("width", 0) > o.get("height", 0))]
            if not opcoes:
                continue
            r = requests.get(opcoes[0]["url"], timeout=180)
            if r.ok and len(r.content) > 200_000:
                destino.write_bytes(r.content)
                if not _clipe_vivo(destino):  # tela lisa/escura (névoa, fundo de cor): não serve de paisagem
                    usados.add(h["id"])
                    log("wan", f"Pixabay #{h['id']}: imagem sem detalhe, descartado")
                    continue
                usados.add(h["id"])
                log("wan", f"vídeo real Pixabay #{h['id']} ('{termo}', {h.get('duration')}s)")
                return destino
    except Exception as e:  # noqa: BLE001
        log("wan", f"short isca: Pixabay falhou ({e})")
    return None


def _short_isca(r, canal, imgs, tempos, palavras, mp3, pasta, cfg=None, sufixo="") -> None:
    """Short vertical de 8–20 s com o trecho mais forte da oração longa (mesma voz, mesmas ilustrações),
    para ser ligado à oração pelo "Vídeo relacionado" do YouTube: o Short traz gente, a oração gera as horas."""
    from estudio.produzir import abrir_issue, montar_texto_post
    from estudio.agentes import montador
    from estudio.agentes.montador_hf import _preparar_musica
    cfg = cfg or r["short_isca"]
    loop = bool(cfg.get("loop"))  # Reel de ~15 s que "dá a volta" (Facebook, 25/11): sem respiro e sem convite no fim
    cauda_s = 0.0 if loop else 1.2
    cenas = [int(c) for c in cfg["cenas"]]
    a, b = min(cenas), max(cenas)
    ini, fim = sum(tempos[:a]), sum(tempos[:b + 1])
    if cfg.get("trecho") and palavras:  # recorta só a frase pedida dentro dessas cenas
        alvo = [_norm(w) for w in cfg["trecho"].split() if _norm(w)]
        jan = [p for p in palavras if ini - 0.3 <= p["ini"] < fim + 0.3]
        ws = [_norm(p["texto"]) for p in jan]
        for k in range(len(ws) - len(alvo) + 1):
            if ws[k:k + len(alvo)] == alvo:
                ini, fim = jan[k]["ini"] - 0.15, jan[k + len(alvo) - 1]["fim"] + 0.1
                break
        else:
            log("wan", "short isca: trecho não encontrado na fala; usando as cenas inteiras")
    ini = max(0.0, ini)
    dur = fim - ini + cauda_s  # respiro no fim (ajuda o vídeo a "dar a volta")
    out = pasta / f"isca_{pasta.name}{sufixo}"
    out.mkdir(exist_ok=True)
    W2, H2 = 1080, 1920
    # imagem VERTICAL de tela cheia (9:16): gera uma versão em pé de cada cena; se falhar, recorta o centro da horizontal
    def _vertical(i):
        c = r["cenas"][i]
        estilo = r.get("estilo_imagem", "").replace("horizontal 16:9 widescreen", "vertical 9:16 portrait")
        # 19/12 (Revisor, #548): "visto de baixo" na vertical virou um pinguim; o roteiro pode dar um prompt só para o Short
        pv = (cfg.get("prompts") or {}).get(str(i)) or c["prompt_imagem"]
        cena_v = {"prompt_imagem": f"{r.get('prefixo_imagem', '')} {pv}. {estilo}, vertical 9:16",
                  "largura": 768, "altura": 1344, "trecho": c.get("trecho", "")}
        dest = out / f"vert_{i}.png"
        try:
            if visual.gerar_uma({**canal, "estilo_visual": estilo}, cena_v, dest, 4242 + i):
                return dest
        except Exception as e:  # noqa: BLE001
            log("wan", f"short isca: imagem vertical da cena {i + 1} falhou ({e})")
        return None
    partes, t, usados_px = [], ini, set()
    for i in range(a, b + 1):
        seg = min(sum(tempos[:i + 1]), fim) - max(sum(tempos[:i]), ini)
        if i == b:
            seg += cauda_s
        if seg <= 0.2:
            continue
        n, pt = int(seg * 30) + 1, out / f"p{i}.mp4"
        # 2026-11-30 (melhoria contínua): o Short do "E se…?" (desenho 2D) saiu com praia/nuvens reais do Pixabay.
        # Vídeo sem banco (fundo "imagens"), desenho, documentário ou cena de reconstituição: só as imagens próprias.
        # Documentário: só a cena com "busca_video" (paisagem pura, mesma regra do vídeo longo).
        c_i = r["cenas"][i]
        sem_banco = (r.get("fundo_video") == "imagens" or canal.get("desenho") or c_i.get("reconstituicao")
                     or c_i.get("sem_banco") or c_i.get("acervo") or (r.get("tipo") == "documentario" and not c_i.get("busca_video"))
                     or (not c_i.get("busca_video") and _LUGAR_CONSTRUIDO.search(c_i["prompt_imagem"])))
        clipe = None if sem_banco else (
            _pexels_video(c_i["prompt_imagem"], seg, out / f"pexels_{i}.mp4", usados_px)
            or _pixabay_video(c_i["prompt_imagem"], seg, out / f"pixabay_{i}.mp4", usados_px,
                              busca=c_i.get("busca_video")))
        if clipe:  # vídeo real de paisagem: tela cheia 9:16, sem o áudio original
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clipe), "-an", "-vf",
                            f"scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},fps=30,format=yuv420p",
                            "-t", f"{seg:.3f}", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", str(pt)], check=True)
            partes.append(pt)
            continue
        # 2026-12-31 (Revisor, #609): no Short isca do Estegossauro a imagem vertical nova (que não passa pela
        # checagem de imagem do longo) virou um bicho de uma placa só e um "tricerátops" cinza — enquanto as
        # cenas horizontais do Wan, já checadas, estavam certas. Animal/reconstituição (Antes de Nós) ou
        # "recortar_horizontal" no roteiro: usa o recorte da horizontal aprovada e só gera vertical se ela faltar.
        if imgs[i] and (cfg.get("recortar_horizontal") or r.get("canal") == "antes_de_nos"
                        or c_i.get("reconstituicao")):
            vert = None
        else:
            vert = _vertical(i) or (None if imgs[i] else _vertical(i))  # sem imagem horizontal: tenta de novo
        fonte = vert or imgs[i]
        if fonte is None:
            raise RuntimeError(f"short isca: nenhuma imagem para a cena {i + 1}")
        base_f = (f"scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},scale=1188:2112,"
                  f"zoompan=z='min(1+0.0008*on,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W2}x{H2}:fps=30,"
                  "format=yuv420p")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(fonte),
                        "-vf", base_f, "-t", f"{seg:.3f}", "-c:v", "libx264", "-crf", "19", "-preset", "veryfast",
                        "-r", "30", str(pt)], check=True)
        log("wan", f"short isca: cena {i + 1} {'vertical gerada' if vert else 'recortada da horizontal'}")
        partes.append(pt)
    lista = out / "lista.txt"
    lista.write_text("".join(f"file '{x.resolve()}'\n" for x in partes))
    base = out / "base.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                    "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(base)], check=True)
    # legenda palavra a palavra (mesma identidade dos curtos) + título no topo + convite no fim
    ass = out / "legendas.ass"
    pal = [{**p, "ini": p["ini"] - ini, "fim": p["fim"] - ini} for p in palavras if ini - 0.05 <= p["ini"] < fim]
    log("wan", f"short isca: {len(pal)} palavras na legenda ({ini:.1f}–{fim:.1f}s; total de palavras {len(palavras)})")
    montador.gerar_legendas(pal, ass)
    extra = ("Style: Topo,DejaVu Serif,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,8,70,70,330,1\n"
             "Style: Cta,Montserrat,46,&H007AD2FF,&H007AD2FF,&H00000000,&H96000000,-1,0,0,0,100,100,1,0,3,14,0,2,90,90,250,1\n"
             f"{ESTILO_ASSINATURA}\n")
    tx = ass.read_text().replace("\n[Events]", extra + "\n[Events]", 1)
    tx += f"Dialogue: 1,{_ts(0)},{_ts(dur)},Topo,,0,0,0,,{cfg.get('texto_topo', r['titulo']).upper()}\n"
    tx += f"Dialogue: 2,{_ts(0)},{_ts(dur)},Sig,,0,0,0,,{canal['nome'].upper()}\n"
    if not loop:
        # 10/12 (Revisor): a isca do estudo de Filemom (#455) dizia "ORAÇÃO COMPLETA" — o longo era um estudo
        cta_padrao = {"estudo": "▶ ESTUDO COMPLETO NO VÍDEO ABAIXO", "documentario": "▶ VÍDEO COMPLETO ABAIXO",
                      "historia": "▶ HISTÓRIA COMPLETA NO VÍDEO ABAIXO"}.get(r.get("tipo"))
        tx += f"Dialogue: 3,{_ts(max(0, dur - 3.5))},{_ts(dur)},Cta,,0,0,0,,{cfg.get('cta') or cta_padrao or canal.get('cta_isca', '▶ ORAÇÃO COMPLETA NO VÍDEO ABAIXO')}\n"
    ass.write_text(tx, encoding="utf-8")
    musica = out / "musica.mp3"
    tem_musica = _preparar_musica(canal, musica, dur)
    vol = r.get("volume_musica", 0.12)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(mp3)]
    fade = 0.15 if loop else 0.6
    aud = f"[1:a]aresample=48000,apad,afade=t=out:st={max(0, dur - fade):.2f}:d={fade}[voz]"
    if tem_musica:
        cmd += ["-i", str(musica)]
        aud += (f";[2:a]aresample=48000,volume={vol},afade=t=in:d=0.5,afade=t=out:st={max(0, dur - 1):.2f}:d=1[mus]"
                ";[voz][mus]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        aud += ";[voz]anull[a]"
    video = out / "video.mp4"
    cmd += ["-filter_complex", f"[0:v]subtitles={ass}:fontsdir={Path('assets/fontes').resolve()}[v];{aud}",
            "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(video)]
    subprocess.run(cmd, check=True)
    montador.normalizar_volume(video)
    titulo = cfg.get("titulo") or cfg.get("texto_topo", r["titulo"]).capitalize()
    tags = cfg.get("hashtags") or r.get("hashtags", [])[:3]
    biblico = r.get("canal", "biblico") == "biblico"
    titulo_yt = titulo if (not biblico or "🙏" in titulo) else f"{titulo} 🙏"
    rot = {"titulo": f"{'Loop' if loop else 'Short isca'} · {titulo}", "titulo_youtube": f"{titulo_yt} #shorts"[:100],
           "narracao": " ".join(p["texto"] for p in pal),
           "legenda": cfg.get("legenda") or canal.get("legenda_isca", "").format(titulo=titulo) or
                      (f"{titulo}. O {'estudo' if r.get('tipo') == 'estudo' else 'vídeo'} completo está no vídeo relacionado. "
                       "Escreva Amém e inscreva-se no canal." if r.get("tipo") in ("estudo", "documentario", "historia") else
                       # 20/12: o molde fixo, repetido em 21 iscas, ajudou o YouTube a ler o canal como repetitivo
                       # (queda de 15/12). A segunda frase agora varia pelo título; o roteirista pode mandar "legenda" própria.
                       f"{titulo}. " + [
                           "A oração completa está no vídeo relacionado. Deixe seu Amém aqui.",
                           "Ore comigo a oração inteira no vídeo relacionado e escreva seu pedido nos comentários.",
                           "Esta palavra é para você hoje. A oração completa está logo abaixo, no vídeo relacionado.",
                           "Se isso falou com você, escreva Amém. A oração inteira está no vídeo relacionado.",
                           "Guarde este versículo no coração. A oração completa para a noite está no vídeo relacionado.",
                       ][sum(map(ord, titulo)) % 5]),
           "hashtags": tags, "fontes": r.get("fontes", []),
           "plataformas": cfg.get("plataformas") or (["facebook"] if loop else ["youtube"])}
    (out / "roteiro.json").write_text(json.dumps(rot, ensure_ascii=False, indent=2), encoding="utf-8")
    texto = montar_texto_post(canal, rot)
    (out / "post.txt").write_text(texto, encoding="utf-8")
    d = _dur(video)
    wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout.strip()
    log("wan", f"short isca montado: {d:.1f}s, {wh}")
    if wh != f"{W2},{H2}":
        raise RuntimeError(f"short isca saiu {wh}, esperado {W2}x{H2}")
    momentos = [pal[int(len(pal) * f)]["ini"] + 0.1 for f in (0.2, 0.5, 0.8)] if pal else [1.5, d / 2, d - 1.5]
    for k, tq in enumerate(momentos):  # prévias para revisão (vão para a branch previas), com legenda na tela
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{tq:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=540:-1", str(pasta / f"previa_isca_{k}.jpg")], check=False)
    no_tg = publicador.telegram_video(video, f"🎯 [{'Loop 15 s' if loop else 'Short isca'}] {titulo} · {d:.0f}s", texto)
    aviso = (f"Depois de publicar, no YouTube Studio: Editar este Short → Vídeo relacionado → escolha a oração "
             f"\"{r.get('titulo_youtube', r['titulo'])}\". É isso que leva quem assistiu o Short para as horas.")
    link = abrir_issue({**canal, "estilo_nome": "short isca da oração"}, rot, texto, out, d, [aviso],
                       r.get("referencia", r["titulo"]), no_tg)
    if no_tg and link:
        publicador.telegram_mensagem(f"🎯 Short isca da oração (publique DEPOIS da oração e ligue o vídeo relacionado): {link}")


def _narrar_dialogo(r, canal_voz, pasta, narrador):
    """Novela com falas: cada cena tem "personagem" (padrão Narrador). Narrador = voz Gemini do canal (todas as
    falas dele num único pedido, recortadas por cena — gasta 1 da cota diária); personagens = vozes Edge
    (grátis, sem limite) com tom/ritmo próprios, definidas em r["vozes"]. Devolve mp3, palavras, dur, tempos."""
    import asyncio
    vozes = r.get("vozes", {})
    cenas = r["cenas"]
    quem = [c.get("personagem") or "Narrador" for c in cenas]
    seg = {}  # índice da cena -> (mp3, palavras relativas, duração)
    narr = [i for i, q in enumerate(quem) if q.lower() == "narrador"]
    if narr:
        txt = " ".join(cenas[i]["trecho"] for i in narr)
        sub = pasta / "voz_narrador"
        sub.mkdir(exist_ok=True)
        try:
            if not (canal_voz.get("tts") == "gemini" and canal_voz.get("gemini_tts")):
                raise RuntimeError("sem Gemini")
            from estudio.agentes import narrador_gemini
            cache = Path(os.getenv("VOZ_CACHE", Path.home() / ".cache" / "estudio-voz"))
            chave = hashlib.sha1(json.dumps([canal_voz.get("gemini_tts"), "dialogo", txt], ensure_ascii=False,
                                            sort_keys=True).encode()).hexdigest()
            if (cache / f"{chave}.mp3").exists():
                mp3n = sub / "voz.mp3"
                shutil.copy(cache / f"{chave}.mp3", mp3n)
                paln, durn = json.loads((cache / f"{chave}.json").read_text())
            else:
                cfg = {**canal_voz, "gemini_tts": {**canal_voz["gemini_tts"], "duracao_max": 999}}
                mp3n, paln, durn = narrador_gemini.narrar(cfg, txt, sub, narrador.duracao)
                cache.mkdir(parents=True, exist_ok=True)
                shutil.copy(mp3n, cache / f"{chave}.mp3")
                (cache / f"{chave}.json").write_text(json.dumps([paln, durn]))
            # recorta a fala do narrador cena a cena pelo tempo das palavras
            cont = [len(cenas[i]["trecho"].split()) for i in narr]
            tot, n, acum, cortes = sum(cont), len(paln), 0, [0.0]
            for c in cont[:-1]:
                acum += c
                k = min(n - 1, round(acum / tot * n))
                cortes.append(max(0.0, paln[k]["ini"] - 0.08))
            cortes.append(durn)
            for j, i in enumerate(narr):
                a, b = cortes[j], cortes[j + 1]
                out = sub / f"n{i:02d}.mp3"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3n), "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                                "-c:a", "libmp3lame", "-q:a", "2", str(out)], check=True)
                pw = [{**p, "ini": p["ini"] - a, "fim": p["fim"] - a} for p in paln if a <= p["ini"] < b]
                seg[i] = (out, pw, narrador.duracao(out))
            log("wan", f"narrador: voz Gemini ({len(narr)} falas num só pedido)")
        except Exception as e:  # noqa: BLE001 — sem cota: narrador no Edge, voz grave e pausada
            log("wan", f"narrador sem Gemini ({e}); usando Edge")
            vozes = {**vozes, "Narrador": vozes.get("Narrador_reserva",
                                                     {"voz": "pt-BR-AntonioNeural", "tom": "-10Hz", "ritmo": "-8%"})}
    for i, q in enumerate(quem):
        if i in seg:
            continue
        v = vozes.get(q) or vozes.get(q.split(" (")[0]) or {"voz": "pt-BR-AntonioNeural"}
        out = pasta / f"fala_{i:02d}.mp3"
        pw = asyncio.run(narrador._sintetizar(cenas[i]["trecho"], v["voz"], v.get("ritmo", "+0%"), out, v.get("tom", "+0Hz")))
        seg[i] = (out, pw, narrador.duracao(out))
    # junta tudo com uma pausa curta entre as falas (mais longa quando muda de quem fala)
    lista, palavras, tempos, t = [], [], [], 0.0
    sil = pasta / "pausa.mp3"
    for i in range(len(cenas)):
        mp3i, pw, d = seg[i]
        pausa = 0.45 if i + 1 < len(cenas) and quem[i + 1] != quem[i] else 0.25
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
                        "-t", f"{pausa:.2f}", "-c:a", "libmp3lame", "-q:a", "2", str(sil.with_name(f"pausa_{i}.mp3"))], check=True)
        lista += [mp3i, sil.with_name(f"pausa_{i}.mp3")]
        palavras += [{**p, "ini": p["ini"] + t, "fim": p["fim"] + t} for p in pw]
        tempos.append(d + pausa)
        t += d + pausa
    lst = pasta / "dialogo_lista.txt"
    lst.write_text("".join(f"file '{x.resolve()}'\n" for x in lista))
    mp3 = pasta / "narracao.mp3"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-q:a", "2", str(mp3)], check=True)
    log("wan", f"diálogo montado: {len(cenas)} falas, {t:.1f}s, vozes: {', '.join(sorted(set(quem)))}")
    return mp3, palavras, narrador.duracao(mp3), tempos


CAPA_PADRAO = ("photorealistic emotional portrait of a Brazilian {quem} with eyes closed, praying with hands clasped near the face, "
               "a single tear, soft warm rim light, placed on the RIGHT third of the frame, face and hands sharp; the LEFT two "
               "thirds are an empty soft {ceu} sky with gentle bokeh, cinematic, shallow depth of field, 16:9, no text")


def _imagem_capa(r, canal, pasta):
    """Foto emocional para a miniatura (pessoa orando à direita, céu limpo à esquerda para o texto). Gerada logo no
    início para pegar a cota do Cloudflare antes das cenas. Pessoa genérica gerada por IA; revisão contra deformidades."""
    cauda = float(r.get("cauda_musical_min", 0) or 0) or r.get("tipo") == "oracao"
    prompt = r.get("capa_prompt") or CAPA_PADRAO.format(
        quem=random.choice(["woman in her thirties", "man in his forties", "woman in her fifties"]),
        ceu="deep blue night sky with stars and moonlight" if cauda else "golden sunrise")
    cena = {"prompt_imagem": prompt, "largura": 1344, "altura": 768, "trecho": "miniatura de oração"}
    if r.get("capa_prompt") and canal.get("desenho"):  # E se…?: capa no mesmo desenho do vídeo
        canal_c = {**canal, "estilo_visual": r.get("estilo_imagem", ""), "desenho": True,
                   "regra_visual_pessoas": canal.get("regra_desenho", "") + " Capa: personagem grande e expressivo, cena clara, sem texto.",
                   "epoca_imagem": r.get("epoca_imagem", "")}
        cena["prompt_imagem"] = f"{r['capa_prompt']}. {r.get('estilo_imagem', '')}"
        cena["trecho"] = f"miniatura (capa) do vídeo: {r.get('titulo', '')}"
    elif r.get("capa_prompt") and (r.get("tipo") == "documentario" or "no people" in r["capa_prompt"].lower()):
        # documentário (29/11): a capa mostra o tema do título (dinossauro, pirâmide…). Antes a revisão usava a regra da
        # oração ("uma pessoa de hoje"), reprovava o dinossauro e a capa caía numa cena qualquer (um peixe).
        canal_c = {**canal, "estilo_visual": "photorealistic cinematic image", "documentario": r.get("tipo") == "documentario",
                   "regra_visual_pessoas": "no people, no modern objects, no text, no letters, no watermark",
                   "epoca_imagem": r.get("epoca_imagem", "")}
        cena["trecho"] = f"miniatura (capa) do vídeo: {r.get('titulo', '')} — sem pessoas, mostra o tema do título"
    else:
        canal_c = {**canal, "estilo_visual": "photorealistic cinematic photography", "moderno": True,
                   "regra_visual_pessoas": "one person, natural face and hands, no deformities, no text"}
        # 02/12: idade/pose diferentes do pedido não são defeito (o revisor reprovava "parece 20 anos, não 40")
        cena["trecho"] = ("miniatura de oração — reprove só deformidade, texto/letras, algo assustador ou impróprio; "
                          "idade aparente, pose das mãos e roupa diferentes do pedido NÃO são motivo para reprovar")
    chave = os.getenv("GEMINI_API_KEY")
    # capa sem o LoRA do canal (ele "escreve" o nome do canal na imagem); volta no fim para as cenas
    lora = {k: os.environ.pop(k) for k in ("MODELSCOPE_LORA", "MODELSCOPE_GATILHO") if k in os.environ}
    try:
        return _capa_tentativas(r, canal_c, cena, pasta, chave)
    finally:
        os.environ.update(lora)


def _capa_tentativas(r, canal_c, cena, pasta, chave):
    reserva = None
    for tent in range(3):
        bruta = pasta / f"capa_t{tent}.png"
        # capa (dos dois canais): ModelScope primeiro — é a imagem que mais pesa no clique; Cloudflare de reserva
        if not (visual._modelscope(cena=cena, destino=bruta, usados=set(), canal=canal_c, seed=777 + tent)
                or visual.gerar_uma(canal_c, cena, bruta, 777 + tent)):
            continue
        jpg = pasta / f"capa_t{tent}.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(bruta), "-q:v", "2", str(jpg)], check=True)
        try:
            from estudio.agentes.revisor_visual import _avaliar
            res = _avaliar(chave, canal_c, cena, jpg, rigoroso=True) if chave else {"ok": True}
        except Exception as e:  # noqa: BLE001
            res = {"ok": True, "motivo": f"revisão indisponível ({e})"}
        log("wan", f"foto da miniatura t{tent}: {'ok' if res.get('ok') else 'reprovada'} {res.get('motivo', '')[:150]}")
        if res.get("ok"):
            return jpg
        # 02/12: a oração de Lucas 4 perdeu a capa porque o revisor reprovou "aparenta 20 anos, não 40" e "mãos no
        # rosto" — detalhes que não estragam a capa; caiu num quadro borrado de cena. Reprovação só por idade/pose/
        # roupa fica como reserva (melhor que uma cena qualquer); deformidade, texto ou algo moderno nunca.
        motivo = (res.get("motivo") or "").lower()
        # 01/01 (melhoria contínua): doc. 19 saiu com capa de estegossauro com cabeça de hadrossauro — as 3 tentativas
        # reprovadas por ANATOMIA ("mistura", "característica anatômica") viraram "defeito leve". No documentário o
        # bicho errado é grave: sem reserva, a capa vem da `cena_capa` (cena 0 = o bicho, já aprovado na revisão).
        grave = GRAVE_CAPA + (GRAVE_ANATOMIA if canal_c.get("documentario") else ())
        if reserva is None and not any(k in motivo for k in grave):
            reserva = jpg
    if reserva is not None:
        log("wan", f"foto da miniatura: usando a reserva {reserva.name} (defeito leve, sem deformidade/texto)")
    return reserva


MUSEU_EPOCA = ("today, inside a quiet natural history museum: the real fossil or ancient artifact is the only subject, "
               "on a plain dark display base, soft gallery spotlight, dim background; a museum setting is expected here")

# 07/12 (melhoria contínua): doc. ep.9 dos dinossauros saiu com 9 cenas repetidas. Cena de fóssil/museu/gravura SEM a
# marca `acervo` (e bicho de hoje: dragão-de-komodo, pombo, aves) recebia a época "Terra Mesozoica, natureza intocada"
# e o modo "bicho sozinho na natureza": o gerador punha esqueleto de museu no mato e o revisor reprovava tudo.
_CENA_FOSSIL = re.compile(r"\b(museum|fossil(?:ized|s)?|skeletons?|skulls?|specimens?|display|exhibit|sculpture|statue|"
                          r"engraving|vintage illustration|drawing)\b", re.I)
_BICHO_DE_HOJE = re.compile(r"\b(komodo|lizards?|iguanas?|crocodiles?|alligators?|birds?|doves?|pigeons?|hawks?|"
                            r"sparrows?|chickens?|ostrich(?:es)?|emus?|parrots?|eagles?|owls?|herons?|geese|goose|"
                            r"ducks?|giraffes?|elephants?|whales?|rhinos?|rhinoceros(?:es)?|hippos?|hippopotamus|"
                            r"horses?|cows?|cattle|lions?|bears?|deer|snails?|dolphins?|sharks?)\b", re.I)
_BICHO_EXTINTO = re.compile(r"saur|raptor|archaeopteryx|dinosaur|mesozoic|cretaceous|jurassic|triassic|mammoth", re.I)
# 18/12 (Revisor, #537): esta época dizia "skeleton, skull" e TODA cena de fóssil ganhava um crânio humano ao lado da
# garra/osso pedido (e o bloco de gesso também). A época não nomeia osso nenhum: quem diz qual é o fóssil é o prompt.
FOSSIL_EPOCA = ("today: the single object described above is the only subject, in rock at a "
                "dig site, on a plain table or on a dark museum display base; a museum or lab setting is expected here")
HOJE_EPOCA = "today, a living modern animal in its natural habitat, untouched nature, no buildings"


def _epoca_sem_museu(epoca: str) -> str:
    """Tira da época geral os trechos de museu/esqueleto (o gerador os desenhava no meio da natureza)."""
    partes = re.split(r"([;,])", epoca or "")
    fica = [p for p in partes[0::2] if not re.search(r"museum|skeleton", p, re.I)]
    return ", ".join(x.strip() for x in fica if x.strip())


def _separar_epocas(cenas_img: list, r: dict) -> int:
    """Antes de Nós: dá a cada cena de fóssil/museu ou de bicho atual a época certa. Devolve quantas mudou."""
    if r.get("canal") != "antes_de_nos":
        return 0
    n = 0
    for c in cenas_img:
        if c.get("museu") or c.get("epoca_imagem"):
            continue
        # 16/12: "massive deep skull" (anatomia do bicho vivo) e "no museum display base" (negação) faziam o doc. ep.12
        # do T. rex mandar 41 cenas de bicho VIVO para a época de museu → pedestal e placa ao lado do dinossauro.
        p = _NEGACAO_OBRA.sub("", c.get("prompt_imagem", ""))
        p = re.sub(r"\b(?:no|not|never|without)\s+[^,.;]*", "", p, flags=re.I)
        achados = {m.lower().rstrip("s") for m in _CENA_FOSSIL.findall(p)}
        vivo = re.search(r"\b(alive|living|walking|running|hunting|roaring|chasing|stalking|striding|charging|"
                         r"filling the frame|leaning|swimming|flying|eating|drinking|feathers?|scaly|skin|eyes?)\b", p, re.I)
        if achados and not (achados <= {"skull"} and vivo):
            c["epoca_imagem"], c["museu"] = FOSSIL_EPOCA, True
            c["vazia"] = True  # sem isso o plano aberto pedia "figuras minúsculas ao longe" (gente no museu)
        # 23/12 (melhoria contínua, doc. 16): cena de comparação com bicho atual ("giraffe walking savanna") ganha do
        # montar_documentario o sufixo "Cretaceous"; vídeo do banco reprovado → girafa, elefante e baleia-azul no meio
        # de dinossauros, no ar. Com busca_video, quem diz se o bicho é de hoje é a busca, não o prompt montado.
        elif (_BICHO_DE_HOJE.search(c["busca_video"]) and not _BICHO_EXTINTO.search(c["busca_video"])) if c.get("busca_video") \
                else (_BICHO_DE_HOJE.search(p) and not _BICHO_EXTINTO.search(p)):
            c["epoca_imagem"] = HOJE_EPOCA
        elif re.search(r"museum|skeleton", r.get("epoca_imagem", ""), re.I):
            c["epoca_imagem"] = _epoca_sem_museu(r["epoca_imagem"])
            continue
        else:
            continue
        n += 1
    return n


GRAVE_ANATOMIA = ("anatom", "híbrid", "hibrid", "mistur", "combinad", "outro animal", "outros dinossauros",
                  "animal errado", "espécie errada", "cabeças", "chifre")
GRAVE_CAPA = ("deform", "distor", "borrad", "texto", "letra", "escrit", "letreiro", "logo", "dedo", "membro",
              "moderno", "moderna", "celular", "rosto de jesus", "duplic", "extra", "nud", "assustador", "sangue")


def main():
    from estudio.agentes import montador, narrador
    from estudio.agentes.montador_hf import _preparar_musica
    from estudio.produzir import abrir_issue, montar_texto_post

    caminho = Path(sys.argv[1])
    r = json.loads(caminho.read_text(encoding="utf-8"))
    canal = carregar_canal(r.get("canal", "biblico"))
    if canal.get("lora_modelscope"):  # estilo próprio do canal treinado no Civision (25/11)
        os.environ.setdefault("MODELSCOPE_LORA", canal["lora_modelscope"])
        os.environ.setdefault("MODELSCOPE_GATILHO", canal.get("lora_gatilho", ""))
    canal_img = {**canal, "estilo_visual": r.get("estilo_imagem", ESTILO), "regra_visual_pessoas": REGRA,
                 "epoca_imagem": r.get("epoca_imagem", "")}
    if r.get("moderno"):  # novela cristã de hoje: rostos permitidos, personagens fixos, ambiente moderno
        canal_img.update({"moderno": True, "regra_visual_pessoas": r.get("personagens_regra", "")})
    if r.get("tipo") == "documentario":
        os.environ["SEM_PAISAGEM_RESERVA"] = "1"
        canal_img["documentario"] = True
    if canal.get("desenho"):  # canal "E se…?" (30/11): explicativo em desenho 2D — revisão de desenho, mundo de hoje permitido
        os.environ["DESENHO_ANIMADO"] = "1"
        canal_img.update({"documentario": False, "desenho": True,
                          "regra_visual_pessoas": canal.get("regra_desenho", "")})
    if r.get("tipo") == "documentario" and r.get("fonte_imagem") in ("kaggle", "modal", "modelscope"):
        # Antes de Nós (Eric autorizou em 18/11): imagens paradas de reconstituição no Kaggle, sem animação Wan;
        # Pixabay só para paisagens puras e museus para as peças
        for c in r["cenas"]:
            c["animar"] = False
    elif r.get("tipo") != "novela" and not os.getenv("USAR_KAGGLE"):
        # desde 16/11 (decisão do Eric): o Kaggle fica só para a novela; os demais vídeos usam paisagens REAIS
        # (Pixabay) com imagens geradas fora do Kaggle apenas como reserva
        if (not r.get("fundo_video") and r.get("canal", "biblico") == "biblico"
                and r.get("tipo") in (None, "", "salmo", "historia")):
            # Revisor 10/12: história bíblica/salmo narrado com paisagem do Pixabay = reprovado (18 vídeos com mar,
            # floresta, neve e céu no lugar da cena). Padrão agora é imagem própria; oração continua com paisagem.
            r["fundo_video"] = "imagens"
        if r.get("fundo_video") != "imagens":  # "imagens" = só imagens próprias (estilo do canal), sem banco de vídeos (teste 26/11)
            r["fundo_video"] = "pixabay"
        if r.get("fonte_imagem", "kaggle") == "kaggle":  # orações/Shorts: Cloudflare (ModelScope gasta Magicubes)
            r["fonte_imagem"] = "cloudflare"
        for c in r["cenas"]:
            c["animar"] = False
    pasta = SAIDA / f"wan_{caminho.stem}_{datetime.now():%Y%m%d_%H%M%S}"
    pasta.mkdir(parents=True)
    foto_capa = None
    if r.get("formato") == "horizontal" and r.get("capa_estilo", "emocional") == "emocional" and not os.getenv("SO_ISCA"):
        try:
            foto_capa = _imagem_capa(r, canal, pasta)
        except Exception as e:  # noqa: BLE001
            log("wan", f"foto da miniatura falhou: {e}")
    narrado = all(c.get("trecho") for c in r["cenas"]) and not r.get("sem_narracao")

    # 1) narração primeiro: o tempo de cada cena define quantos quadros o Wan precisa gerar
    tempos, palavras, dur, mp3 = [4.0] * len(r["cenas"]), [], 0.0, None
    if narrado:
        texto = " ".join(c["trecho"] for c in r["cenas"])
        canal_voz = {**canal, "gemini_tts": {**canal["gemini_tts"], "duracao_max": r.get("duracao_max", 20),
                                             **({"estilo_curto": r["estilo_voz"]} if r.get("estilo_voz") else {})}} \
            if canal.get("gemini_tts") else canal
        limite = int(r.get("palavras_por_bloco", 170))
        dialogo = any(c.get("personagem") for c in r["cenas"])
        if dialogo:  # novela com falas: narrador + vozes dos personagens
            mp3, palavras, dur, tempos_dialogo = _narrar_dialogo(r, canal_voz, pasta, narrador)
        elif r.get("voz") == "eric":  # voz do próprio Eric (clone autorizado), sem gastar cota da Gemini
            from estudio.agentes import narrador_clone
            mp3, palavras, dur = narrador_clone.narrar(texto, pasta, narrador.duracao)
        elif len(texto.split()) <= limite + 40:
            mp3, palavras, dur = narrador.narrar(canal_voz, texto, pasta)
        else:  # filme longo: a voz é gerada em blocos de cenas e emendada (cada pedido ao Gemini fica curto)
            grupos, atual, n = [], [], 0
            for c in r["cenas"]:
                w = len(c["trecho"].split())
                if atual and n + w > limite:
                    grupos.append(atual)
                    atual, n = [], 0
                atual.append(c)
                n += w
            grupos.append(atual)
            voz_bloco = {**canal_voz, "gemini_tts": {**canal_voz["gemini_tts"], "duracao_max": 999}} \
                if canal_voz.get("gemini_tts") else canal_voz
            def _blocos(cfg: dict, so_gemini: bool):
                """Narra todos os blocos com a MESMA voz; se a Gemini falhar em um, recomeça tudo no Edge."""
                partes, palavras, dur = [], [], 0.0
                for k, g in enumerate(grupos):
                    sub = pasta / f"voz_{k:02d}"
                    shutil.rmtree(sub, ignore_errors=True)
                    sub.mkdir()
                    txt = " ".join(c["trecho"] for c in g)
                    emocoes = [c["emocao"] for c in g if c.get("emocao")]
                    if so_gemini and emocoes:  # o tom muda por parte do vídeo (estudo de retenção, 18/11)
                        dominante = max(set(emocoes), key=emocoes.count)
                        base_estilo = cfg["gemini_tts"].get("estilo_curto", "")
                        cfg = {**cfg, "gemini_tts": {**cfg["gemini_tts"],
                                                     "estilo_curto": f"{base_estilo}; nesta parte: {dominante}"}}
                    if so_gemini:
                        from estudio.agentes import narrador_gemini
                        # cache da voz: refazer um vídeo não gasta de novo a cota diária da Gemini
                        cache = Path(os.getenv("VOZ_CACHE", Path.home() / ".cache" / "estudio-voz"))
                        chave_v = hashlib.sha1(json.dumps([cfg.get("gemini_tts"), cfg.get("voz"), txt],
                                                          ensure_ascii=False, sort_keys=True).encode()).hexdigest()
                        if (cache / f"{chave_v}.mp3").exists() and (cache / f"{chave_v}.json").exists():
                            mp3k = sub / "voz.mp3"
                            shutil.copy(cache / f"{chave_v}.mp3", mp3k)
                            palk, durk = json.loads((cache / f"{chave_v}.json").read_text())
                            log("wan", f"voz bloco {k + 1}: reaproveitada do cache (sem gastar cota)")
                            tent = 0
                        else:
                            tent = 1
                        for tent in range(tent, 4) if tent else ():
                            try:
                                mp3k, palk, durk = narrador_gemini.narrar(cfg, txt, sub, narrador.duracao)
                                cache.mkdir(parents=True, exist_ok=True)
                                shutil.copy(mp3k, cache / f"{chave_v}.mp3")
                                (cache / f"{chave_v}.json").write_text(json.dumps([palk, durk]))
                                break
                            except Exception as e:  # noqa: BLE001
                                log("wan", f"voz Gemini bloco {k + 1} tentativa {tent}/3 falhou ({e})")
                                if tent == 3 or "429" in str(e) or "quota" in str(e).lower():
                                    return None
                    else:
                        random.seed(4242)  # mesmo ritmo e tom em todos os blocos
                        mp3k, palk, durk = narrador.narrar(cfg, txt, sub)
                    palavras += [{**pw, "ini": pw["ini"] + dur, "fim": pw["fim"] + dur} for pw in palk]
                    partes.append(mp3k)
                    dur += durk
                    log("wan", f"voz bloco {k + 1}/{len(grupos)}: {durk:.1f}s")
                return partes, palavras, dur
            res = _blocos(voz_bloco, True) if voz_bloco.get("tts") == "gemini" and voz_bloco.get("gemini_tts") else None
            if res is None and r.get("tipo") in ("oracao", "estudo") and not os.getenv("ACEITAR_VOZ_RESERVA"):
                # decisão do Eric (18/11): oração/estudo longo NUNCA sai na voz reserva, que soa padrão.
                # Os blocos já narrados ficam no cache; rodar de novo depois das 05h (cota zerada) não gasta de novo.
                raise SystemExit("voz Gemini sem cota hoje — oração longa não sai na voz reserva. "
                                 "Rode de novo depois das 05h (São Paulo); os blocos já narrados ficaram no cache.")
            if res is None:
                log("wan", "voz Gemini indisponível para o filme inteiro; narrando TUDO com uma única voz do Edge")
                res = _blocos({**voz_bloco, "forcar_edge": True, "vozes": [voz_bloco["voz"]]}, False)
                random.seed()
            partes, palavras, dur = res
            lista_v = pasta / "voz_lista.txt"
            lista_v.write_text("".join(f"file '{x.resolve()}'\n" for x in partes))
            mp3 = pasta / "narracao.mp3"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista_v),
                            "-c:a", "libmp3lame", "-q:a", "2", str(mp3)], check=True)
            dur = _dur(mp3) or dur
        tempos = tempos_dialogo if dialogo else montador.tempos_das_cenas(r["cenas"], palavras, dur)
        tempos[-1] += 0.8  # respiro no fim
    # orações para dormir: só música no final — feita à parte (imagem parada), não esticando a última cena
    cauda = float(r.get("cauda_musical_min", 0) or 0) * 60
    if os.getenv("SO_LOOPS"):  # só os Reels de 15 s em loop (voz do cache: não gasta a cota da Gemini)
        if not (r.get("loops") and mp3):
            raise SystemExit("roteiro sem loops")
        for k, cfg_l in enumerate(r["loops"]):
            _short_isca(r, canal, [None] * len(r["cenas"]), tempos, palavras, mp3, pasta, {**cfg_l, "loop": True}, f"_loop{k}")
        log("wan", f"só os loops: {len(r['loops'])} concluídos")
        return
    if os.getenv("SO_ISCA"):  # refaz só o Short isca (voz do cache, imagens verticais novas, sem Kaggle)
        if not (r.get("short_isca") and mp3):
            raise SystemExit("roteiro sem short_isca")
        _short_isca(r, canal, [None] * len(r["cenas"]), tempos, palavras, mp3, pasta)
        log("wan", "só o Short isca: concluído")
        return

    # 2) ilustrações: Z-Image Turbo no Kaggle (2 opções por cena; o Gemini escolhe a que serve)
    semente = random.randint(1, 10**6)
    horiz = r.get("formato") == "horizontal"  # filmes longos do YouTube: 16:9
    W, H = (1920, 1080) if horiz else (1080, 1920)
    cenas, imgs, cenas_img, avisos = [], [], [], []
    estilo = r.get("estilo_imagem", ESTILO)
    prefixo_img = r.get("prefixo_imagem", "cinematic photorealistic film still:")
    fonte = r.get("fonte_imagem", os.getenv("FONTE_IMAGEM", "kaggle"))
    opcoes = int(r.get("opcoes_imagem", 3))
    for c in r["cenas"]:
        cenas_img.append({**c, "prompt_imagem": f"{prefixo_img} {c['prompt_imagem']}"})
    stock = {}  # cena -> (vídeo real de paisagem, quadro jpg)
    if r.get("fundo_video") == "pixabay" and not os.getenv("SO_ISCA"):
        usados_st = set()
        for i, c in enumerate(r["cenas"]):
            if c.get("animar") or c.get("acervo"):  # cena de museu: a peça real vem do acervo, não do Pixabay
                continue
            if r.get("tipo") == "documentario" and not c.get("busca_video"):  # cena de reconstituição (imagem IA)
                continue
            if c.get("reconstituicao") or c.get("sem_banco"):  # Short: o animal extinto / lugar construído vem da imagem IA
                continue
            if not c.get("busca_video") and _LUGAR_CONSTRUIDO.search(c["prompt_imagem"]):
                # 04/12 (melhoria contínua): Short de Pedro na prisão — porta, cela, correntes, rua, cenáculo viraram
                # lua/nuvens/céu do Pixabay em 9 de 12 cenas (a regra nº 24 pedia "sem_banco", o roteiro não marcou)
                log("wan", f"cena {i + 1}: lugar/objeto feito pelo homem sem busca_video → imagem gerada (sem banco)")
                continue
            if not c.get("busca_video") and _PLANTA_NOMEADA.search(c["prompt_imagem"]):
                log("wan", f"cena {i + 1}: planta nomeada na fala → imagem gerada (sem banco)")
                continue
            v = _pixabay_video(c["prompt_imagem"], min(tempos[i], 10), pasta / f"stock_{i}.mp4", usados_st, horizontal=horiz,
                               busca=c.get("busca_video"))
            if v:
                jpg = pasta / f"stock_{i}.jpg"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.5", "-i", str(v), "-frames:v", "1",
                                "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-q:v", "2",
                                str(jpg)], check=False)
                if jpg.exists():
                    stock[i] = (v, jpg)
                    # 2026-11-30 (melhoria contínua): Short da sogra de Pedro mostrou pernas de calça e tênis no MEIO
                    # do clipe (o quadro de 1,5 s estava limpo). Agora o revisor olha também o quadro do meio.
                    meio = pasta / f"stock_{i}_meio.jpg"
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(1.5, min(tempos[i], 10) / 2):.2f}",
                                    "-i", str(v), "-frames:v", "1", "-vf",
                                    f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", "-q:v", "2",
                                    str(meio)], check=False)
        if stock and os.getenv("GEMINI_API_KEY"):
            # 2026-11-29 (melhoria contínua): as etiquetas do Pixabay deixaram passar um trator (TikTok alabastro),
            # um homem com lenha e fios (Estudo Ep.3) e um prédio gótico (Ep.4). Agora o quadro é OLHADO; reprovado
            # sai do banco e a cena vai para a imagem gerada (reserva que já existia). Revisor fora do ar: mantém.
            from estudio.agentes.revisor_visual import _avaliar as _av_stock
            from concurrent.futures import ThreadPoolExecutor as _TP

            def _olha_stock(i):
                quadros = [stock[i][1]] + [q for q in [pasta / f"stock_{i}_meio.jpg"] if q.exists()]
                for q in quadros:
                    try:
                        v = _av_stock(os.getenv("GEMINI_API_KEY"), {**canal, "nome": canal.get("nome", "")},
                                      {"stock": True, "trecho": r["cenas"][i].get("trecho", "")}, q)
                        if not v.get("ok", True):
                            return i, False, v.get("motivo", "")
                    except Exception as e:  # noqa: BLE001
                        return i, True, f"revisão indisponível ({e})"
                return i, True, ""
            with _TP(max_workers=4) as ex:
                for i, ok, mot in ex.map(_olha_stock, sorted(stock)):
                    if not ok:
                        log("wan", f"vídeo do banco da cena {i + 1} reprovado ({mot[:120]}) → imagem gerada")
                        stock.pop(i, None)
        log("wan", f"vídeos reais de paisagem: {len(stock)}/{len(r['cenas'])} cenas")
    acervo_img = {}  # cena -> imagem de museu (CC0/domínio público/CC BY), com crédito na descrição
    if any(c.get("acervo") for c in r["cenas"]) and not os.getenv("SO_ISCA"):
        from estudio.agentes import acervo
        creditos = []
        for i, c in enumerate(r["cenas"]):
            if not c.get("acervo") or i in stock:
                continue
            bruto = pasta / f"acervo_{i}_bruto.jpg"
            cred = acervo.baixar(c["acervo"], bruto)
            if cred:
                acervo_img[i] = acervo.compor(bruto, pasta / f"acervo_{i}.jpg", W, H)
                creditos.append(f"{cred['titulo'][:80]} — {cred['fonte']}")
        log("wan", f"imagens de museu: {len(acervo_img)}/{sum(bool(c.get('acervo')) for c in r['cenas'])} cenas pedidas")
        # 04/12 (melhoria contínua): cena de museu sem peça no acervo ia para a IA com a época "natureza selvagem, nada
        # moderno": o gerador punha o esqueleto no capim e o revisor reprovava o museu → imagem repetida (camelo vampiro).
        for i, c in enumerate(r["cenas"]):
            if c.get("acervo") and i not in acervo_img and i not in stock:
                # 19/12 (Revisor, #549): sem foto, 14 fósseis de pterossauro viraram esqueleto e crânio de MAMÍFERO (o
                # gerador não conhece a espécie). `prompt_reserva` no roteiro diz o que mostrar quando o acervo não tem.
                if c.get("prompt_reserva"):
                    cenas_img[i]["prompt_imagem"] = f"{prefixo_img} {c['prompt_reserva']}"
                    cenas_img[i]["vazia"] = False
                    if c.get("epoca_reserva"):
                        cenas_img[i]["epoca_imagem"] = c["epoca_reserva"]
                    continue
                # 18/12 (melhoria contínua, #538): o acervo pedido era um LUGAR (cânion no Canadá) e a cena "solto no
                # chão" virou um osso em base de museu. Paisagem sem foto no acervo usa o prompt do próprio roteiro.
                if c.get("epoca_imagem") and re.search(r"\b(landscape|badlands|canyons?|deserts?|cliffs?|hills|valley|"
                                                       r"mountains?|coast)\b", c.get("prompt_imagem", ""), re.I) \
                        and not re.search(r"\bmuseum\b", c["epoca_imagem"] + c["prompt_imagem"], re.I):
                    continue
                cenas_img[i]["epoca_imagem"] = MUSEU_EPOCA
                cenas_img[i]["museu"] = True
                # 17/12 (Revisor, #528): sem peça no acervo, "megalodon vertebra/tooth" virou tubarão inteiro empalhado
                # ou esqueleto ósseo com cabeça de crocodilo (e a narração dizia que não existe esqueleto em museu).
                # 19/12 (Revisor, #544): "Araeoscelis skull" (nome que o gerador não conhece) virou crânio de MAMÍFERO no
                # gancho e no final. Cena de crânio fica com o prompt do roteiro, que descreve a forma do bicho.
                if re.search(r"\bskull\b", c.get("prompt_imagem", ""), re.I):
                    continue
                cenas_img[i]["prompt_imagem"] = (
                    f"close-up of one single real {c['acervo']} specimen alone on a museum display base, "
                    "only this isolated piece, never a complete animal, never a whole body, never a full skeleton")
        if creditos:
            r["fontes"] = list(r.get("fontes", [])) + ["Imagens de acervo: " + "; ".join(dict.fromkeys(creditos))]
    n_ep = _separar_epocas(cenas_img, r)
    if n_ep:
        log("wan", f"época própria (fóssil/museu ou bicho de hoje): {n_ep} cenas")
    if fonte in ("kaggle", "modal", "modelscope"):
        from estudio.agentes.revisor_visual import _avaliar
        chave = os.getenv("GEMINI_API_KEY")
        prontas = {i: stock[i][1] for i in stock} | dict(acervo_img)  # cenas com vídeo real ou peça de museu
        escolhidas, pendentes, prompts, motivos = {}, [i for i in range(len(cenas_img)) if i not in prontas], {}, {}
        reserva = {}  # só imagens que ficaram SEM revisão (Gemini fora do ar), nunca as reprovadas
        a_consertar = {}  # cena -> (URL da melhor reprovada, motivo) para o Qwen-Image-Edit
        for rodada in (1, 2, 3):  # rodadas extras só para as cenas reprovadas, com o prompt corrigido pelo revisor
            if not pendentes:
                break
            itens = []
            for i in pendentes:
                base_p = prompts.get(i) or cenas_img[i]["prompt_imagem"]
                itens += [{"tipo": "imagem", "nome": f"img_{i}_r{rodada}{k}", "seed": semente + 100 * i + 10 * rodada + k,
                           "resolucao": "1344x768" if horiz else "768x1344",
                           "prompt": _prompt_imagem(base_p, estilo, cenas_img[i].get("vazia", True),
                                                    cenas_img[i].get("epoca_imagem") or
                                                    r.get("epoca_imagem", "Strictly first century objects of clay, stone, wood and cloth"),
                                                    moderno=bool(r.get("moderno")) or r.get("tipo") == "documentario",
                                                    animal=(r.get("canal") == "antes_de_nos" and not cenas_img[i].get("museu")) or bool(cenas_img[i].get("reconstituicao")))}
                          for k in range(opcoes if rodada == 1 else max(opcoes, 2))]
            saida_img, rel_img = {"modal": _rodar_modal, "modelscope": _rodar_modelscope}.get(fonte, _rodar_kaggle)(
                itens, pasta, f"imagens{rodada}")
            log("wan", f"imagens (rodada {rodada}): {rel_img[:200]}")
            def _revisar_cena(i):  # revisa as opções de uma cena (várias cenas em paralelo)
                cand = sorted(x for x in saida_img.rglob(f"img_{i}_r{rodada}*.*")
                              if x.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))
                res = []
                for x in cand:
                    jpg = pasta / f"cena_{i}_{x.stem.split('_')[-1]}.jpg"
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(x), "-q:v", "2", str(jpg)], check=True)
                    t_rev = time.time()
                    try:
                        v = _avaliar(chave, canal_img, cenas_img[i], jpg, rigoroso=True) if chave else {"ok": True}
                    except Exception as e:  # noqa: BLE001 — sem revisão NÃO é aprovação
                        v = {"ok": False, "motivo": f"revisão indisponível ({e})", "_sem_revisao": True}
                    log("wan", f"cena {i + 1} {x.stem.split('_')[-1]} ({time.time() - t_rev:.0f}s): "
                               f"{'ok' if v.get('ok') else 'reprovada'} {v.get('motivo', '')}")
                    res.append((jpg, v))
                    if v.get("ok"):
                        break
                return i, res

            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=int(os.getenv("REVISAO_PARALELA", "4"))) as ex:
                resultados = list(ex.map(_revisar_cena, list(pendentes)))
            for i, res in resultados:
                for jpg, v in res:
                    if v.get("_sem_revisao"):
                        reserva.setdefault(i, jpg)
                    if v.get("ok"):
                        escolhidas[i] = jpg
                        pendentes.remove(i)
                        break
                    motivos[i] = v.get("motivo", "")
                    if v.get("novo_prompt"):
                        prompts[i] = f"{prefixo_img} {v['novo_prompt']}"
                    orig = next(saida_img.glob(f"img_{i}_{jpg.stem.split('_')[-1]}.url"), None)
                    if orig and not v.get("_sem_revisao"):
                        a_consertar[i] = (orig.read_text().strip(), v.get("motivo", ""))
        if fonte == "modelscope" and pendentes:  # 24/11: conserta a reprovada com o Qwen-Image-Edit antes de desistir
            for i in list(pendentes):
                if i not in a_consertar:
                    continue
                url, motivo = a_consertar[i]
                instr = (f"Fix this documentary still: {motivo}. Remove or replace only what is wrong, keep the rest of "
                         f"the scene, light and composition the same. Nothing modern, no text. Scene: {cenas_img[i]['prompt_imagem'][:300]}")
                jpg = _editar_modelscope(url, instr, pasta / f"cena_{i}_editada.jpg", *((1344, 768) if horiz else (768, 1344)))
                if not jpg:
                    continue
                try:
                    v = _avaliar(chave, canal_img, cenas_img[i], jpg, rigoroso=True) if chave else {"ok": True}
                except Exception as e:  # noqa: BLE001
                    v = {"ok": False, "motivo": str(e)}
                log("wan", f"cena {i + 1} consertada com Qwen-Image-Edit: {'ok' if v.get('ok') else 'ainda reprovada'} "
                           f"{v.get('motivo', '')}")
                if v.get("ok"):
                    escolhidas[i] = jpg
                    pendentes.remove(i)
        if not escolhidas and not prontas:  # todas as cenas com vídeo real/museu também valem
            raise SystemExit("nenhuma imagem passou na revisão — produção interrompida para não sair com erros")
        _usos_reuso = {}
        for i in range(len(cenas_img)):
            if i in prontas:
                img = pasta / f"cena_{i}.jpg"
                shutil.copy(prontas[i], img)
                imgs.append(img)
                continue
            escolhida = escolhidas.get(i) or reserva.get(i)
            if i not in escolhidas and escolhida:
                avisos.append(f"Cena {i + 1}: imagem sem revisão (Gemini indisponível) — confira antes de aprovar.")
            if not escolhida:  # reprovada em todas as rodadas: repete a cena aprovada mais próxima (com outro movimento)
                pool = escolhidas or prontas  # sem nenhuma IA aprovada: repete o vídeo real/peça de museu mais próxima
                # 13/12 (Revisor): a doc Madagascar abriu com o MESMO pôr do sol em 4 cenas do gancho ("dinossauro
                # canibal" sem dinossauro). Agora: prefere a cena aprovada com o mesmo assunto (palavras do prompt),
                # e nenhuma imagem doa para mais de 2 cenas (aparece no máximo 3x).
                def _pal(t):
                    return {w for w in re.findall(r"[a-zà-ú]{5,}", (t or "").lower())
                            if w not in {"documentary", "reconstruction", "frame", "filling", "single", "behind", "natural", "light"}}
                alvo = _pal(cenas_img[i].get("prompt_imagem"))
                j = min(pool, key=lambda k: (_usos_reuso.get(k, 0) >= 2,
                                             -len(alvo & _pal(cenas_img[k].get("prompt_imagem"))),
                                             abs(k - i), k > i))
                _usos_reuso[j] = _usos_reuso.get(j, 0) + 1
                escolhida = pool[j]
                cenas_img[i]["animar_bloqueado"] = True
                avisos.append(f"Cena {i + 1}: nenhuma imagem passou ({motivos.get(i, '')}); usei a imagem da cena {j + 1}.")
                log("wan", f"cena {i + 1}: reprovada em todas as rodadas → reaproveita a cena {j + 1}")
            img = pasta / f"cena_{i}.jpg"
            shutil.copy(escolhida, img)
            imgs.append(img)
        # 14/12 (Revisor): a doc "O T-Rex de Verdade" (#505) saiu com 39 de 78 cenas reaproveitadas (ModelScope sem
        # saldo → reserva): o T-rex virou jacaré, bicho de quatro patas e mamífero, inclusive no gancho e no final.
        # Com mais de 1/3 das cenas sem imagem própria o vídeo seria vetado: interrompe e guarda a cota para amanhã.
        _n_reuso = sum(_usos_reuso.values())
        if len(cenas_img) >= 6 and _n_reuso * 3 > len(cenas_img):
            raise SystemExit(f"{_n_reuso} de {len(cenas_img)} cenas sem imagem aprovada (reaproveitadas) — "
                             "produção interrompida para não sair com erros; redisparar quando houver cota")
    else:  # sem GPU: Cloudflare/Pollinations + revisão rigorosa (até 3 tentativas por cena), sem animação
        from estudio.agentes.revisor_visual import _avaliar
        from concurrent.futures import ThreadPoolExecutor
        chave = os.getenv("GEMINI_API_KEY")
        canal_sg = {**canal_img, "estilo_visual": estilo, "regra_visual_pessoas": canal_img.get("regra_visual_pessoas", "")}

        # 20/12 (Revisor, #551): a REGRA ("all people ... tiny figures far away") ia colada no prompt da paisagem vazia da
        # oração e o gerador desenhava pessoinhas ao longe em 7 cenas. Paisagem de oração não leva regra de pessoas
        # (a revisão continua com a regra completa).
        canal_paisagem = {**canal_sg, "regra_visual_pessoas": ""}

        def _cena_sem_gpu(i):
            # 20/12 (Revisor, #554): no Short bíblico a mesma regra pôs pessoinhas em 7 cenas vazias e derrubou o final.
            so_paisagem = ((r.get("tipo") == "oracao" and cenas_img[i].get("vazia", True)) or
                           (r.get("canal", "biblico") == "biblico" and cenas_img[i].get("vazia") is True))
            c = {**cenas_img[i], "largura": 1344 if horiz else 768, "altura": 768 if horiz else 1344,
                 "prompt_imagem": _prompt_imagem(cenas_img[i]["prompt_imagem"], "", cenas_img[i].get("vazia", True),
                                                 cenas_img[i].get("epoca_imagem") or canal_img.get("epoca_imagem", ""),
                                                 moderno=bool(canal_img.get("moderno") or canal_img.get("documentario")),
                                                 animal=(r.get("canal") == "antes_de_nos" and not cenas_img[i].get("museu")) or bool(cenas_img[i].get("reconstituicao")))}
            motivo = ""
            sem_revisao = None  # 14/12 (Revisor, #509): imagem gerada mas Gemini em HTTP 429 — melhor que repetir outra cena
            for tent in range(3):
                bruta = pasta / f"cena_{i}_t{tent}.png"
                if not visual.gerar_uma(canal_paisagem if so_paisagem else canal_sg, c, bruta, semente + 100 * i + tent):
                    continue
                jpg = pasta / f"cena_{i}_t{tent}.jpg"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(bruta), "-q:v", "2", str(jpg)], check=True)
                try:
                    res = _avaliar(chave, canal_img, cenas_img[i], jpg, rigoroso=True) if chave else {"ok": True}
                except Exception as e:  # noqa: BLE001
                    res = {"ok": False, "motivo": f"revisão indisponível ({e})"}
                log("wan", f"cena {i + 1} t{tent}: {'ok' if res.get('ok') else 'reprovada'} {res.get('motivo', '')}")
                if res.get("ok"):
                    return i, jpg, ""
                motivo = res.get("motivo", "")
                if motivo.startswith("revisão indisponível"):
                    sem_revisao = sem_revisao or jpg
                if res.get("novo_prompt"):
                    c["prompt_imagem"] = _prompt_imagem(f"{prefixo_img} {res['novo_prompt']}", "", c.get("vazia", True),
                                                        cenas_img[i].get("epoca_imagem") or canal_img.get("epoca_imagem", ""),
                                                        moderno=bool(canal_img.get("moderno") or canal_img.get("documentario")),
                                                        animal=(r.get("canal") == "antes_de_nos" and not cenas_img[i].get("museu")) or bool(cenas_img[i].get("reconstituicao")))
            if sem_revisao:
                reserva_sg[i] = sem_revisao
            return i, None, motivo

        reserva_sg = {}
        with ThreadPoolExecutor(max_workers=3) as ex:
            res_cenas = list(ex.map(_cena_sem_gpu, [i for i in range(len(cenas_img)) if i not in stock and i not in acervo_img]))
        res_cenas = sorted(res_cenas + [(i, jpg, "") for i, (_, jpg) in stock.items()] +
                           [(i, jpg, "") for i, jpg in acervo_img.items()])
        aprovadas = {i: jpg for i, jpg, _ in res_cenas if jpg}
        if not aprovadas:
            raise SystemExit("nenhuma imagem aprovada (Cloudflare/Pollinations) — veja o log")
        # 14/12 (Revisor, #509 "José fugiu para o Egito"): sem GPU e com Gemini em HTTP 429, a MESMA imagem da cena 8
        # foi repetida nas cenas 9-12, inclusive no final (Oseias 11:1). Agora: imagem gerada sem revisão vale mais
        # que repetir outra cena; nenhuma imagem doa para mais de 2 cenas; >1/3 reaproveitadas interrompe a produção.
        _usos_sg = {}
        for i, jpg, motivo in res_cenas:
            if not jpg and i in reserva_sg:
                jpg = reserva_sg[i]
                avisos.append(f"Cena {i + 1}: imagem sem revisão ({motivo}) — confira antes de aprovar.")
            elif not jpg:
                # 18/12 (Revisor, #535): a fortaleza de Herodes cobriu 3 cenas seguidas (o sonho de José e a fuga), com a
                # estrada à noite disponível. Como no modo com GPU, prefere a cena aprovada de assunto mais parecido.
                def _pal_sg(t):
                    return {w for w in re.findall(r"[a-zà-ú]{5,}", (t or "").lower())
                            if w not in {"stone", "small", "ancient", "single", "behind", "toward", "golden", "light"}}
                alvo_sg = _pal_sg(cenas_img[i].get("prompt_imagem"))
                j = min(aprovadas, key=lambda k: (_usos_sg.get(k, 0) >= 2,
                                                  -len(alvo_sg & _pal_sg(cenas_img[k].get("prompt_imagem"))),
                                                  abs(k - i), k > i))
                _usos_sg[j] = _usos_sg.get(j, 0) + 1
                jpg = aprovadas[j]
                avisos.append(f"Cena {i + 1}: nenhuma imagem passou ({motivo}); usei a imagem da cena {j + 1}.")
            img = pasta / f"cena_{i}.jpg"
            shutil.copy(jpg, img)
            imgs.append(img)
            cenas_img[i]["animar_bloqueado"] = True  # sem GPU: tudo com movimento de câmera
        _n_sg = sum(_usos_sg.values())
        if len(cenas_img) >= 6 and _n_sg * 3 > len(cenas_img):
            raise SystemExit(f"{_n_sg} de {len(cenas_img)} cenas sem imagem própria (reaproveitadas) — "
                             "produção interrompida para não sair com erros; redisparar quando houver cota")
    for i, (c, img) in enumerate(zip(r["cenas"], imgs)):
        res_v = r.get("resolucao_video", "1280x704" if horiz else os.getenv("WAN_RESOLUCAO", "704x1280"))  # 720p: rostos e mãos mais estáveis
        peq = pasta / f"cena_{i}_wan.jpg"  # manda a imagem já no tamanho do Wan (script menor)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(img), "-vf", "scale=832:480" if horiz else "scale=480:832",
                        "-q:v", "5", str(peq)], check=True)  # pacote leve (o Kaggle recusa script grande); o Wan amplia
        if not c.get("animar", True) or cenas_img[i].get("animar_bloqueado"):
            continue  # cena parada: ilustração com movimento de câmera (sem GPU)
        movimento = _movimento(img, c.get("prompt_movimento") or c["prompt_imagem"])
        cenas.append({"nome": f"clipe_{i}", "idx": i, "img": base64.b64encode(peq.read_bytes()).decode(), "seed": semente + i,
                      "quadros": _quadros(tempos[i] + 0.4), "resolucao": res_v,
                      "passos": int(r.get("passos_video", os.getenv("WAN_PASSOS", "4"))),
                      "prompt": f"{r.get('prefixo_video', 'Cinematic epic film shot, slow and subtle motion.')} {movimento}",
                      "negativo": ("extra people, new characters appearing, duplicated person, body splitting, extra limbs, "
                                   "morphing, bending over, sudden pose change, turning around, looking at the camera, head turning, "
                                   "face appearing, faces, cartoon face on objects, anthropomorphic objects, mascot, characters, "
                                   "person entering, text, watermark, distorted body, flicker")})
    # O Kaggle recusa (erro 400) script acima de ~1 MB: se as imagens somarem demais, comprime mais
    for q in ("8", "12", "16", "22"):
        if sum(len(c["img"]) for c in cenas) < 700_000:
            break
        for c in cenas:
            peq = pasta / f"cena_{c['idx']}_wan.jpg"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(imgs[c["idx"]]), "-vf",
                            "scale=832:480" if horiz else "scale=480:832", "-q:v", q, str(peq)], check=True)
            c["img"] = base64.b64encode(peq.read_bytes()).decode()
        log("wan", f"pacote de imagens comprimido (q={q}): {sum(len(c['img']) for c in cenas) // 1024} KB")

    # 3) animação no Kaggle
    por_idx = {c["idx"]: c for c in cenas}
    clipes, resumo = {}, ""
    if cenas:
        saida_vid, resumo = _rodar_kaggle(cenas, pasta, "video")
        clipes = {int(c.stem.split("_")[1]): c for c in saida_vid.rglob("clipe_*.mp4")}
        if len(clipes) != len(cenas):
            raise SystemExit(f"o Kaggle devolveu {len(clipes)} de {len(cenas)} clipes — veja o log acima")

    # 3b) controle de qualidade do movimento: clipes reprovados são refeitos uma vez com câmera parada e movimento mínimo
    ruins = {}
    for i, cl in sorted(clipes.items()):
        v = _checar_clipe(cl, r["cenas"][i].get("prompt_imagem", ""))
        log("wan", f"clipe {i + 1}: {'ok' if v.get('ok') else 'reprovado'} {v.get('motivo', '')}")
        if not v.get("ok"):
            ruins[i] = v.get("motivo", "")
    if ruins and os.getenv("WAN_REFAZER", "0" if horiz else "1") == "1":  # longo: direto para a ilustração (poupa ~35 min)
        refazer = []
        for i in ruins:
            c2 = {**por_idx[i], "nome": f"clipe_{i}", "seed": por_idx[i]["seed"] + 777,
                  "prompt": ("Cinematic epic film shot, static camera, almost still image, "
                             "only subtle flicker of the lamp light and a gentle breeze in cloth and leaves")}
            refazer.append(c2)
        saida_r, _ = _rodar_kaggle(refazer, pasta, "refazer")
        for i in list(ruins):
            novo = next(saida_r.rglob(f"clipe_{i}.mp4"), None)
            if novo:
                v = _checar_clipe(novo, r["cenas"][i].get("prompt_imagem", ""))
                log("wan", f"clipe {i + 1} refeito: {'ok' if v.get('ok') else 'ainda reprovado'} {v.get('motivo', '')}")
                clipes[i] = novo
                if v.get("ok"):
                    ruins.pop(i)
    def _zoom(i: int, seg: float) -> Path:
        """Ilustração com movimento de câmera suave (aproxima, afasta ou desliza), variando de cena para cena."""
        fixo = pasta / f"clipe_fixo_{i}.mp4"
        if os.getenv("DESENHO_ANIMADO") == "1":  # E Se…? (30/11): animação de recorte dos personagens, sem GPU
            from estudio.agentes import desenho_animado
            if desenho_animado.clipe_animado(imgs[i], fixo, seg, W, H, idx=i, trecho=r["cenas"][i].get("trecho", "")):
                log("wan", f"clipe {i + 1}: desenho animado (recorte)")
                return fixo
        if os.getenv("PROFUNDIDADE", "0") == "1":  # efeito 2.5D (profundidade) — ver estudio/agentes/profundidade.py
            from estudio.agentes import profundidade
            if profundidade.clipe_2d5(imgs[i], fixo, seg, W, H, mov=i):
                return fixo
        n = max(1, int(seg * 30))
        mov = [("min(1+0.0010*on,1.15)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
               ("max(1.15-0.0010*on,1.0)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
               ("1.12", f"(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"),
               ("1.12", f"(iw-iw/zoom)*(1-on/{n})", "ih/2-(ih/zoom/2)")][i % 4]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(imgs[i]), "-vf",
                        f"scale={int(W * 1.2)}:{int(H * 1.2)},zoompan=z='{mov[0]}':x='{mov[1]}':y='{mov[2]}'"
                        f":d={n}:s={W}x{H}:fps=30", "-t", f"{seg:.2f}", "-c:v", "libx264", "-crf", "18",
                        "-pix_fmt", "yuv420p", str(fixo)], check=True)
        return fixo

    for i, motivo in ruins.items():
        clipes[i] = _zoom(i, tempos[i] + 0.6)
        log("wan", f"clipe {i + 1}: substituído pela ilustração aprovada com zoom lento ({motivo})")
    for i, (v, _) in stock.items():  # vídeo real: tela cheia, sem o som original, repete se for mais curto que a cena
        if i in clipes:
            continue
        seg = tempos[i] + 0.6
        real = pasta / f"clipe_real_{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", str(v), "-an", "-vf",
                        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,format=yuv420p",
                        "-t", f"{seg:.2f}", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", str(real)], check=True)
        clipes[i] = real
    for i in range(len(r["cenas"])):
        if i not in clipes:
            clipes[i] = _zoom(i, tempos[i] + 0.6)
    clipes = [clipes[i] for i in range(len(r["cenas"]))]

    # 4) montagem: cada clipe ajustado ao tempo da cena, transição suave, legenda, voz e música baixa
    X = 0.4
    partes = []
    for i, (cl, d) in enumerate(zip(clipes, tempos)):
        alvo = d + (X if i < len(clipes) - 1 else 0)
        fator = alvo / max(_dur(cl), 0.1)
        out = pasta / f"parte_{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(cl), "-vf",
                        f"setpts={fator:.4f}*PTS,fps=30,scale={W}:{H}:flags=lanczos,format=yuv420p",
                        "-t", f"{alvo:.3f}", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", str(out)], check=True)
        partes.append((out, alvo))
    ent, filtro, ant, off = [], [], "[0:v]", 0.0
    for i, (pt, alvo) in enumerate(partes):
        ent += ["-i", str(pt)]
    for i in range(1, len(partes)):
        off += partes[i - 1][1] - X
        filtro.append(f"{ant}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[x{i}]")
        ant = f"[x{i}]"
    base = pasta / "base.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ent, "-filter_complex", ";".join(filtro) or "null",
                    "-map", ant if filtro else "0:v", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-video_track_timescale", "15360", str(base)], check=True)
    if cauda > 0:  # final só com música: última ilustração parada, um pouco mais escura (codifica rápido)
        escura, fim = pasta / "cauda.png", pasta / "cauda.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(imgs[int(r.get("cena_cauda", len(r["cenas"]) - 1))]), "-vf",
                        f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=brightness=-0.12",
                        str(escura)], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(escura),
                        "-t", f"{cauda:.1f}", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-tune", "stillimage",
                        "-crf", "20", "-preset", "veryfast", "-video_track_timescale", "15360", str(fim)], check=True)
        lista_c = pasta / "cauda_lista.txt"
        lista_c.write_text(f"file '{base.resolve()}'\nfile '{fim.resolve()}'\n")
        junto = pasta / "base_cauda.mp4"
        juntar = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista_c)]
        try:  # mesmo formato dos dois lados: junta sem recodificar
            subprocess.run([*juntar, "-c", "copy", str(junto)], check=True)
            assert abs(_dur(junto) - (_dur(base) + cauda)) < 3
        except Exception:  # noqa: BLE001
            subprocess.run([*juntar, "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                            "-r", "30", str(junto)], check=True)
        junto.replace(base)
        log("wan", f"cauda musical de {cauda / 60:.0f} min adicionada")

    ass = pasta / "legendas.ass"
    total = _dur(base)
    if narrado:
        montador.gerar_legendas(palavras, ass)
    else:
        ass.write_text(montador.gerar_legendas([], ass).read_text())
    extra = ("Style: Topo,DejaVu Serif,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,5,2,8,70,70,300,1\n"
             f"{ESTILO_ASSINATURA}\n"
             "Style: Serie,DejaVu Sans,34,&H007AD2FF,&H007AD2FF,&H00000000,&H80000000,-1,0,0,0,100,100,5,0,1,3,1,8,70,70,170,1\n"
             "Style: Ref,DejaVu Serif,44,&H007AD2FF,&H007AD2FF,&H00000000,&H64000000,-1,0,0,0,100,100,6,0,1,4,2,2,70,70,330,1\n")
    t = ass.read_text().replace("\n[Events]", extra + "\n[Events]", 1)
    t += f"Dialogue: 1,{_ts(0)},{_ts(2.6)},Topo,,0,0,0,,{r.get('gancho_tela', r['titulo']).upper()}\n"
    t += f"Dialogue: 2,{_ts(0)},{_ts(total)},Sig,,0,0,0,,{canal['nome'].upper()}\n"  # assinatura do canal
    if r.get("serie"):  # selo da série no topo durante todo o vídeo
        selo = f"{r['serie']} · Parte {r['parte']}" if r.get("parte") else r["serie"]
        t += f"Dialogue: 2,{_ts(0)},{_ts(total)},Serie,,0,0,0,,{selo.upper()}\n"
    # só referência CURTA vai para a tela (ex.: "Marcos 4:39"). 2026-11-29 (melhoria contínua): os Shorts do
    # Antes de Nós usam "referencia" como nota científica longa e ela cobria a última cena com um paredão de texto
    if r.get("referencia") and len(r["referencia"]) <= 80 and r.get("canal") != "antes_de_nos":
        t += f"Dialogue: 1,{_ts(max(0, total - 3.2))},{_ts(total)},Ref,,0,0,0,,{r['referencia'].upper()}\n"
    # convite VISUAL para seguir/inscrever-se (pedido do Eric, 16/11): no fim de todo vídeo e, nos longos, também no
    # começo (após a acolhida) e no meio — além do convite falado
    cta_estilo = ("Style: CtaF,Montserrat,{tam},&H00FFFFFF,&H00FFFFFF,&H000000C8,&H000000C8,-1,0,0,0,100,100,1,0,3,"
                  "18,0,2,{m},{m},{mv},1\n")
    t = t.replace("\n[Events]", (cta_estilo.format(tam=40, m=120, mv=150) if horiz else
                                  cta_estilo.format(tam=48, m=80, mv=330)) + "\n[Events]", 1)
    if horiz:
        convite = canal.get("cta_tela_longo", "INSCREVA-SE NO MENSAGEIRO DE FÉ  ·  ORAÇÃO TODOS OS DIAS")
        momentos = [(60.0, 8.0), (total * 0.5, 8.0), (max(0, total - 25), 20.0)] if total > 300 else [(max(0, total - 8), 8.0)]
    else:
        convite = canal.get("cta_tela_curto", "SIGA O MENSAGEIRO DE FÉ\\NUMA PALAVRA DE FÉ TODO DIA") if r.get("tipo") != "novela" else \
            "SIGA PARA VER O PRÓXIMO EPISÓDIO"
        momentos = [(max(0, total - 4.0), 4.0)]
    for ini_c, dur_c in momentos:
        t += f"Dialogue: 3,{_ts(ini_c)},{_ts(min(total, ini_c + dur_c))},CtaF,,0,0,0,,{convite}\n"
    if horiz:  # mesma identidade, posições e tamanhos ajustados para 16:9
        t = (t.replace("PlayResX: 1080\nPlayResY: 1920", "PlayResX: 1920\nPlayResY: 1080")
             .replace("Style: Base,Montserrat,82,", "Style: Base,Montserrat,66,").replace("7,3,5,70,70,0,1", "7,3,5,120,120,0,1")
             .replace(",70,70,300,1", ",120,120,110,1").replace(",70,70,170,1", ",120,120,40,1")
             .replace(",70,70,330,1", ",120,120,190,1").replace("6,0,1,2,1,2,70,70,110,1", "6,0,1,2,1,2,70,70,28,1"))
    if horiz and canal.get("desenho"):  # E Se…? (30/11): legenda embaixo, sem tapar o rosto do personagem
        t = t.replace("7,3,5,120,120,0,1", "7,3,2,120,120,60,1")
    ass.write_text(t, encoding="utf-8")

    musica = pasta / "musica.mp3"
    tem_musica = _preparar_musica(canal, musica, total)
    vol = r.get("volume_musica", 0.12)
    video = pasta / "video.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(base)]
    audio = []
    if mp3:
        cmd += ["-i", str(mp3)]
        audio.append("[1:a]aresample=48000,apad[voz]")
    if tem_musica:
        cmd += ["-i", str(musica)]
        k = 2 if mp3 else 1
        audio.append(f"[{k}:a]aresample=48000,volume={vol},afade=t=in:d=0.8,afade=t=out:st={max(0, total - 1.8):.2f}:d=1.8[mus]")
    if mp3 and tem_musica:
        audio.append("[voz][mus]amix=inputs=2:duration=first:normalize=0[a]")
    elif mp3:
        audio.append("[voz]anull[a]")
    elif tem_musica:
        audio.append("[mus]anull[a]")
    fontes = Path("assets/fontes").resolve()
    vf = f"subtitles={ass}:fontsdir={fontes}"
    if total < 600:
        cmd += ["-filter_complex", f"[0:v]{vf}[v];" + ";".join(audio), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
                "-c:v", "libx264", "-crf", "19", "-maxrate", "5M", "-bufsize", "10M", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                "-movflags", "+faststart", str(video)]
        subprocess.run(cmd, check=True)
        montador.normalizar_volume(video)
    else:
        # Vídeo longo: imagem, áudio e junção em passos separados (num só passo o ffmpeg ficou sem memória
        # ao juntar 27 min de vídeo e áudio e travou até o fim do prazo)
        so_v, so_a = pasta / "final_v.mp4", pasta / "final_a.m4a"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(base), "-vf", vf, "-an", "-t", f"{total:.3f}",
                        "-c:v", "libx264", "-crf", "19", "-maxrate", "5M", "-bufsize", "10M", "-preset", "veryfast",
                        "-pix_fmt", "yuv420p", str(so_v)],
                       check=True, timeout=3600)
        entradas = cmd[cmd.index(str(base)) + 1:]  # -i voz / -i música
        entradas = [x.replace("[1:a]", "[0:a]") for x in entradas]
        audio_a = [a.replace("[1:a]", "[0:a]" if mp3 else "[0:a]").replace("[2:a]", "[1:a]") for a in audio]
        if not mp3:
            audio_a = [a.replace("[1:a]", "[0:a]") for a in audio_a]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas,
                        "-filter_complex", ";".join(audio_a) + ";[a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[an]",
                        "-map", "[an]", "-t", f"{total:.3f}", "-c:a", "aac", "-b:a", "160k", str(so_a)],
                       check=True, timeout=1800)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(so_v), "-i", str(so_a), "-map", "0:v", "-map", "1:a",
                        "-c", "copy", "-shortest", "-movflags", "+faststart", str(video)], check=True, timeout=900)
        log("wan", f"vídeo longo montado: {_dur(video) / 60:.1f} min")

    t0 = 0.0
    for i, d in enumerate(tempos):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t0 + d / 2:.2f}", "-i", str(video), "-frames:v", "1",
                        "-vf", "scale=540:-1", str(pasta / f"previa_{i}.jpg")], check=False)
        t0 += d
    if horiz and foto_capa:  # miniatura emocional (pessoa orando + texto branco limpo)
        if not publicador.capa_emocional(foto_capa, r.get("texto_capa") or [r["titulo"]], pasta / "thumb.jpg",
                                         subtitulo=r.get("selo_capa") or ("Oração da noite" if (cauda or r.get("tipo") == "oracao")
                                                                                 else "História bíblica"),
                                         marca=canal.get("nome", "MENSAGEIRO DE FÉ"),
                                         cor_veu=tuple(canal["cor_capa"]) if canal.get("cor_capa") else None):
            foto_capa = None
    if horiz and not foto_capa:  # reserva: miniatura a partir da ilustração mais forte (sem legendas)
        k = int(r.get("cena_capa", 0))
        publicador.capa_youtube(imgs[min(k, len(imgs) - 1)], r.get("texto_capa") or [r["titulo"]], pasta / "thumb.jpg",
                                selo=r.get("selo_capa") or ("Oração para dormir" if cauda else "História bíblica"),
                                rodape=r.get("rodape_capa") or (f"+{cauda / 60:.0f} min de música" if cauda else ""))
    roteiro = {"titulo": r["titulo"], "narracao": " ".join(c.get("trecho", "") for c in r["cenas"]),
               "legenda": r.get("legenda", r["titulo"]), "hashtags": r.get("hashtags", []), "fontes": r.get("fontes", []),
               "titulo_youtube": r.get("titulo_youtube"),
               "plataformas": r.get("plataformas") or (["youtube"] if total > 180 else None)}  # filme longo: só YouTube
    (pasta / "roteiro.json").write_text(json.dumps(roteiro, ensure_ascii=False, indent=2), encoding="utf-8")
    texto_post = montar_texto_post(canal, roteiro)
    if horiz:  # descrição do YouTube: resumo + capítulos (marcadores de tempo) + referência + convite + hashtags
        def _mmss(seg):
            seg = int(seg)
            return f"{seg // 3600}:{seg % 3600 // 60:02d}:{seg % 60:02d}" if seg >= 3600 else f"{seg // 60}:{seg % 60:02d}"
        inicio = [sum(tempos[:i]) for i in range(len(tempos))]
        caps = [(inicio[min(int(c["cena"]), len(inicio) - 1)], c["titulo"]) for c in r.get("capitulos", [])]
        if not caps and cauda:  # oração: início, oração, música
            caps = [(0, "Antes de dormir: respire e entregue o dia"), (inicio[1] if len(inicio) > 1 else 15,
                    f"Oração com {r.get('referencia', 'a Palavra')}"), (total - cauda, f"Música para dormir ({cauda / 60:.0f} min)")]
        if caps and caps[0][0] > 0:
            caps.insert(0, (0, "Início"))
        legenda = re.sub(r"\s*#\w+", "", r.get("legenda", r["titulo"])).strip()
        partes = [legenda]
        if len(caps) >= 3:
            partes.append("⏱️ Capítulos\n" + "\n".join(f"{_mmss(t)} {nome}" for t, nome in caps))
        if r.get("referencia") and r.get("canal") != "antes_de_nos":  # documentário não tem "leitura bíblica"
            partes.append(f"📖 Leitura bíblica: {r['referencia']}")
        partes.append(canal.get("cta_descricao") or ("🔔 Inscreva-se no Mensageiro de Fé e ative o sininho: toda noite "
                                                       "uma nova oração para dormir e histórias da Bíblia contadas do começo ao fim."))
        tags = [("#" + x.lstrip("#").replace(" ", "")) for x in r.get("hashtags", [])][:5]
        if tags:
            partes.append(" ".join(tags))
        texto_post = "\n\n".join(partes)
    (pasta / "post.txt").write_text(texto_post, encoding="utf-8")
    rotulo = "📱 [TikTok — poste à mão]" if r.get("tipo") == "tiktok" else "🎨 [Animação Wan 2.2]"
    no_tg = publicador.telegram_video(video, f"{rotulo} {r['titulo']} · {total:.0f}s", texto_post)
    link = abrir_issue({**canal, "estilo_nome": "animação Wan 2.2"}, roteiro, texto_post, pasta, total,
                       avisos + [f"Kaggle: {resumo[:300]}"], r.get("referencia", r["titulo"]), no_tg)
    # 02/12 (decisão do diretor): o que é produzido tem que ir ao ar sem depender de aprovação manual.
    # Animações e salmos narrados do Mensageiro entram direto na fila (1 por horário, 4 horários por dia).
    stem = Path(sys.argv[1]).stem
    if link and canal.get("slug") == "biblico" and r.get("tipo") != "tiktok" and not total > 180 and \
            not stem.startswith(("tiktok_", "oracao_", "estudo_", "ese_")):
        n_issue = link.rstrip("/").rsplit("/", 1)[-1]
        # 10/12 (Eric: "você está prejudicando o canal"): nada vai ao ar sem revisão visual.
        # O Revisor (rotina antes de cada horário) olha capa + prévias com a narração e troca "revisar" por "fila".
        subprocess.run(["gh", "issue", "edit", n_issue, "--add-label", "revisar"], capture_output=True)
        log("wan", f"Issue {n_issue} aguardando o Revisor antes de entrar na fila")
    if no_tg and link:
        destino = ", ".join(x.capitalize() for x in r["plataformas"]) if r.get("plataformas") else \
            ("YouTube" if total > 180 else "Instagram, Facebook e YouTube")
        publicador.telegram_mensagem(f"✅ Aprovar ({destino}): {link}")
    log("wan", f"concluído: {video} · {link}")
    if r.get("short_isca") and mp3 and not r.get("isca_ja_feita"):  # refação do vídeo longo: o Short já saiu
        try:
            _short_isca(r, canal, imgs, tempos, palavras, mp3, pasta)
        except Exception as e:  # noqa: BLE001 — o Short é um extra: nunca derruba a oração já entregue
            log("wan", f"short isca falhou: {e}")
            publicador.telegram_mensagem(f"⚠️ O Short isca de \"{r['titulo']}\" falhou: {str(e)[:200]}")
    for k, cfg_l in enumerate(r.get("loops", []) if mp3 else []):
        try:
            _short_isca(r, canal, imgs, tempos, palavras, mp3, pasta, {**cfg_l, "loop": True}, f"_loop{k}")
        except Exception as e:  # noqa: BLE001
            log("wan", f"loop {k} falhou: {e}")


if __name__ == "__main__":
    main()
