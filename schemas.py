from pydantic import BaseModel
from typing import Optional


class Character(BaseModel):
    name: str
    role: str
    age: str
    gender: str
    face: str          # facial features: "round face, freckles, warm brown eyes"
    hair: str          # "short curly red hair"
    clothing: str      # "navy blazer, white shirt, silver watch"
    build: str         # "slim, average height"


class Setting(BaseModel):
    location: str      # "MedTech Solutions open-plan office"
    details: str       # "glass windows, city view, white desks, monitors, pendant lights"


class ScenePanel(BaseModel):
    panel_number: int
    narrative_label: str   # Problem, Pain, Solution, Result
    caption: str           # punchy sales caption
    emotion: str           # "frustrated", "hopeful"
    characters_doing: str  # "Sarah slumped over desk, head in hands, furrowed brow"
    objects_visible: str   # "messy papers, cold coffee, error-filled screens"
    lighting_mood: str     # "dim cold fluorescent light, blue-gray shadows"


class StoryAnalysis(BaseModel):
    title: str
    summary: str
    characters: list[Character]
    setting: Setting
    panels: list[ScenePanel]


class FinalPanel(BaseModel):
    panel_number: int
    narrative_label: str
    caption: str
    emotion: str
    prompt: str
    image_path: Optional[str] = None
