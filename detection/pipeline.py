from detection import regex_scanner, ner_scanner, llm_scanner, confidence_scorer
from database.db_handler import save_detection, save_scan_history

def scan_file(filename: str, content: str, file_type: str):
    lines = content.splitlines()
    results = []
    high = medium = low = 0

    for line_no, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:
            continue

        regex_hits = regex_scanner.scan_line(line)
        ner_hits = ner_scanner.scan_line(line)
        llm_hits = llm_scanner.scan_line(line)

        if not regex_hits and not ner_hits and not llm_hits:
            continue

        score, risk_level = confidence_scorer.calculate_score(regex_hits, ner_hits, llm_hits)
        cred_type = confidence_scorer.get_credential_type(regex_hits, llm_hits)
        masked = regex_scanner.mask_text(line)

        detection = {
            "source_file": filename,
            "line_no": line_no,
            "detected_text": line[:120],
            "masked_text": masked[:120],
            "credential_type": cred_type,
            "regex_hit": 1 if regex_hits else 0,
            "ner_hit": 1 if ner_hits else 0,
            "llm_hit": 1 if llm_hits else 0,
            "risk_score": score,
            "risk_level": risk_level
        }

        save_detection(detection)
        results.append(detection)

        if risk_level == "HIGH":
            high += 1
        elif risk_level == "MEDIUM":
            medium += 1
        else:
            low += 1

    save_scan_history({
        "filename": filename,
        "file_type": file_type,
        "total_lines": len(lines),
        "threats_found": len(results),
        "high_risk": high,
        "medium_risk": medium,
        "low_risk": low
    })

    return {
        "filename": filename,
        "total_lines": len(lines),
        "threats_found": len(results),
        "high": high,
        "medium": medium,
        "low": low,
        "detections": results
    }
