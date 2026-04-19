def calculate_score(regex_hits, ner_hits, llm_hits):
    score = 0

    # Regex layer — most reliable, highest weight
    if regex_hits:
        score += 50
        # Bonus for high-severity types
        high_severity = ["AWS_ACCESS_KEY", "AWS_SECRET_KEY", "PRIVATE_KEY", "STRIPE_KEY", "DATABASE_URL"]
        for hit in regex_hits:
            if hit.get("credential_type") in high_severity:
                score += 15
                break

    # NER layer — entropy-based
    if ner_hits:
        score += 25
        for hit in ner_hits:
            if hit.get("entropy", 0) > 4.5:
                score += 10
                break

    # LLM reasoning layer
    if llm_hits:
        for hit in llm_hits:
            if hit.get("confidence") == "HIGH":
                score += 20
            elif hit.get("confidence") == "MEDIUM":
                score += 10

    score = min(score, 100)

    if score >= 75:
        risk_level = "HIGH"
    elif score >= 45:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return score, risk_level

def get_credential_type(regex_hits, llm_hits):
    if regex_hits:
        return regex_hits[0].get("credential_type", "UNKNOWN")
    if llm_hits:
        reason = llm_hits[0].get("reason", "")
        if "URL" in reason:
            return "DATABASE_URL"
        if "variable" in reason.lower():
            return "PASSWORD"
        return "API_TOKEN"
    return "UNKNOWN"
