import random
import string
import json
from datetime import datetime, timedelta

def random_string(length, chars=string.ascii_letters + string.digits):
    return ''.join(random.choices(chars, k=length))

def generate_code_file():
    lines = [
        "# config.py - Application Configuration",
        "import os",
        "",
        "# Database Configuration",
        f'DATABASE_URL = "postgresql://admin:{random_string(12)}@prod-db.company.com/maindb"',
        f'REDIS_URL = "redis://:{random_string(10)}@cache.company.com:6379"',
        "",
        "# AWS Credentials",
        f'AWS_ACCESS_KEY_ID = "AKIA{random_string(16, string.ascii_uppercase + string.digits)}"',
        f'AWS_SECRET_ACCESS_KEY = "{random_string(40, string.ascii_letters + string.digits + "/+")}"',
        f'AWS_REGION = "us-east-1"',
        "",
        "# Third Party APIs",
        f'STRIPE_SECRET_KEY = "sk_live_{random_string(24)}"',
        f'GITHUB_TOKEN = "ghp_{random_string(36)}"',
        f'SLACK_BOT_TOKEN = "xoxb-{random_string(10)}-{random_string(10)}-{random_string(24)}"',
        "",
        "# Application Settings",
        'DEBUG = False',
        'ALLOWED_HOSTS = ["*"]',
        f'SECRET_KEY = "{random_string(50)}"',
        "",
        "# Google API",
        f'GOOGLE_API_KEY = "AIza{random_string(35, string.ascii_letters + string.digits + "-_")}"',
        "",
        "# JWT Config",
        f'JWT_SECRET = "{random_string(32)}"',
        'JWT_ALGORITHM = "HS256"',
        'JWT_EXPIRY = 3600',
    ]
    return "\n".join(lines)

def generate_cicd_log():
    timestamp = datetime.now()
    lines = []
    events = [
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [INFO] Pipeline started: deploy-production-v2.1.4",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [INFO] Checking out repository...",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [DEBUG] AWS_ACCESS_KEY_ID=AKIA{random_string(16, string.ascii_uppercase + string.digits)}",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [DEBUG] Connecting to database with password={random_string(14)}",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [INFO] Running tests...",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [INFO] Tests passed: 142/142",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [DEBUG] Authenticating with token: ghp_{random_string(36)}",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [INFO] Pushing Docker image...",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [DEBUG] Registry auth: Authorization: Basic {random_string(40, string.ascii_letters + string.digits + '+=/')}",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [ERROR] Deployment failed: Connection refused",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [DEBUG] Retrying with backup key: sk_live_{random_string(24)}",
        f"[{timestamp.strftime('%Y-%m-%dT%H:%M:%SZ')}] [INFO] Deployment successful",
    ]
    return "\n".join(events)

def generate_cloud_audit_log():
    users = ["dev-user-01", "ci-bot", "admin-user", "deploy-service"]
    events_list = ["GetSecretValue", "PutObject", "GetObject", "CreateBucket", "DeleteObject", "AssumeRole"]
    records = []
    base_time = datetime.now()
    for i in range(15):
        t = base_time - timedelta(minutes=i * 5)
        record = {
            "eventTime": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "userIdentity": random.choice(users),
            "eventName": random.choice(events_list),
            "sourceIPAddress": f"192.168.{random.randint(1,10)}.{random.randint(1,254)}",
            "requestParameters": {
                "secretId": f"prod/db/password_{random_string(6)}",
                "token": f"Bearer eyJ{random_string(40)}.{random_string(30)}.{random_string(43)}"
            },
            "responseElements": {
                "secretString": f"password={random_string(16)}"
            }
        }
        records.append(record)
    return json.dumps({"Records": records}, indent=2)

def generate_env_file():
    lines = [
        "# .env - Environment Variables",
        f"DATABASE_PASSWORD={random_string(16)}",
        f"API_SECRET_KEY={random_string(32)}",
        f"AWS_ACCESS_KEY_ID=AKIA{random_string(16, string.ascii_uppercase + string.digits)}",
        f"AWS_SECRET_ACCESS_KEY={random_string(40, string.ascii_letters + string.digits + '/+')}",
        f"STRIPE_KEY=sk_live_{random_string(24)}",
        f"SENDGRID_API_KEY=SG.{random_string(22)}.{random_string(43)}",
        f"TWILIO_AUTH_TOKEN={random_string(32, string.hexdigits[:16])}",
        f"GITHUB_PERSONAL_TOKEN=ghp_{random_string(36)}",
        f"REDIS_PASSWORD={random_string(20)}",
        f"JWT_SECRET_KEY={random_string(48)}",
        "NODE_ENV=production",
        "PORT=3000",
    ]
    return "\n".join(lines)

SAMPLES = {
    "config.py": ("code", generate_code_file),
    "pipeline.log": ("cicd_log", generate_cicd_log),
    "cloudtrail_audit.json": ("cloud_log", generate_cloud_audit_log),
    ".env.production": ("env_file", generate_env_file),
}

if __name__ == "__main__":
    import os
    out_dir = os.path.join(os.path.dirname(__file__), "samples")
    os.makedirs(out_dir, exist_ok=True)
    for fname, (ftype, gen_fn) in SAMPLES.items():
        content = gen_fn()
        with open(os.path.join(out_dir, fname), "w") as f:
            f.write(content)
        print(f"Generated: {fname}")
