# Argo Radar — Daily Investor Matching Agent

A deterministic pipeline that every morning:

1. Reads your **priority projects** from your Obsidian vault
2. Discovers investors via **Apollo + web search**
3. Has an LLM **score the fit + explain why + suggest an angle**
4. Writes a **dated digest note** back into Obsidian (institutional memory)
5. **Emails** you the digest

The proprietary part is *yours*: the project definitions, the matching rubric in
`config.yaml`, and the accumulating match history in Obsidian. The model is swappable.

---

## One-time setup (≈15 min)

### 1. Install
```bash
cd argo-radar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Free local AI (default)
Install Ollama (https://ollama.com), then:
```bash
ollama pull llama3.1:8b
```
That's it — fully offline, free. (To use Claude instead, see `.env.example`.)

### 3. Configure
```bash
cp .env.example .env
```
Edit `.env`:
- `OBSIDIAN_VAULT` → absolute path to your vault
- `APOLLO_API_KEY` → from Apollo: Settings → Integrations → API
- email vars (Gmail needs an App Password, not your login password)

### 4. Define your priority projects
In your vault, create a folder `Projects/` and one note per active mandate,
each with YAML frontmatter (see `Projects.example.md`). Mark the live ones
`priority: true`. Max 3 will be processed.

### 5. Test run
```bash
python run.py
```
Check the new note in `<vault>/Radar/` and your inbox.

---

## Schedule it (free, local)
Run every weekday at 07:00:
```bash
crontab -e
```
Add (adjust the path):
```
0 7 * * 1-5 cd /Users/YOU/argo-radar && ./.venv/bin/python run.py >> radar.log 2>&1
```
Done. Mac must be awake at 07:00 (System Settings → Battery → Schedule wake, or
move to GitHub Actions later — the code is identical).

---

## Architecture
```
Obsidian projects ─► discovery (Apollo + web) ─► LLM analysis ─► digest
                                  ▲                                 │
                              memory.json ◄────────────────────────┘
                            (dedupe seen)        Obsidian note + email
```
Swap any stage without touching the others.
