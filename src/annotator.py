"""
Module 4: Annotation Engine
============================
Automatically annotates tickets with structured labels:
- Category  : billing | technical | account | general
- Priority  : high | medium | low
- Sentiment : positive | neutral | negative
- Intent    : complaint | request | inquiry | feedback
"""

from textblob import TextBlob


# ─────────────────────────────────────────────
# CATEGORY KEYWORD RULES
# ─────────────────────────────────────────────
CATEGORY_KEYWORDS = {
    "billing": [
        "invoice", "charge", "charged", "payment", "refund", "bill", "billing",
        "subscription", "renew", "renewal", "price", "pricing", "cost", "fee",
        "receipt", "transaction", "paid", "money", "amount", "credit card",
        "paypal", "stripe", "bank", "debit", "coupon", "discount", "plan",
        "upgrade", "downgrade", "tax", "expire", "expiry"
    ],
    "technical": [
        "crash", "crashing", "error", "bug", "broken", "slow", "performance",
        "login", "api", "integration", "ssl", "certificate", "export", "import",
        "sync", "webhook", "notification", "app", "update", "install",
        "dashboard", "feature", "widget", "load", "timeout", "connection",
        "server", "database", "memory", "storage", "upload", "download",
        "android", "ios", "browser", "chrome", "firefox", "request"
    ],
    "account": [
        "account", "password", "reset", "username", "email", "profile",
        "suspended", "locked", "access", "permission", "team", "member",
        "2fa", "two-factor", "authentication", "login", "signup", "register",
        "delete", "gdpr", "data", "privacy", "security", "hacked", "suspicious"
    ],
    "general": [
        "question", "help", "support", "information", "hours", "contact",
        "feedback", "suggestion", "onboarding", "guide", "how to", "tutorial",
        "language", "translation", "pricing", "trial", "demo", "partner",
        "enterprise", "student", "academic", "discount", "white label",
        "order", "orders", "deliver", "delivered", "delivery", "tracking",
        "shipment", "item", "package", "arrived", "missing item", "arriv"
    ]
}

# ─────────────────────────────────────────────
# PRIORITY KEYWORD RULES
# ─────────────────────────────────────────────
HIGH_PRIORITY_KEYWORDS = [
    "urgent", "urgently", "asap", "immediately", "emergency", "critical",
    "cannot work", "team blocked", "data loss", "hacked", "suspended",
    "locked out", "all data missing", "escalation", "legal", "gdpr",
    "costing", "money", "immediately", "right now", "priority"
]

LOW_PRIORITY_KEYWORDS = [
    "suggestion", "feature request", "nice to have", "would be great",
    "when possible", "no rush", "just wondering", "curious", "someday",
    "whenever", "feedback", "dark mode", "white label", "student"
]

# ─────────────────────────────────────────────
# INTENT KEYWORD RULES
# ─────────────────────────────────────────────
INTENT_KEYWORDS = {
    "complaint": [
        "not working", "broken", "failed", "error", "wrong", "incorrect",
        "missing", "unacceptable", "annoyed", "frustrated", "angry",
        "issue", "problem", "stuck", "cannot", "doesnt work", "dont work",
        "disappointing", "terrible", "bad", "worst"
    ],
    "request": [
        "please", "can you", "could you", "i want", "i need", "i would like",
        "request", "asking", "help me", "assist", "refund", "delete",
        "add", "create", "enable", "disable", "change", "update my"
    ],
    "inquiry": [
        "how do", "how to", "what is", "when is", "where is", "is there",
        "does it", "do you", "can i", "is it possible", "question",
        "wondering", "curious", "information about", "tell me", "explain"
    ],
    "feedback": [
        "feedback", "suggestion", "feature request", "improvement",
        "would be great", "should add", "recommend", "love if",
        "wish you could", "nice if", "consider adding"
    ]
}


def detect_category(text: str) -> str:
    """
    Detect ticket category using keyword matching.
    Returns the category with the most keyword hits.
    """
    text_lower = text.lower()
    scores = {}

    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[category] = score

    best = max(scores, key=scores.get)
    # If no keywords matched at all, default to 'general'
    if scores[best] == 0:
        return "general"
    return best


def detect_priority(text: str) -> str:
    """
    Detect priority based on urgency keywords.
    - high   : urgent / emergency / critical words
    - low    : suggestion / feature-request words
    - medium : everything else
    """
    text_lower = text.lower()

    high_hits = sum(1 for kw in HIGH_PRIORITY_KEYWORDS if kw in text_lower)
    low_hits = sum(1 for kw in LOW_PRIORITY_KEYWORDS if kw in text_lower)

    if high_hits >= 2 or any(kw in text_lower for kw in ["emergency", "hacked", "data loss", "all data missing"]):
        return "high"
    elif high_hits == 1:
        return "high"
    elif low_hits >= 1 and high_hits == 0:
        return "low"
    else:
        return "medium"


def detect_sentiment(text: str) -> str:
    """
    Detect sentiment using TextBlob polarity score.
    - polarity > 0.1  : positive
    - polarity < -0.1 : negative
    - else            : neutral
    """
    if not text:
        return "neutral"

    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    if polarity > 0.1:
        return "positive"
    elif polarity < -0.1:
        return "negative"
    else:
        return "neutral"


def detect_intent(text: str) -> str:
    """
    Detect primary intent of the ticket using keyword matching.
    Returns intent with most hits.
    """
    text_lower = text.lower()
    scores = {}

    for intent, keywords in INTENT_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        scores[intent] = score

    best = max(scores, key=scores.get)
    if scores[best] == 0:
        return "inquiry"  # default
    return best


def annotate_ticket(text: str) -> dict:
    """
    Run all annotation tasks on a single cleaned ticket text.

    Returns:
        dict with:
            - category  : billing | technical | account | general
            - priority  : high | medium | low
            - sentiment : positive | neutral | negative
            - intent    : complaint | request | inquiry | feedback
            - polarity_score : float (raw TextBlob score)
    """
    if not text:
        return {
            "category": "general",
            "priority": "low",
            "sentiment": "neutral",
            "intent": "inquiry",
            "polarity_score": 0.0
        }

    blob = TextBlob(text)
    polarity = round(blob.sentiment.polarity, 4)

    return {
        "category": detect_category(text),
        "priority": detect_priority(text),
        "sentiment": detect_sentiment(text),
        "intent": detect_intent(text),
        "polarity_score": polarity
    }


if __name__ == "__main__":
    samples = [
        "i was charged twice on my invoice and need an immediate refund this is urgent",
        "would be great if you could add dark mode to the mobile app",
        "how do i export my data to csv format for my report"
    ]
    for s in samples:
        result = annotate_ticket(s)
        print(f"\nText     : {s[:60]}...")
        print(f"Category : {result['category']}")
        print(f"Priority : {result['priority']}")
        print(f"Sentiment: {result['sentiment']}")
        print(f"Intent   : {result['intent']}")
