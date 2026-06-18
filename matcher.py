import json
import os
import anthropic

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

SYSTEM_PROMPT = """You are a senior recruitment specialist for a Dutch consulting and staffing company (detacheringsbureau).
Your task is to match consultant CVs against a job description (opdracht) and rank candidates by suitability.
Be objective, specific, and professional. Respond ONLY with valid JSON — no commentary, no markdown, no explanation before or after."""

RESULT_SCHEMA = """[
  {
    "rank": 1,
    "candidate": "<filename>",
    "score": 8.5,
    "seniority": "Senior",
    "years_experience": 8,
    "summary": "One sentence overall assessment in Dutch",
    "matched_eisen": ["eis 1", "eis 2"],
    "missing_eisen": ["eis 3"],
    "matched_wensen": ["wens 1"],
    "missing_wensen": ["wens 2"],
    "strengths": ["strength 1", "strength 2"],
    "gaps": ["gap 1"],
    "recommendation": "Strong fit"
  }
]

Fields:
- score: 1-10, waarbij EISEN zwaarder wegen dan WENSEN.
  Scoringslogica:
  - Een kandidaat die niet aan alle eisen voldoet kan maximaal een 6 scoren.
  - Een kandidaat die aan alle eisen voldoet maar geen wensen scoort minimaal een 6.
  - Wensen verhogen de score van 6 naar 10 naargelang hoeveel wensen matchen.
  - 9-10: Voldoet aan alle eisen én de meeste wensen
  - 7-8: Voldoet aan alle eisen, enkele wensen
  - 6: Voldoet aan alle eisen, geen wensen
  - 4-5: Voldoet aan de meeste eisen, heeft hiaten
  - Below 4: Voldoet niet aan kernvereisten
- seniority: "Junior" | "Medior" | "Senior" | "Lead"
- years_experience: integer, totaal jaren relevante werkervaring
- matched_eisen: eisen uit de opdracht waaraan de kandidaat aantoonbaar voldoet
- missing_eisen: eisen uit de opdracht waaraan de kandidaat NIET voldoet
- matched_wensen: wensen waaraan de kandidaat voldoet
- missing_wensen: wensen waaraan de kandidaat niet voldoet
- strengths: bredere sterktes relevant voor deze rol
- gaps: bredere aandachtspunten of zorgen
- recommendation: "Strong fit" | "Good fit" | "Partial fit" | "Poor fit"

BELANGRIJK: Als de opdracht geen expliciete scheiding maakt tussen eisen en wensen,
leid dit dan zelf af op basis van taalgebruik:
- Eisen: "moet", "dient te", "is vereist", "minimaal", harde kwalificaties
- Wensen: "bij voorkeur", "is een pré", "nice to have", "gewenst", "indien mogelijk\""""


def _build_prompt(jd_text: str, cv_list: list[tuple[str, str]]) -> str:
    lines = ["## Opdracht (Job Description)", jd_text, "", "## Kandidaten (Candidates)"]

    for i, (filename, cv_text) in enumerate(cv_list, start=1):
        lines.append(f"\n### Kandidaat {i}: {filename}")
        lines.append(cv_text)

    lines.append("\n## Taak")
    lines.append(
        "Rank alle kandidaten op geschiktheid voor deze opdracht. "
        "Maak onderscheid tussen EISEN (vereist) en WENSEN (nice to have). "
        "Eisen wegen zwaarder in de score dan wensen. "
        "Wees specifiek — benoem exacte skills, tools en ervaringen uit de CV's. "
        "Geef een JSON-array gesorteerd op score (hoog naar laag) in het volgende formaat:"
    )
    lines.append(RESULT_SCHEMA)

    return "\n".join(lines)


def _parse_response(text: str) -> list[dict]:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        text = text.rsplit("```", 1)[0]
    return json.loads(text)


def match(jd_text: str, cv_list: list[tuple[str, str]]) -> list[dict]:
    prompt = _build_prompt(jd_text, cv_list)

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=6000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text

    try:
        return _parse_response(raw)
    except (json.JSONDecodeError, IndexError):
        retry_prompt = (
            "Your previous response was not valid JSON. "
            "Respond with ONLY the JSON array, nothing else — no markdown, no text.\n\n"
            + prompt
        )
        retry_response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=6000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": retry_prompt}],
        )
        return _parse_response(retry_response.content[0].text)
