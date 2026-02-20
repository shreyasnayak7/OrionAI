import re

# =====================================================
# INTENT CLASSIFICATION
# =====================================================

def classify_intent(text: str):
    text = text.lower()

    if any(word in text for word in ["explain", "define", "what is"]):
        return "explanation"

    if any(word in text for word in ["implement", "code", "write a function"]):
        return "coding"

    if any(word in text for word in ["why", "reason", "analyze", "compare", "evaluate"]):
        return "analysis"

    return "general"


# =====================================================
# DOMAIN DETECTION (Scored + Confidence)
# =====================================================

def detect_domain(text: str):
    text = text.lower()

    domain_scores = {
        "computer_science": 0,
        "mathematics": 0,
        "programming": 0,
        "general": 0
    }

    keywords = {
        "computer_science": [
            "cache", "memory", "cpu", "binary",
            "architecture", "hierarchy", "latency",
            "throughput", "concurrency"
        ],
        "mathematics": [
            "equation", "integral", "matrix",
            "derivative", "theorem"
        ],
        "programming": [
            "python", "java", "algorithm",
            "function", "compile", "runtime"
        ]
    }

    for domain, words in keywords.items():
        for word in words:
            if word in text:
                domain_scores[domain] += 1

    if all(score == 0 for score in domain_scores.values()):
        domain_scores["general"] = 1

    best_domain = max(domain_scores, key=domain_scores.get)
    total = sum(domain_scores.values())

    confidence = domain_scores[best_domain] / total if total > 0 else 0.5

    return best_domain, round(confidence, 2)


# =====================================================
# COMPLEXITY SCORING (Improved Semantic Version)
# =====================================================

TECHNICAL_KEYWORDS = [
    "architecture", "tradeoff", "hierarchy", "optimization",
    "distributed", "compiler", "cache", "concurrency",
    "latency", "throughput", "scheduling", "protocol",
    "design", "algorithm", "complexity"
]

HIGH_LEVEL_VERBS = [
    "analyze", "compare", "evaluate",
    "design", "architect", "explain tradeoffs"
]


def score_complexity(text: str):
    text_lower = text.lower()
    score = 0

    # 1️⃣ Technical keyword signal (strong weight)
    for keyword in TECHNICAL_KEYWORDS:
        if keyword in text_lower:
            score += 3

    # 2️⃣ Conceptual / reasoning verbs
    for verb in HIGH_LEVEL_VERBS:
        if verb in text_lower:
            score += 3

    # 3️⃣ Structural signals
    word_count = len(text.split())
    question_depth = text.count("?")

    if word_count > 25:
        score += 1

    score += question_depth * 2

    # -------------------------
    # Thresholds (tuned)
    # -------------------------

    if score >= 6:
        return "high"
    elif score >= 3:
        return "medium"
    else:
        return "low"


# =====================================================
# MAIN ANALYZER
# =====================================================

def analyze_context(text: str):
    domain, confidence = detect_domain(text)

    return {
        "intent": classify_intent(text),
        "domain": domain,
        "domain_confidence": confidence,
        "complexity": score_complexity(text)
    }
