import requests
import os
import json

API_URL = "https://api.groq.com/openai/v1/chat/completions"
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise RuntimeError("GROQ_API_KEY environment variable not set")

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

PROMPT_TEMPLATE = """
You are a support ticket triage system.

Return ONLY valid JSON matching EXACTLY this schema.
ALL keys must be present.

Schema:
{
  "intent": "refund|delivery_issue|address_change|cancel_subscription|coupon_issue|return_request|invoice_request|bug_report|data_request|password_reset|other",
  "priority": "low|medium|high|urgent",
  "entities": {
    "order_id": "string|null",
    "tracking_id": "string|null",
    "platform": "ios|android|web|unknown",
    "money_amount": "string|null",
    "coupon": "string|null"
  },
  "suggested_reply": "string (1-3 sentences, friendly)",
  "next_action": "string (what support should do internally)"
}

Rules:
- ALL entity keys must be present
- Use null if information is missing except platform (use "unknown" for platform if not present)
- Do NOT invent IDs, amounts, or coupons etc, only stick to what is provided in the input messages.

Message:
{message}
"""

def triage_message(message: str) -> dict:
    prompt = PROMPT_TEMPLATE.replace("{message}", message)

    payload = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": "You are a support ticket triage assistant. Your job is to analyze the given customer message and convert it into a valid JSON object that matches the provided schema exactly. You must output ONLY a valid JSON object matching the provided schema exactly. Do not include explanations, markdown, or any extra text."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0,
    }

    response = requests.post(API_URL, headers=HEADERS, json=payload)
    response.raise_for_status()

    response_json = response.json()
    content = response_json["choices"][0]["message"]["content"]
    print("\nRAW MODEL OUTPUT:")
    print(repr(content))
    return json.loads(content)

MESSAGES = [
    "Hey, I was charged twice for order #A1029. Can you refund one?",
    "My package says delivered but I didn’t get it. Tracking: 7891…",
    "Need to change shipping address for order 44321 ASAP",
    "I want to cancel my subscription effective immediately",
    "Discount code HELIO10 not working on checkout",
    "Can I return this? I opened it once.",
    "Invoice/GST bill needed for last month orders",
    "App is crashing when I click ‘Pay now’ on iOS",
    "Where can I download my data? GDPR request.",
    "I forgot my password and reset link isn’t coming",
]

results = []

for i, msg in enumerate(MESSAGES, start=1):
    print(f"\nMessage{i}:")
    print(msg)

    result = triage_message(msg)
    results.append(result)

    print(json.dumps(result, indent=2))

with open("triage_outputs.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print("\nSaved results to triage_outputs.json")