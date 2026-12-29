"""Defense in depth. Sanitized lines are still private."""
import re

SENSITIVE = re.compile(
    r"(?i)\b(?:authorization|password|passwd|token|secret|api[_-]?key|database_url)"
    r"""["']?\s*[:=]|\bbearer\s+|://[^/\s]+@|\b(?:gh[pousr]_|github_pat_|sk-|AKIA)"""
    r"|-----BEGIN .*PRIVATE KEY-----"
)


def sanitize(line):
    return "[redacted]" if SENSITIVE.search(line) else line
