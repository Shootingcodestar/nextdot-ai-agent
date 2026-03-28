# Nextdot AI Agent — Round 1 Assignment

A minimal, production-style AI pipeline that takes an unstructured customer message and produces
a structured, intelligent response — while explaining its own reasoning.

---

## What It Does

| Step | Task | Output |
|------|------|--------|
| 1 | **Classify** | Intent + Sentiment |
| 2 | **Extract** | Structured JSON fields |
| 3 | **Generate Reply** | Tone-matched customer response |
| 4 | **Explain Reasoning** | Model explains its own decisions |

---

## Model Used

**`mistralai/Mistral-7B-Instruct-v0.3`** via HuggingFace Inference API (free tier).  
Zero training. Zero local GPU required. See `THINKING.md` for the full reasoning.

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/nextdot-ai-agent.git
cd nextdot-ai-agent
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get a HuggingFace token (free — 2 minutes)
1. Go to https://huggingface.co → Settings → Access Tokens
2. New token → Role: Read → Copy it

### 4. Create your .env file
```bash
cp .env.example .env
# Open .env and replace the placeholder with your token
```

---

## Run

```bash
# Run all 3 sample inputs
python agent.py

# Run with a custom message
python agent.py custom
```

---

## Output Format

```json
{
  "label": "Input_A",
  "input_message": "...",
  "step_1_classification": { "intent": "complaint", "sentiment": "urgent" },
  "step_2_extraction": {
    "customer_name": "Rohan Mehta",
    "issue_type": "Payment confirmed but access never granted",
    "urgency_level": "Critical",
    "recommended_action": "Verify payment ORD-8821 and provision access immediately"
  },
  "step_3_reply": "...",
  "step_4_reasoning": "...",
  "metadata": { "model": "mistralai/Mistral-7B-Instruct-v0.3", "timestamp": "..." }
}
```

---

## Project Structure

```
nextdot-ai-agent/
├── agent.py            # Main pipeline (all 4 steps)
├── requirements.txt
├── .env.example        # Token template (safe to commit)
├── .env                # Your token (NOT committed)
├── .gitignore
├── README.md
├── THINKING.md
└── outputs/
    ├── output_A.json
    ├── output_B.json
    └── output_C.json
```

---

> All classification, extraction, and reasoning is performed by the LLM.  
> No hardcoded if/else logic is used for any of these tasks.
