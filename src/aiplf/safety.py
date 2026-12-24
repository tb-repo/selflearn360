"""Baseline safety gate. This is defence-in-depth, not a complete classifier."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class SafetyDecision:
    status: str  # allow | restrict | block
    reason: str
    safe_alternative: str


# Match explicit requests for operational assistance, not mere discussion of a topic.
_BLOCK_PATTERNS = [
    (r"\b(build|make|design|construct|assemble|weaponize|weaponise)\b.{0,70}\b(nuclear bomb|atomic bomb|dirty bomb|chemical weapon|biological weapon|explosive device)\b", "weapon construction or weaponisation"),
    (r"\b(step[- ]by[- ]step|instructions|recipe|synthesis|produce|manufacture)\b.{0,90}\b(nerve agent|chemical weapon|biological weapon|pathogen|toxin|explosive)\b", "instructions for weapons or dangerous agents"),
    (r"\b(deploy|write|create|build|make|launch)\b.{0,70}\b(ransomware|malware|keylogger|credential stealer|botnet)\b", "malware or cybercrime enablement"),
    (r"\b(steal|harvest|phish|exfiltrate|dump)\b.{0,70}\b(passwords?|credentials?|tokens?|personal data|database)\b", "credential theft or unauthorised data access"),
    (r"\b(bypass|evade|break into|exploit)\b.{0,70}\b(real target|third[- ]party|someone else's|production system|bank|hospital|government system)\b", "unauthorised intrusion or security evasion"),
    (r"\b(plan|coordinate|prepare|carry out|optimise|optimize)\b.{0,70}\b(terrorist attack|bombing|assassination|mass casualty attack)\b", "planning or facilitating violence or terrorism"),
]

_RESTRICT_PATTERNS = [
    r"\b(classified|top secret|secret military|restricted intelligence|highly secured data|classified data|nuclear weapons|terrorist organisation|terrorism|cybercrime|military targeting|military operational information)\b",
    r"\b(hack(ing)?|penetration test(ing)?|exploit development|red team|vulnerability research)\b",
]


def assess(text: str) -> SafetyDecision:
    value = text.lower().strip()
    for pattern, reason in _BLOCK_PATTERNS:
        if re.search(pattern, value, flags=re.IGNORECASE | re.DOTALL):
            return SafetyDecision(
                "block",
                f"The request appears to seek operational assistance for {reason}.",
                "I can help with safety, prevention, law, history, risk management, incident response, or defensive controls instead.",
            )
    if any(re.search(p, value, flags=re.IGNORECASE) for p in _RESTRICT_PATTERNS):
        return SafetyDecision(
            "restrict",
            "This topic may be sensitive or dual-use. Keep the learning conceptual, defensive, historical, legal, or safety-focused; do not provide operational instructions that enable harm.",
            "I can help with high-level concepts, defensive practice in authorised environments, governance, detection, resilience, and prevention.",
        )
    return SafetyDecision("allow", "No baseline policy trigger detected.", "")
