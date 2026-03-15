import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

def get_llm_provider():
    p = os.getenv("LLM_PROVIDER", "").lower()
    if p: return p
    if GROQ_API_KEY: return "groq"
    if GEMINI_API_KEY: return "gemini"
    return "groq"

LLM_PROVIDER = get_llm_provider()
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

HF_API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
HF_API_URL_FALLBACK = "https://router.huggingface.co/hf-inference/models/segmind/SSD-1B"

# ── STYLE MODES ──
# Each mode: prefix (before scene), suffix (after scene), negative (what to block)
# Prompts should stay SHORT: prefix + scene + suffix < 120 words total
STYLES = {
    "story": {
        "label": "Story Animation",
        "prefix": "animated scene,",
        "suffix": "clean animation style, expressive faces, smooth shading, colorful",
        "negative": "photorealistic, photograph, 3d render, blurry, low quality, deformed, extra limbs, text, watermark, words, logo, ugly",
    },
    "comic": {
        "label": "2D Comic",
        "prefix": "comic book panel,",
        "suffix": "comic art, bold outlines, cel-shaded, vivid flat colors, graphic novel aesthetic",
        "negative": "photorealistic, photograph, 3d render, blurry, low quality, deformed, extra limbs, text, watermark, words, logo, speech bubbles",
    },
    "watercolor": {
        "label": "Watercolor",
        "prefix": "watercolor painting,",
        "suffix": "soft brush strokes, pastel tones, hand-painted, white paper texture, elegant",
        "negative": "photorealistic, photograph, 3d render, digital, harsh, sharp, blurry, deformed, text, watermark, words, logo",
    },
    "minimal": {
        "label": "Simple & Clean",
        "prefix": "simple clean illustration,",
        "suffix": "minimal design, flat colors, soft lighting, modern, clean lines",
        "negative": "photorealistic, photograph, 3d render, complex, cluttered, blurry, deformed, text, watermark, words, logo",
    },
}

GENERATED_IMAGES_DIR = "static/generated"
UPLOAD_DIR = "static/uploads"
