"""
Stage 2: Prompt Builder

Builds SHORT prompts (under 100 words) in SDXL-optimal structure:
  [style prefix], [scene action], [setting], [character tags], [objects], [lighting], [style suffix]

Total prompt must stay under ~80-100 words for best SDXL results.
"""

import re
from schemas import StoryAnalysis, FinalPanel
from config import STYLES

BANNED = [
    "realistic", "photorealistic", "cinematic", "illustration", "comic",
    "cartoon", "anime", "painting", "watercolor", "vector", "3d",
    "sketch", "render", "digital art", "masterpiece", "trending",
    "artstation", "8k", "photograph", "film", "camera", "lens",
    "depth of field", "volumetric", "unreal engine",
]


def _strip(text):
    r = text
    for w in BANNED:
        r = re.compile(re.escape(w), re.IGNORECASE).sub("", r)
    r = re.sub(r',\s*,', ',', r)
    return re.sub(r'\s+', ' ', r).strip(" ,")


def _char_tag(c):
    """Short character tag: age gender, face, hair, clothing"""
    return f"{c.age} year old {c.gender}, {c.face}, {c.hair}, {c.clothing}"


def build_prompts(analysis: StoryAnalysis, style_key: str = "story") -> list[FinalPanel]:
    style = STYLES.get(style_key, STYLES["story"])
    prefix = style["prefix"]
    suffix = style["suffix"]

    setting = _strip(analysis.setting.details)
    chars = ", ".join([_strip(_char_tag(c)) for c in analysis.characters])

    results = []
    for panel in analysis.panels:
        action = _strip(panel.characters_doing)
        objects = _strip(panel.objects_visible)
        lighting = _strip(panel.lighting_mood)

        prompt = f"{prefix} {action}, {setting}, {chars}, {objects}, {lighting}, {suffix}"

        results.append(FinalPanel(
            panel_number=panel.panel_number,
            narrative_label=panel.narrative_label,
            caption=panel.caption,
            emotion=panel.emotion,
            prompt=prompt,
        ))

    return results


def get_negative(style_key: str = "story") -> str:
    return STYLES.get(style_key, STYLES["story"])["negative"]
