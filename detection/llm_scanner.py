import re

# Semantic rule-based LLM-style reasoning layer
# Simulates what an LLM would reason about a line of code/log

ASSIGNMENT_PATTERNS = [
    r"(?i)(api_key|apikey|secret|token|password|passwd|pwd|access_key|private_key)\s*[=:]\s*.{6,}",
    r"(?i)(Authorization|X-API-Key|X-Auth-Token)\s*[=:]\s*.{6,}",
    r"(?i)export\s+(API|SECRET|KEY|TOKEN|PASSWORD)\w*\s*=\s*.{6,}",
    r"(?i)os\.environ\[.*(key|secret|token|password).*\]\s*=\s*.{4,}",
    r"(?i)config\[.*(key|secret|token|password).*\]\s*=\s*.{4,}",
]

CONTEXT_PATTERNS = [
    r"(?i)connecting\s+with\s+(key|token|secret|password)",
    r"(?i)auth(entication|orization)?\s+(token|key|secret)",
    r"(?i)using\s+(credentials|secrets|keys)",
    r"(?i)(login|signin|authenticate)\s+with",
    r"(?i)curl.*(-H|--header).*(Authorization|Bearer|Token)",
]

RISKY_VARIABLE_NAMES = [
    "prod_key", "production_secret", "live_token", "master_password",
    "root_password", "admin_key", "superuser", "db_pass", "db_password"
]

def scan_line(line: str):
    hits = []
    line_lower = line.lower()

    # Check assignment patterns
    for pattern in ASSIGNMENT_PATTERNS:
        if re.search(pattern, line):
            hits.append({
                "reason": "Credential assignment detected",
                "pattern": pattern,
                "confidence": "HIGH"
            })
            break

    # Check context patterns
    for pattern in CONTEXT_PATTERNS:
        if re.search(pattern, line):
            hits.append({
                "reason": "Credential usage context detected",
                "pattern": pattern,
                "confidence": "MEDIUM"
            })
            break

    # Check risky variable names
    for var in RISKY_VARIABLE_NAMES:
        if var in line_lower:
            hits.append({
                "reason": f"High-risk variable name '{var}' detected",
                "pattern": var,
                "confidence": "MEDIUM"
            })
            break

    # Check for inline credentials in URLs
    if re.search(r"https?://[^:]+:[^@]+@", line):
        hits.append({
            "reason": "Credentials embedded in URL",
            "pattern": "url_credentials",
            "confidence": "HIGH"
        })

    return hits
