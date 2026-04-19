import re

# Rule-based NER without requiring heavy ML models
# Simulates Named Entity Recognition for credential-like tokens

CREDENTIAL_KEYWORDS = [
    "key", "token", "secret", "password", "passwd", "pwd", "credential",
    "auth", "api_key", "apikey", "access_key", "private_key", "client_secret",
    "client_id", "bearer", "authorization", "session", "cookie", "cert"
]

HIGH_ENTROPY_PATTERN = re.compile(r"[a-zA-Z0-9+/=_\-]{20,}")

def calculate_entropy(text: str) -> float:
    import math
    if not text:
        return 0
    freq = {}
    for c in text:
        freq[c] = freq.get(c, 0) + 1
    entropy = -sum((f / len(text)) * math.log2(f / len(text)) for f in freq.values())
    return round(entropy, 2)

def scan_line(line: str):
    hits = []
    line_lower = line.lower()

    # Check if line contains credential keywords
    keyword_found = any(kw in line_lower for kw in CREDENTIAL_KEYWORDS)

    if keyword_found:
        # Look for high-entropy strings on the same line
        tokens = HIGH_ENTROPY_PATTERN.findall(line)
        for token in tokens:
            entropy = calculate_entropy(token)
            if entropy > 3.5 and len(token) >= 16:
                hits.append({
                    "token": token,
                    "entropy": entropy,
                    "keyword_context": True
                })

    # Also flag standalone high-entropy long strings (possible encoded secrets)
    if not keyword_found:
        tokens = HIGH_ENTROPY_PATTERN.findall(line)
        for token in tokens:
            entropy = calculate_entropy(token)
            if entropy > 4.2 and len(token) >= 24:
                hits.append({
                    "token": token,
                    "entropy": entropy,
                    "keyword_context": False
                })

    return hits
