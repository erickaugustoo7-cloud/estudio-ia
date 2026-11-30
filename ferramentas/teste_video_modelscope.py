"""Teste (30/11): o ModelScope anima imagem? Gera uma imagem no próprio ModelScope (URL em host confiável) e anima com MiniMax-H3."""
import json, os, time
from pathlib import Path
import requests

B = "https://api-inference.modelscope.ai"
H = {"Authorization": f"Bearer {os.environ['MODELSCOPE_TOKEN']}", "Content-Type": "application/json"}
out = Path("dados/teste_video"); out.mkdir(parents=True, exist_ok=True)
log = []
def tarefa(tid, tipo):
    for _ in range(120):
        time.sleep(8)
        j = requests.get(f"{B}/v1/tasks/{tid}", headers={**H, "X-ModelScope-Task-Type": tipo}, timeout=30).json()
        if j.get("task_status") in ("SUCCEED", "FAILED"):
            return j
    return {}
r = requests.post(f"{B}/v1/images/generations", headers={**H, "X-ModelScope-Async-Mode": "true"}, timeout=60,
                  json={"model": "Tongyi-MAI/Z-Image-Turbo", "size": "1024x576",
                        "prompt": "flat 2D cartoon illustration, thick black outlines, bold colors, a cartoon boy with a big round head, messy brown hair, red t-shirt, blue shorts, thin stick limbs, standing on top of a small cartoon planet Earth, starry space background, no text"})
print("img", r.status_code, r.text[:200])
j = tarefa(r.json()["task_id"], "image_generation"); url = (j.get("output_images") or [None])[0]
print("img url", url); log.append(["img", url])
if url:
    (out / "entrada_ms.jpg").write_bytes(requests.get(url, timeout=60).content)
    for modelo in os.getenv("MODELOS", "MiniMax/MiniMax-H3").split(","):
        corpo = {"model": modelo, "prompt": "2D cartoon animation: the boy jumps happily and waves at the camera, his hair bounces, stars twinkle, same flat cartoon style, smooth motion",
                 "media": [{"type": "image", "url": url}], "size": "1024x576", "duration": 5}
        v = requests.post(f"{B}/v1/videos/generations", headers={**H, "X-ModelScope-Async-Mode": "true"}, data=json.dumps(corpo), timeout=60)
        print(modelo, v.status_code, v.text[:300]); log.append([modelo, v.status_code, v.text[:300]])
        if v.ok and "task_id" in v.text:
            t0 = time.time(); jj = tarefa(v.json()["task_id"], "video_generation")
            print(modelo, jj.get("task_status"), round(time.time() - t0), json.dumps(jj)[:500]); log.append([modelo, json.dumps(jj)[:500]])
            vids = jj.get("output_videos") or jj.get("output_video") or []
            vu = vids[0] if isinstance(vids, list) and vids else vids if isinstance(vids, str) else None
            if vu:
                (out / f"{modelo.split('/')[-1]}.mp4").write_bytes(requests.get(vu, timeout=120).content)
(out / "resultado.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
