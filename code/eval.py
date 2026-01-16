import json

with open("triage_outputs.json", "r", encoding="utf-8") as f:
    results = json.load(f)

REQUIRED_KEYS = {
    "intent",
    "priority",
    "entities",
    "suggested_reply",
    "next_action",
}

GOLDEN_LABELS = {
    1: {"intent": "refund", "priority": "high"},
    2: {"intent": "delivery_issue", "priority": "high"},
    4: {"intent": "cancel_subscription", "priority": "medium"},
    8: {"intent": "bug_report", "priority": "urgent"},
    10: {"intent": "password_reset", "priority": "urgent"},
}

def score_suggested_reply(reply: str) -> int:
    score = 0

    if not reply or not reply.strip():
        return 0

    # Requirement 1: not empty + readable
    score += 1

    text = reply.lower()

    # Requirement 2: polite
    if any(word in text for word in ["sorry", "please", "thanks", "happy"]):
        score += 1

    # Requirement 3: relevant
    if any(
        word in text
        for word in [
            "refund",
            "delivery",
            "address",
            "cancel",
            "subscription",
            "coupon",
            "return",
            "invoice",
            "password",
            "reset",
            "data",
        ]
    ):
        score += 1

    # Requirement 4: acknowledges issue
    if any(
        word in text
        for word in ["help", "issue", "problem", "support", "look", "feel", "hear"]
    ):
        score += 1

    # Requirement 5: concise < 3 sentences
    if 1 <= reply.count(".") <= 3:
        score += 1

    return score


print("\nEVALUATION:")

eval_results = []

for idx, output in enumerate(results, start=1):
    if idx not in GOLDEN_LABELS:
        continue

    gold = GOLDEN_LABELS[idx]

    intent_match = int(output.get("intent") == gold["intent"])
    priority_match = int(output.get("priority") == gold["priority"])
    schema_valid = int(REQUIRED_KEYS.issubset(output.keys()))

    reply_quality = score_suggested_reply(output.get("suggested_reply", ""))

    total_score = (
        intent_match + priority_match + schema_valid + reply_quality
    )

    eval_results.append(
        {
            "message_id": idx,
            "intent_match": intent_match,
            "priority_match": priority_match,
            "schema_valid": schema_valid,
            "suggested_reply_quality": reply_quality,
            "total_score": total_score,
        }
    )

    print(f"\nMessage: {idx}")
    print("Intent match:", intent_match)
    print("Priority match:", priority_match)
    print("Schema valid:", schema_valid)
    print("Suggested reply quality:", reply_quality)
    print("Total score: ", total_score, "/ 8")

with open("evaluation_results.json", "w", encoding="utf-8") as f:
    json.dump(eval_results, f, indent=2)

print("\nSaved results to evaluation_results.json")