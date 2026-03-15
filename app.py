import os, uuid
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from config import GENERATED_IMAGES_DIR, UPLOAD_DIR, STYLES
from narrative_analyzer import analyze_narrative
from prompt_builder import build_prompts
from image_generator import generate_images

app = FastAPI(title="Pitch Visualizer")
os.makedirs(GENERATED_IMAGES_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Dynamic colors: maps known labels + falls back to position-based for custom labels
_COLORS = {
    "problem":"#ef4444","pain":"#ef4444","struggle":"#ef4444","overwhelmed":"#ef4444",
    "frustration":"#f97316","failing":"#f97316","escalation":"#f97316","breaking point":"#f97316",
    "rock bottom":"#f97316","failed attempt":"#f97316","daily grind":"#f97316",
    "solution":"#3b82f6","discovery":"#3b82f6","breakthrough":"#3b82f6","new hope":"#3b82f6",
    "implementation":"#3b82f6","change":"#3b82f6","transformation":"#8b5cf6",
    "result":"#22c55e","success":"#22c55e","triumph":"#22c55e","victory":"#22c55e",
    "celebration":"#22c55e","new reality":"#22c55e",
    "setup":"#6b7280",
}
_ICONS = {
    "problem":"⚡","pain":"😓","struggle":"😰","overwhelmed":"😫",
    "frustration":"😤","failing":"📉","escalation":"🔥","breaking point":"💔",
    "rock bottom":"😞","failed attempt":"❌","daily grind":"😩",
    "solution":"💡","discovery":"🔍","breakthrough":"✨","new hope":"🌅",
    "implementation":"⚙️","change":"🔄","transformation":"🦋",
    "result":"🚀","success":"🎯","triumph":"🏆","victory":"🎉",
    "celebration":"🥳","new reality":"🌟",
    "setup":"📋",
}
def _color(l): return _COLORS.get(l.lower().strip(), "#6b7280")
def _icon(l): return _ICONS.get(l.lower().strip(), "📌")
templates.env.globals["get_color"] = _color
templates.env.globals["get_icon"] = _icon


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "styles": STYLES})


@app.post("/generate", response_class=HTMLResponse)
async def generate(
    request: Request,
    narrative_text: str = Form(...),
    style_key: str = Form(default="story"),
    char_name: str = Form(default=""),
    char_desc: str = Form(default=""),
):
    sid = uuid.uuid4().hex[:12]
    try:
        custom_char = None
        if char_name.strip() and char_desc.strip():
            custom_char = {"name": char_name.strip(), "appearance": char_desc.strip()}

        if style_key not in STYLES:
            style_key = "story"

        print(f"\n{'='*60}")
        print(f"Session: {sid} | Style: {style_key}")
        print(f"{'='*60}")

        print("\n[Stage 1] Analyzing narrative...")
        analysis = analyze_narrative(narrative_text, custom_char)
        print(f"  Title: {analysis.title}")
        print(f"  Characters ({len(analysis.characters)}): {', '.join(c.name for c in analysis.characters)}")
        print(f"  Setting: {analysis.setting.location}")
        print(f"  Panels: {len(analysis.panels)}")

        print("\n[Stage 2] Building prompts...")
        panels = build_prompts(analysis, style_key)
        for p in panels:
            print(f"\n  Panel {p.panel_number} [{p.narrative_label}] — {p.caption}")
            print(f"  Prompt ({len(p.prompt)} chars): {p.prompt}")

        print("\n[Stage 3] Generating images...")
        panels = await generate_images(panels, style_key, sid)

        return templates.TemplateResponse("storyboard.html", {
            "request": request,
            "analysis": analysis,
            "panels": panels,
            "style_label": STYLES[style_key]["label"],
        })

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback; traceback.print_exc()
        return templates.TemplateResponse("index.html", {
            "request": request,
            "styles": STYLES,
            "error": str(e),
            "previous_text": narrative_text,
        })
