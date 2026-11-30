"""Teste (30/11): o ModelScope API-Inference anima imagem (image-to-video) de graça? Tenta modelos Wan e grava o resultado."""
import base64, json, os, time
from pathlib import Path
import requests

B = os.getenv("BASE", "https://api-inference.modelscope.cn")
H = {"Authorization": f"Bearer {os.environ['MODELSCOPE_TOKEN']}", "Content-Type": "application/json"}
out = Path("dados/teste_video"); out.mkdir(parents=True, exist_ok=True)
img = Path("dados/teste_video/entrada.jpg")
b64 = "data:image/jpeg;base64," + base64.b64encode(img.read_bytes()).decode()
prompt = "2D cartoon animation, the cartoon boy waves his hand and smiles, gentle camera, smooth animation, same art style"
log = []
for modelo in os.getenv("MODELOS", "Wan-AI/Wan2.2-I2V-A14B,Wan-AI/Wan2.2-TI2V-5B,Wan-AI/Wan2.1-I2V-14B-480P,MiniMax/MiniMax-H3").split(","):
    for campo in ("media",):
        corpo = {"model": modelo, "prompt": prompt, "media": [{"type": "image", "url": os.getenv("URL_IMG", b64)}], "size": os.getenv("TAM", "1024x576"), "duration": 5}
        r = requests.post(f"{B}/v1/videos/generations", headers={**H, "X-ModelScope-Async-Mode": "true"}, data=json.dumps(corpo), timeout=60)
        print(modelo, campo, r.status_code, r.text[:300]); log.append([modelo, campo, r.status_code, r.text[:300]])
        if r.status_code != 200 or "task_id" not in r.text:
            continue
        tid = r.json()["task_id"]
        for _ in range(90):
            time.sleep(10)
            q = requests.get(f"{B}/v1/tasks/{tid}", headers={**H, "X-ModelScope-Task-Type": "video_generation"}, timeout=30)
            j = q.json(); st = j.get("task_status")
            if st in ("SUCCEED", "FAILED"):
                print(modelo, st, json.dumps(j)[:400]); log.append([modelo, st, json.dumps(j)[:400]])
                if st == "SUCCEED":
                    url = (j.get("output_videos") or j.get("output_video") or [None])
                    url = url[0] if isinstance(url, list) else url
                    if url:
                        (out / f"{modelo.split('/')[-1]}.mp4").write_bytes(requests.get(url, timeout=120).content)
                break
        break
(out / "resultado.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
