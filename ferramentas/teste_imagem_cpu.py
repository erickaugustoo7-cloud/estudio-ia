"""Teste: gerar imagens no próprio runner do GitHub (CPU, custo zero, sem cota)."""
import os, time, torch
from diffusers import AutoPipelineForText2Image
modelo = os.getenv("MODELO", "stabilityai/sdxl-turbo")
t = time.time()
pipe = AutoPipelineForText2Image.from_pretrained(modelo, torch_dtype=torch.float32)
print(f"carregou {modelo} em {time.time()-t:.0f}s")
torch.set_num_threads(os.cpu_count())
prompts = [
 "cinematic photorealistic film still, a Velociraptor dinosaur, lean feathered body, long stiff tail held straight back, reptilian snout with sharp teeth, three-fingered clawed hands, crouching forward on a desert dune at dawn, no people, no text",
 "cinematic photorealistic aerial view of a long boat-shaped earthen ridge in a remote brown mountain valley in eastern Turkey, snow-capped volcano in the distance, no buildings, no text",
 "cinematic photorealistic film still, a colossal ancient wooden ship with a long curved hull, pointed bow and stern, resting on a rocky mountain ridge above clouds at dawn, no house, no text",
 "cinematic photorealistic film still, ancient stone village of Bethlehem at night in the first century, simple flat-roofed stone houses, starry sky, no electric lights, no domes, no text",
]
os.makedirs("saida_teste_cpu", exist_ok=True)
for i, p in enumerate(prompts):
    t = time.time()
    img = pipe(prompt=p, num_inference_steps=int(os.getenv("PASSOS", "2")), guidance_scale=0.0, width=768, height=432).images[0]
    img.save(f"saida_teste_cpu/{i}.jpg", quality=92)
    print(f"imagem {i}: {time.time()-t:.0f}s")
