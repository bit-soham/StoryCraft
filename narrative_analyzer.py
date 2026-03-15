"""
Stage 1: Narrative Analyzer

LLM decides:
- How many characters
- How many panels (3-8) based on story complexity
- What each phase is called (not locked to Problem/Pain/Solution/Result)
- The emotional arc across panels
"""

from schemas import StoryAnalysis, Character, Setting, ScenePanel
from llm_client import llm_json


def _build_prompt(narrative: str, custom_char: dict = None) -> str:

    char_section = ""
    if custom_char:
        char_section = f"""
CHARACTERS: Use EXACTLY ONE character. The user provided:
  Name: {custom_char['name']}
  Appearance: {custom_char['appearance']}

Fill in missing fields from the appearance.
DO NOT add any other characters. Only this one person appears in every panel.
"""
    else:
        char_section = """
CHARACTERS: Decide how many people the story needs (1-3).
- One person named → 1 character
- "team" or group → 2-3 named people, each visually DISTINCT
"""

    return f"""Analyze this sales narrative for a visual storyboard.

NARRATIVE:
\"\"\"{narrative}\"\"\"

{char_section}

FOR EACH CHARACTER — most distinctive visual features first:
- name: first name
- role: job title
- age: number as string
- gender: male or female
- face: (~8 words) eye color, face shape, skin tone first
- hair: (~6 words) color and style
- clothing: (~10 words) most visible garments first
- build: (~4 words)

SETTING — one location for ALL panels:
- location: place name
- details: (~15 words) most distinctive room features first

═══ PANELS — YOU DECIDE THE COUNT AND PHASES ═══

Read the narrative carefully and decide:

1. HOW MANY PANELS? (minimum 3, maximum 8)
   - Simple story (one person, one problem, one solution) → 3-4 panels
   - Medium story (team, multiple challenges) → 4-5 panels
   - Complex story (journey with multiple stages) → 5-8 panels

2. WHAT ARE THE PHASES?
   You are NOT limited to "Problem, Pain, Solution, Result". 
   Choose phase labels that fit THIS specific story. Examples:

   Simple 3-panel story:
     "Struggle" → "Discovery" → "Triumph"
   
   4-panel story:
     "Problem" → "Frustration" → "Breakthrough" → "Success"
   
   5-panel story:
     "Overwhelmed" → "Failing" → "Discovery" → "Transformation" → "Victory"
   
   6-panel story:
     "Daily Grind" → "Breaking Point" → "Failed Attempt" → "New Hope" → "Implementation" → "Celebration"
   
   7-panel story:
     "Setup" → "Problem" → "Escalation" → "Rock Bottom" → "Discovery" → "Change" → "New Reality"

   Rules for phases:
   - First panel must show the STARTING situation
   - Middle panels show the JOURNEY (struggles, attempts, discoveries)
   - Last panel must show the END STATE (success, transformation)
   - The emotional arc should flow naturally — don't jump from despair to joy in one step
   - Each phase label should be ONE or TWO words

3. FOR EACH PANEL — emotion is top priority:

- panel_number: sequential starting from 1
- narrative_label: your chosen phase label for this panel
- caption: emotional sales caption (max 12 words)
- emotion: precise emotional state (not just "sad" — be specific like "exhausted and defeated")

- characters_doing: (~30-35 words) MOST IMPORTANT FIELD
  Order: FACIAL EXPRESSION first → BODY LANGUAGE second → ACTION third
  
  Face: "eyes half-closed, deep frown, jaw clenched" or "bright wide eyes, huge smile, flushed cheeks"
  Body: "slumped over desk, head in hands" or "standing tall, arms raised, high-fiving"
  Action: "Sarah staring at inbox" or "Marcus pointing excitedly at dashboard"
  
  Name each character. Emotions FIRST.

- objects_visible: (~12 words) storytelling objects, most impactful first
- lighting_mood: (~10 words) color temperature first, then atmosphere

CRITICAL RULES:
- Do NOT copy the original narrative text into any field
- Do NOT use art/style words (realistic, cinematic, illustration, 3d, cartoon, etc.)
- FRONT-LOAD every field — most important words first
- Use comma-separated tags, NOT sentences
- Make each panel visually DIFFERENT from the others — different poses, different expressions, different objects

OUTPUT ONLY VALID JSON:
{{
  "title": "3-5 words",
  "summary": "one short sentence",
  "characters": [{{
    "name": "...", "role": "...", "age": "...", "gender": "...",
    "face": "~8 words", "hair": "~6 words",
    "clothing": "~10 words", "build": "~4 words"
  }}],
  "setting": {{"location": "...", "details": "~15 words"}},
  "panels": [
    {{
      "panel_number": 1,
      "narrative_label": "your chosen phase label",
      "caption": "emotional caption",
      "emotion": "precise emotion",
      "characters_doing": "~30-35 words, face first, body second, action third",
      "objects_visible": "~12 words",
      "lighting_mood": "~10 words"
    }}
  ]
}}
"""


def analyze_narrative(narrative: str, custom_char: dict = None) -> StoryAnalysis:
    prompt = _build_prompt(narrative, custom_char)

    for attempt in range(3):
        try:
            data = llm_json(prompt, temperature=0.75, max_tokens=4000)

            assert "characters" in data and len(data["characters"]) > 0, "No characters"
            assert "panels" in data and len(data["panels"]) > 0, "No panels"
            assert "setting" in data, "No setting"

            if custom_char and len(data["characters"]) > 1:
                data["characters"] = [data["characters"][0]]

            return StoryAnalysis(
                title=data.get("title", "Storyboard"),
                summary=data.get("summary", ""),
                characters=[Character(**c) for c in data["characters"]],
                setting=Setting(**data["setting"]),
                panels=[ScenePanel(**p) for p in data["panels"]],
            )
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            if attempt < 2: print("  Retrying...")

    raise RuntimeError("Analysis failed after 3 attempts")
