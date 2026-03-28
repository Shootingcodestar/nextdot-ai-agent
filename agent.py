"""
Nextdot AI Engineering Internship — Round 1
Mini AI Agent: Classify → Extract → Reply → Explain

Model : mistralai/Mistral-7B-Instruct-v0.3 (HuggingFace Inference API)
Usage : python agent.py          → runs all 3 sample inputs
        python agent.py custom   → enter any custom message
"""

import os
import json
import re
import sys
from datetime import datetime
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()
HF_TOKEN = os.getenv("HF_TOKEN")
if not HF_TOKEN:
    sys.exit("[ERROR] HF_TOKEN not found. Add it to your .env file.")

MODEL_ID = "mistralai/Mistral-7B-Instruct-v0.3"
client   = InferenceClient(model=MODEL_ID, token=HF_TOKEN)


def build_classify_prompt(message):
    return f"""<s>[INST]
You are a customer support AI. Analyze the message and return ONLY valid JSON. No markdown, no explanation.
Classify "intent": one of [complaint, query, feedback, request]
Classify "sentiment": one of [positive, neutral, negative, urgent]
Message: """{message}"""
Return: {{"intent": "<intent>", "sentiment": "<sentiment>"}}
[/INST]"""


def build_extract_prompt(message, intent, sentiment):
    return f"""<s>[INST]
Extract structured fields from this customer message. Return ONLY valid JSON. No markdown, no explanation.
Fields: customer_name (string or null), issue_type (short phrase),
urgency_level (Low/Medium/High/Critical), recommended_action (one action).
Context — Intent: {intent} | Sentiment: {sentiment}
Message: """{message}"""
Return: {{"customer_name": "...", "issue_type": "...", "urgency_level": "...", "recommended_action": "..."}}
[/INST]"""


def build_reply_prompt(message, intent, sentiment,
                        customer_name, issue_type, urgency_level, recommended_action):
    name_clause = (
        f"Address them as {customer_name}."
        if customer_name and str(customer_name).lower() != "null"
        else "Customer name not provided."
    )
    tone_guide = {
        "urgent"  : "Be immediate, apologetic, action-oriented. No filler.",
        "negative": "Be empathetic, own the issue, offer clear resolution.",
        "neutral" : "Be professional, helpful, clear.",
        "positive": "Be warm, genuinely appreciative, forward-looking.",
    }.get(sentiment, "Be professional and helpful.")
    return f"""<s>[INST]
Write a professional customer support reply. Tone: {tone_guide}. {name_clause}
Issue: {issue_type}. Urgency: {urgency_level}. Action to convey: {recommended_action}.
Rules: 3-5 sentences max. No subject line. No generic templates. Be specific to this message.
Message: """{message}"""
[/INST]"""


def build_reasoning_prompt(message, intent, sentiment, urgency_level, customer_name):
    return f"""<s>[INST]
Explain the AI decisions made for this message in 2-3 sentences.
Applied: Intent={intent}, Sentiment={sentiment}, Urgency={urgency_level}, Name={customer_name}.
Answer: (1) Why this intent+sentiment? (2) Why this urgency? (3) Why this tone?
Message: """{message}"""
[/INST]"""


def safe_parse_json(raw):
    cleaned = re.sub(r"```(?:json)?", "", raw).strip()
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        print(f"  [WARN] JSON parse failed. Raw: {raw[:200]}")
        return {}


def call_model(prompt, max_new_tokens=512):
    try:
        return client.text_generation(
            prompt, max_new_tokens=max_new_tokens,
            temperature=0.2, repetition_penalty=1.1,
            do_sample=True, return_full_text=False
        ).strip()
    except Exception as e:
        print(f"  [ERROR] {e}")
        return ""


def run_pipeline(message, label="input"):
    print(f"\n{' '*55}\nProcessing: {label}\n{' '*55}")

    print("  [1/4] Classifying...")
    cls = safe_parse_json(call_model(build_classify_prompt(message), 80))
    intent, sentiment = cls.get("intent", "query"), cls.get("sentiment", "neutral")
    print(f"        Intent={intent} | Sentiment={sentiment}")

    print("  [2/4] Extracting...")
    ext = safe_parse_json(call_model(build_extract_prompt(message, intent, sentiment), 200))
    customer_name      = ext.get("customer_name", None)
    issue_type         = ext.get("issue_type", "General issue")
    urgency_level      = ext.get("urgency_level", "Medium")
    recommended_action = ext.get("recommended_action", "Investigate and follow up")
    print(f"        Name={customer_name} | Urgency={urgency_level}")

    print("  [3/4] Generating reply...")
    reply = call_model(build_reply_prompt(
        message, intent, sentiment, customer_name,
        issue_type, urgency_level, recommended_action), 300)

    print("  [4/4] Generating reasoning...")
    reasoning = call_model(build_reasoning_prompt(
        message, intent, sentiment, urgency_level, customer_name), 200)

    return {
        "label": label, "input_message": message,
        "step_1_classification": {"intent": intent, "sentiment": sentiment},
        "step_2_extraction": {
            "customer_name": customer_name, "issue_type": issue_type,
            "urgency_level": urgency_level, "recommended_action": recommended_action
        },
        "step_3_reply": reply,
        "step_4_reasoning": reasoning,
        "metadata": {"model": MODEL_ID, "timestamp": datetime.utcnow().isoformat() + "Z"}
    }


SAMPLE_INPUTS = {
    "A": ("i ordered the premium plan 3 weeks ago and STILL havent received any confirmation email or "
          "access. this is absolutely ridiculous. i paid Rs 4999 and nobody has responded to my 4 emails. "
          "if this isnt fixed today im disputing the charge with my bank. my name is Rohan Mehta and my "
          "order id is ORD-8821."),
    "B": ("hi I saw your AI tool on linkedin and I am curious how it works for small businesses? like do "
          "you guys offer any free trial or something? also can it work with whatsapp? just exploring "
          "options for now nothing urgent."),
    "C": ("Just wanted to say the onboarding session last Tuesday was really well done. Priya from your "
          "team was super helpful and patient. The tool is working great so far. Looking forward to the "
          "advanced features you mentioned. Keep it up!"),
}

if __name__ == "__main__":
    os.makedirs("outputs", exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "custom":
        print("Enter your message (blank line to finish):")
        lines = []
        while True:
            line = input()
            if not line:
                break
            lines.append(line)
        result = run_pipeline(" ".join(lines), "custom")
        with open("outputs/output_custom.json", "w") as f:
            json.dump(result, f, indent=2)
        print("Saved → outputs/output_custom.json")
    else:
        for key, msg in SAMPLE_INPUTS.items():
            result = run_pipeline(msg, f"Input_{key}")
            with open(f"outputs/output_{key}.json", "w") as f:
                json.dump(result, f, indent=2)
            print(f"Saved → outputs/output_{key}.json")
