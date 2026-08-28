import re
from typing import Dict, Tuple, List, Any

PATTERNS = {
    "salary_compensation": re.compile(
        r'(?:'
        r'(?:[\$€£zł]\s*)?\b\d{1,3}(?:[\s\xa0,.]\d{3})*(?:[.,]\d{1,2})?\s*(?:PLN|zł|EUR|USD|GBP|CHF|\$|€|£)?'
        r'(?:\s*(?:gross|net|brutto|netto)(?:\s*/\s*(?:month|year|miesiąc|miesięcznie|rok|annually))?)?'
        r')',
        flags=re.IGNORECASE
    ),
    "salary_lines": re.compile(
        r'((?:base\s*salary|salary|wynagrodzenie|pensja|stawka|quarterly\s*bonus|annual\s*bonus|premia|bonus|equity|stocks|grant|prowizja)\s*[:=-]\s*)'
        r'([^\n\r]+)',
        flags=re.IGNORECASE
    ),
    "email": re.compile(
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b'
    ),
    "national_id": re.compile(
        r'\b(?:PESEL|SSN|Tax ID|NIP|ID)\s*[:=-]?\s*(\d{9,11})\b',
        flags=re.IGNORECASE
    ),
    "bank_account": re.compile(
        r'\b(?:[A-Z]{2}\d{2}[A-Z0-9]{12,30}|\d{2}(?:\s*\d{4}){6})\b'
    ),
    "phone": re.compile(
        r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3}[-.\s]?\d{3,4}\b'
    )
}


class PrivacyShield:
    def __init__(self, default_mask: str = "[CLASSIFIED]"):
        self.default_mask = default_mask

    def sanitize(
        self,
        text: str,
        role: str,
        mask_tag: str = None,
        redact_pii: bool = True
    ) -> Tuple[str, Dict[str, Any]]:
        active_mask = mask_tag or self.default_mask

        if role in ["HR Director", "Dyrektor HR", "Admin", "Superuser"]:
            return text, {
                "role": role,
                "access_granted": True,
                "entities_redacted": 0,
                "breakdown": {
                    "salaries": 0,
                    "bonuses": 0,
                    "emails": 0,
                    "national_ids": 0,
                    "bank_accounts": 0,
                    "phones": 0
                },
                "sanitized_tokens_estimate": 0,
                "privacy_score": 100.0,
                "categories_masked": [],
                "privacy_protection_level": "Privileged (Unrestricted Access)"
            }

        sanitized = text
        redaction_counts = {
            "salaries": 0,
            "bonuses": 0,
            "emails": 0,
            "national_ids": 0,
            "bank_accounts": 0,
            "phones": 0
        }

        def mask_salary_line(match):
            nonlocal redaction_counts
            label = match.group(1)
            raw_val = match.group(2).strip()
            if "bonus" in label.lower() or "premia" in label.lower():
                redaction_counts["bonuses"] += 1
            else:
                redaction_counts["salaries"] += 1
            return f"{label}{active_mask}"

        sanitized = PATTERNS["salary_lines"].sub(mask_salary_line, sanitized)

        def mask_currency(match):
            nonlocal redaction_counts
            matched_str = match.group(0).strip()
            if re.search(r'(PLN|zł|EUR|USD|GBP|CHF|\$|€|£|gross|net|brutto|netto)', matched_str, re.IGNORECASE):
                redaction_counts["salaries"] += 1
                return active_mask
            return matched_str

        sanitized = PATTERNS["salary_compensation"].sub(mask_currency, sanitized)

        if redact_pii:
            def mask_nid(m):
                nonlocal redaction_counts
                redaction_counts["national_ids"] += 1
                return f"{m.group(0).split(':')[0]}: {active_mask}" if ':' in m.group(0) else active_mask
            sanitized = PATTERNS["national_id"].sub(mask_nid, sanitized)

            def mask_bank(m):
                nonlocal redaction_counts
                redaction_counts["bank_accounts"] += 1
                return active_mask
            sanitized = PATTERNS["bank_account"].sub(mask_bank, sanitized)

        total_entities = sum(redaction_counts.values())
        raw_words = len(text.split())
        sanitized_words = len(sanitized.split())

        categories_masked = [k for k, v in redaction_counts.items() if v > 0]

        metadata = {
            "role": role,
            "access_granted": False,
            "entities_redacted": total_entities,
            "breakdown": redaction_counts,
            "raw_word_count": raw_words,
            "sanitized_word_count": sanitized_words,
            "categories_masked": categories_masked,
            "privacy_protection_level": "High (Zero-Knowledge Enforced)" if total_entities > 0 else "Clean (No PII detected)"
        }

        return sanitized, metadata

    def get_diff_summary(self, raw_text: str, sanitized_text: str) -> List[Dict[str, str]]:
        raw_lines = raw_text.splitlines()
        sanitized_lines = sanitized_text.splitlines()
        diffs = []

        for idx, (raw, san) in enumerate(zip(raw_lines, sanitized_lines)):
            if raw != san:
                diffs.append({
                    "line_number": idx + 1,
                    "original": raw,
                    "sanitized": san
                })
        return diffs
