import re

PATTERNS = {
    "AWS_ACCESS_KEY": r"AKIA[0-9A-Z]{16}",
    "AWS_SECRET_KEY": r"(?i)aws.{0,20}secret.{0,20}['\"][0-9a-zA-Z/+]{40}['\"]",
    "GITHUB_TOKEN": r"ghp_[0-9a-zA-Z]{36}",
    "GITHUB_OAUTH": r"gho_[0-9a-zA-Z]{36}",
    "SLACK_TOKEN": r"xox[baprs]-[0-9a-zA-Z\-]{10,48}",
    "GOOGLE_API_KEY": r"AIza[0-9A-Za-z\-_]{35}",
    "JWT_TOKEN": r"eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+",
    "PRIVATE_KEY": r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----",
    "PASSWORD_ASSIGN": r"(?i)(password|passwd|pwd|secret|token|api_key|apikey)\s*[=:]\s*['\"]?[^\s'\"]{6,}['\"]?",
    "DATABASE_URL": r"(?i)(postgres|mysql|mongodb|redis):\/\/[^\s]+:[^\s]+@[^\s]+",
    "STRIPE_KEY": r"sk_live_[0-9a-zA-Z]{24,}",
    "TWILIO_KEY": r"SK[0-9a-fA-F]{32}",
    "HEROKU_KEY": r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}",
    "BEARER_TOKEN": r"(?i)bearer\s+[a-zA-Z0-9\-_\.]{20,}",
    "BASIC_AUTH": r"(?i)authorization:\s*basic\s+[a-zA-Z0-9+/=]{10,}",
}

def scan_line(line: str):
    hits = []
    for cred_type, pattern in PATTERNS.items():
        match = re.search(pattern, line)
        if match:
            hits.append({
                "credential_type": cred_type,
                "matched_text": match.group(),
                "start": match.start(),
                "end": match.end()
            })
    return hits

def mask_text(text: str):
    masked = text
    for cred_type, pattern in PATTERNS.items():
        masked = re.sub(pattern, lambda m: m.group()[:4] + "*" * (len(m.group()) - 4), masked)
    return masked
