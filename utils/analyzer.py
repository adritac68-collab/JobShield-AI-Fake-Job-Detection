
import re

PATTERNS = {
    "Requests registration or processing fees":
        r"registration fee|processing fee|upfront payment|pay to apply",

    "Requests a security deposit":
        r"security deposit|refundable deposit",

    "Promises guaranteed employment":
        r"guaranteed job|100% job guarantee",

    "Uses urgent recruitment language":
        r"limited seats|apply immediately|urgent hiring",

    "Promises unusually high earnings":
        r"earn\s*₹?\s*\d+|high income with no experience",

    "Offers a job without an interview":
        r"no interview required|direct selection"
}

def detect_patterns(text):
    findings = []

    for message, pattern in PATTERNS.items():
        if re.search(pattern, text, re.IGNORECASE):
            findings.append(message)

    return findings
