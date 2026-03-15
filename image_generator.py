import os, asyncio, httpx, uuid, time
from schemas import FinalPanel
from config import HF_API_TOKEN, HF_API_URL, HF_API_URL_FALLBACK, GENERATED_IMAGES_DIR
from prompt_builder import get_negative


async def _call(client, prompt, negative, fallback=False):
    url = HF_API_URL_FALLBACK if fallback else HF_API_URL
    payload = {
        "inputs": prompt,
        "parameters": {"negative_prompt": negative, "num_inference_steps": 30, "guidance_scale": 7.5, "width": 768, "height": 512},
    }
    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    for attempt in range(3):
        try:
            resp = await client.post(url, json=payload, headers=headers, timeout=120.0)
            if resp.status_code == 200 and "image" in resp.headers.get("content-type", ""):
                return resp.content
            if resp.status_code in (200, 503):
                try: wait = min(resp.json().get("estimated_time", 30), 60)
                except: wait = 20
                await asyncio.sleep(wait); continue
            if resp.status_code == 429:
                await asyncio.sleep(15 * (attempt + 1)); continue
            print(f"    HTTP {resp.status_code}: {resp.text[:150]}")
        except httpx.TimeoutException: await asyncio.sleep(5)
        except Exception as e: print(f"    Error: {e}"); await asyncio.sleep(5)
    if not fallback: return await _call(client, prompt, negative, True)
    return None


async def _gen(client, panel, negative, sdir):
    print(f"  Panel {panel.panel_number} [{panel.narrative_label}]...")
    img = await _call(client, panel.prompt, negative)
    if img:
        path = os.path.join(sdir, f"panel_{panel.panel_number}_{uuid.uuid4().hex[:8]}.png")
        with open(path, "wb") as f: f.write(img)
        panel.image_path = path
    else: print(f"    FAILED: panel {panel.panel_number}")
    return panel


async def generate_images(panels: list[FinalPanel], style_key: str, session_id: str) -> list[FinalPanel]:
    sdir = os.path.join(GENERATED_IMAGES_DIR, session_id)
    os.makedirs(sdir, exist_ok=True)
    negative = get_negative(style_key)
    print(f"\nGenerating {len(panels)} images (style: {style_key})...")
    t0 = time.time()
    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(*[_gen(client, p, negative, sdir) for p in panels])
    ok = sum(1 for p in results if p.image_path)
    print(f"Done: {ok}/{len(results)} in {time.time()-t0:.1f}s")
    return results
