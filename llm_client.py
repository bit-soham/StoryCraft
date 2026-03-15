import time, json, re, requests
from config import LLM_PROVIDER, GROQ_API_KEY, GROQ_API_URL, GROQ_MODEL, GEMINI_API_KEY


def _fix_json(raw):
    text = raw.strip()
    if text.startswith("```"): text = text.split("\n", 1)[1] if "\n" in text else text[3:]
    if text.endswith("```"): text = text.rsplit("```", 1)[0]
    text = text.strip()
    start = text.find("{")
    end = text.rfind("}") + 1
    if start != -1 and end > start:
        text = text[start:end]
    text = re.sub(r'(\d)\'(\d{1,2})"', r"\1'\2\\\"", text)
    return text


def _parse_json(raw):
    text = _fix_json(raw)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', text)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass
    raise ValueError(f"JSON parse failed. Raw (500 chars): {raw[:500]}")


def _call_groq(prompt, temperature, max_tokens):
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": "Respond with ONLY valid JSON. No markdown, no backticks. Do not use unescaped quotes inside strings. Write heights as words not numbers with quotes."},
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_object"},
    }
    for attempt in range(3):
        try:
            resp = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=60)
            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"].strip()
            if resp.status_code == 429:
                time.sleep(10 * (attempt + 1))
                continue
            print(f"  Groq error {resp.status_code}: {resp.text[:200]}")
            time.sleep(5)
        except requests.exceptions.Timeout:
            time.sleep(5)
    raise RuntimeError("Groq: all retries failed")


def _call_gemini(prompt, temperature, max_tokens):
    import google.generativeai as genai
    from google.api_core import exceptions as gexc
    genai.configure(api_key=GEMINI_API_KEY)
    for model_name in ["gemini-2.0-flash", "gemini-2.0-flash-lite", "gemini-1.5-flash"]:
        model = genai.GenerativeModel(model_name)
        for attempt in range(2):
            try:
                resp = model.generate_content(prompt, generation_config=genai.types.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens))
                return resp.text.strip()
            except (gexc.ResourceExhausted, gexc.TooManyRequests):
                time.sleep(15 * (attempt + 1))
            except Exception as e:
                print(f"  Gemini {model_name}: {e}")
                break
    raise RuntimeError("All Gemini models failed")


def llm_json(prompt, temperature=0.7, max_tokens=3000):
    print(f"  LLM: {LLM_PROVIDER}")
    if LLM_PROVIDER == "groq":
        raw = _call_groq(prompt, temperature, max_tokens)
    elif LLM_PROVIDER == "gemini":
        raw = _call_gemini(prompt, temperature, max_tokens)
    else:
        raise ValueError(f"Unknown provider: {LLM_PROVIDER}")
    return _parse_json(raw)
