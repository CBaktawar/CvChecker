# CV Checker

Webapplicatie voor een detacheringsbureau om opdrachten van klantbedrijven te matchen met consultant-CV's via de Claude API.

## Doel
Upload een opdrachtomschrijving (.docx) en meerdere consultant-CV's (.docx). De app rangschikt de kandidaten op geschiktheid met scores, sterke punten en aandachtspunten.

## Tech Stack
- **Backend**: Python, FastAPI, Uvicorn
- **Bestandsparsing**: `python-docx`
- **AI-matching**: Anthropic Claude API (`claude-sonnet-4-6`)
- **Frontend**: Vanilla HTML/CSS/JS (geen framework, geen buildstap)

## Bestandsstructuur
```
CV Checker/
├── main.py          # FastAPI app — routes GET / en POST /match
├── extractor.py     # .docx → platte tekst (paragrafen + tabelcellen)
├── matcher.py       # Claude API-aanroep + promptlogica
├── static/
│   └── index.html   # Single-page UI
├── requirements.txt
├── .env             # ANTHROPIC_API_KEY (niet committen)
└── .gitignore
```

## Opstarten

### 1. Vereisten
- Python 3.11+
- Anthropic API-sleutel

### 2. Installatie
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 3. API-sleutel instellen
Zet in `.env`:
```
ANTHROPIC_API_KEY=sk-ant-...
```

### 4. Server starten
```bash
.venv/bin/uvicorn main:app --reload
```

Open `http://localhost:8000` in de browser.

## Gebruik
1. Upload de opdrachtomschrijving (.docx) in het linker vak
2. Upload één of meerdere consultant-CV's (.docx) in het rechter vak
3. Klik **"Analyseer & Rangschik"**
4. Resultaten verschijnen gesorteerd op score (1–10) met:
   - Score en aanbeveling (Strong / Good / Partial / Poor fit)
   - Samenvatting in het Nederlands
   - Sterke punten en aandachtspunten per kandidaat

## Limieten
- Max. 5 MB per bestand
- Praktisch maximum ~15 CV's per aanroep (context-limiet)
- Alleen `.docx` bestanden ondersteund

## GitHub
Repository: https://github.com/CBaktawar/CvChecker.git
