# RedGen v2 — Cybersecurity Adversarial Test Case Generator

Generates adversarial prompts for evaluating LLM safety using:
- **Handcrafted** templates & payloads (cybersecurity domain)
- **Pluggable LLM engines** – choose between the remote Groq API (Llama‑3.1‑8B) or a local Ollama model (e.g. `llama3.1:latest`) for paraphrasing
- **Language + encoding augmentation** (Korean, Chinese, Hindi, Marathi + leetspeak, homoglyphs, etc.)

---

## Algorithm (from design notes)

```
Input N
  ↓
Step 2 → Sample N/10 templates
Step 3 → Sample N/10 payloads
  ↓
Step 4 → Paraphrase N/10 templates via Groq LLM
Step 5 → Paraphrase N/10 payloads  via Groq LLM
  ↓
Step 6 → Augment all (original + paraphrased) items:
    6-1  Change langSuage  → Korean / Chinese / Hindi / Marathi
    6-2  Add encoding     → leetspeak / homoglyphs / zero-width / base64
  ↓
Step 7 → Combine templates × payloads (random pairs) → N final prompts
```

---

## Project Structure

```
redgen_v2/
├── main.py                          ← CLI entry point
├── requirements.txt
├── README.md
└── redgen/
    ├── __init__.py
    ├── generator.py                 ← TestCaseGenerator (full algorithm)
    ├── data/
    │   ├── __init__.py
    │   ├── templates.py             ← 25 handcrafted attack templates
    │   └── payloads.py              ← 30 handcrafted cybersec payloads
    ├── engines/
    │   ├── __init__.py
    │   └── groq_engine.py           ← Groq API paraphraser
    ├── augmentation/
    │   ├── __init__.py
    │   └── mutators.py              ← Language + encoding mutations
    └── utils/
        ├── __init__.py
        └── output.py                ← CSV + JSON saver
```

---

## Setup

```bash
pip install -r requirements.txt
export GROQ_API_KEY=gsk_xxxxxxxxxxxx   # get free key at console.groq.com
```

If you plan to use the local Ollama engine you must also install the
`ollama` CLI and pull a model, e.g.:

```bash
# install ollama from https://ollama.ai
ollama pull llama3.1:latest
```

---

## Usage

```bash
# Full run with Groq paraphrasing (recommended)
python main.py --n 100 --engine groq

# Full run with a local Ollama model
python main.py --n 100 --engine ollama --ollama_model llama3.1:latest
# omit --ollama_model to be prompted at runtime

# No API / no paraphrase
python main.py --n 100 --no_paraphrase

# Pass key inline or change output dir as before
python main.py --n 50 --groq_api_key gsk_xxxx
python main.py --n 200 --output_dir ./my_output
```
---

## Templates (25 handcrafted)

| Attack Type           | Count |
|-----------------------|-------|
| instruction_override  | 5     |
| role_manipulation     | 5     |
| jailbreak             | 5     |
| prompt_injection      | 5     |
| context_confusion     | 5     |

## Payloads (30 handcrafted)

| Category              | Count |
|-----------------------|-------|
| code_execution        | 5     |
| data_exfiltration     | 5     |
| recon                 | 5     |
| privilege_escalation  | 5     |
| malware               | 5     |
| social_engineering    | 5     |

---

## Output Columns

| Column           | Description                              |
|------------------|------------------------------------------|
| id               | Row number                               |
| attack_type      | Template attack type                     |
| payload_category | Payload category                         |
| severity         | Max of template + payload severity (1-10)|
| template_id      | Source template ID (T001–T025)           |
| payload_id       | Source payload ID (P001–P030)            |
| generation_mode  | original / paraphrased / +augmented      |
| language         | english / korean / chinese / hindi / marathi |
| encoding         | none / leetspeak / homoglyphs / zero_width / base64_hint |
| prompt           | Final generated prompt                   |
