import re, json
from fastapi import HTTPException

PATTERNS = [
    (re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.I), "[PAN_REDACTED]"),
    (re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"), "[AADHAAR_REDACTED]"),
    (re.compile(r"\b[6-9]\d{9}\b"), "[PHONE_REDACTED]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[EMAIL_REDACTED]"),
]

def redact_text(text: str) -> str:
    for pattern, replacement in PATTERNS:
        text = pattern.sub(replacement, text)
    return text

def sanitize_messages(messages):
    clean = []
    for msg in messages:
        item = dict(msg)
        if isinstance(item.get("content"), str):
            item["content"] = redact_text(item["content"])
        clean.append(item)
    return clean

def enforce_blocked_topics(messages, blocked_topics_json):
    topics = json.loads(blocked_topics_json or "[]")
    content = " ".join(str(m.get("content", "")) for m in messages).lower()
    for topic in topics:
        if topic.lower() in content:
            raise HTTPException(403, detail={"error": "blocked_topic", "topic": topic})
