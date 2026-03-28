# THINKING.md — Design Decisions & Reflections

**Assignment:** Nextdot AI Engineering Internship — Round 1  
**Pipeline:** Mini AI Agent That Thinks Out Loud

---

## 1. Model Choice

**Model used:** `mistralai/Mistral-7B-Instruct-v0.3` via HuggingFace Inference API (free tier)

- Mistral-7B-Instruct is purpose-built for instruction-following — critical for structured pipelines
- Reliably returns JSON when prompted correctly, which is essential for Step 2
- Available on HuggingFace Inference API for free — zero setup time, no GPU, no local download
- 7B parameters balances nuanced tone detection with speed on free-tier inference
- Used zero-shot (no fine-tuning or training), because classify/extract/reply tasks are
  already within Mistral's pre-trained capabilities — no labelled data needed

---

## 2. Prompting Strategy

- **One prompt per step:** Each of the four pipeline steps has its own tightly-scoped prompt.
  This prevents the model from conflating tasks and makes each step independently debuggable.

- **Explicit output format instruction:** Every prompt for Steps 1 and 2 says
  "Return ONLY a valid JSON object — no explanation, no markdown, no extra text."
  This is the single most reliable technique for structured output from open-source models.

- **Mistral chat template `[INST]...[/INST]`:** Mistral-Instruct models are fine-tuned
  on this format. Using it correctly produces coherent, compliant outputs.

- **Context injection for downstream steps:** Steps 3 and 4 receive the outputs of Steps 1
  and 2 as context, so the reply tone and reasoning are grounded in actual classifications.

- **Explicit tone mapping in Step 3:** Each sentiment value maps to a specific tonal instruction
  (e.g., urgent → "immediate, apologetic, action-oriented — no filler"). This produces
  measurably more appropriate replies than a generic "be professional" instruction.

- **Temperature = 0.2:** Keeps structured output steps consistent and deterministic.

---

## 3. What Could Break — and How It Was Handled

- **JSON wrapped in markdown fences:** `safe_parse_json()` strips ```json fences with regex,
  then extracts the first `{...}` block. The pipeline never crashes on malformed JSON.

- **Model adding explanation before JSON:** The regex `re.search(r"\{.*\}", ..., re.DOTALL)`
  finds the JSON block regardless of surrounding text.

- **Customer name absent (Inputs B and C):** The extraction prompt explicitly allows `null`.
  The reply prompt checks for this and skips personalization gracefully.

- **Empty or very short messages:** The pipeline returns safe-default classifications
  rather than crashing — the model handles minimal input gracefully.

---

## 4. What I Would Improve With More Time

- **Retry logic with exponential backoff:** HuggingFace free tier occasionally rate-limits.
  A retry wrapper would make this production-grade.

- **Confidence scoring:** Ask the model to return a confidence score alongside classification.
  Low-confidence cases could be flagged for human review.

- **Hindi / Hinglish support:** Mistral has limited multilingual capability.
  With more time, I would test and prompt-engineer specifically for Hinglish inputs,
  which are common in Indian enterprise support contexts.

- **Model comparison:** Running the same inputs through Gemini Flash and Mistral side-by-side
  would give empirical data on which handles Indian customer language better.

- **Streaming replies:** For a real-time support dashboard, streaming the reply
  token-by-token would feel more responsive.

---

## 5. Key Engineering Decisions

| Decision | Choice | Reason |
|---|---|---|
| Inference method | HF Inference API | Zero setup, no OOM risk, instant |
| Prompting style | Zero-shot with explicit format | No training data needed |
| JSON reliability | `safe_parse_json()` with regex fallback | Model output is not always perfectly clean |
| Step isolation | One prompt per step | Easier to debug and improve independently |
| Temperature | 0.2 for structured steps | Lower = more consistent JSON output |
