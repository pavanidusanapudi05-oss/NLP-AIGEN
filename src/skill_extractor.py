"""
Skill Extractor Module
Extracts technical and soft skills from resume and job description text
using boundary-aware regex, taxonomy matching, alias resolution, and n-gram phrase detection.
"""

import re
from typing import Dict, List, Set, Any, Tuple
from collections import Counter

try:
    from src.skills_db import (
        SKILL_TAXONOMY,
        SKILL_ALIASES,
        get_all_canonical_skills,
        get_skill_category_mapping,
    )
    from src.text_preprocessing import clean_text
except (ImportError, ModuleNotFoundError):
    from skills_db import (
        SKILL_TAXONOMY,
        SKILL_ALIASES,
        get_all_canonical_skills,
        get_skill_category_mapping,
    )
    from text_preprocessing import clean_text

# Precomputed sets and mappings for high performance
CANONICAL_SKILLS = get_all_canonical_skills()
CATEGORY_MAPPING = get_skill_category_mapping()

# Skills that require strict uppercase or case-sensitive matching to avoid false positives
CASE_SENSITIVE_SKILLS = {
    "C": r"(?<![a-zA-Z0-9\+\#])C(?![a-zA-Z0-9\+\#])",
    "R": r"(?<![a-zA-Z0-9\+\#])R(?![a-zA-Z0-9\+\#])",
    "Go": r"\b(?:Go|Golang)\b",
    "IT": r"\bIT\b",
    "AI": r"\bAI\b",
    "ML": r"\bML\b",
    "QA": r"\bQA\b",
    "IP": r"\bIP\b",
    "UI": r"\bUI\b",
    "UX": r"\bUX\b",
    "NLP": r"\bNLP\b",
    "RAG": r"\bRAG\b",
    "LLM": r"\bLLM\b",
    "LLMs": r"\bLLMs\b",
    "BERT": r"\bBERT\b",
    "IAM": r"\bIAM\b",
    "JWT": r"\bJWT\b",
    "SAML": r"\bSAML\b",
    "SOC": r"\bSOC\b",
    "SIEM": r"\bSIEM\b",
    "OWASP": r"\bOWASP\b",
}

# Special regex patterns for symbols and compound terms
SPECIAL_PATTERN_MAP = {
    "C++": r"(?<![a-zA-Z0-9])C\+\+(?![a-zA-Z0-9\+])",
    "C#": r"(?<![a-zA-Z0-9])C\#(?![a-zA-Z0-9\#])|\bC-sharp\b",
    ".NET Core": r"(?<![a-zA-Z0-9])\.NET\s*Core\b",
    ".NET": r"(?<![a-zA-Z0-9])\.NET\b|\bdot\s*net\b",
    "Node.js": r"\bNode(?:\.js|js)?\b",
    "React": r"\bReact(?:\.js|js)?\b",
    "Vue.js": r"\bVue(?:\.js|js)?\b",
    "Next.js": r"\bNext(?:\.js|js)?\b",
    "Nuxt.js": r"\bNuxt(?:\.js|js)?\b",
    "Express.js": r"\bExpress(?:\.js|js)?\b",
    "CI/CD": r"\bCI\s*[\/\-]?\s*CD\b|\bContinuous\s+Integration\s*(?:\/|\band\b)?\s*Continuous\s+Deployment\b",
    "REST APIs": r"\bREST(?:ful)?\s*(?:APIs?|web\s*services?)?\b",
    "Scikit-Learn": r"\b(?:Scikit[\s\-_]*Learn|sklearn)\b",
    "A/B Testing": r"\bA\/B\s*Testing\b|\bAB\s*Testing\b",
    "TCP/IP": r"\bTCP\/IP\b",
    "Large Language Models": r"\bLarge\s+Language\s+Models?\b|\bLLMs?\b",
    "Natural Language Processing": r"\bNatural\s+Language\s+Processing\b|\bNLP\b",
    "RAG": r"\bRetrieval\s+Augmented\s+Generation\b|\bRAG\b",
    "AWS": r"\bAmazon\s+Web\s+Services\b|\bAWS\b",
    "GCP": r"\bGoogle\s+Cloud(?:\s+Platform)?\b|\bGCP\b",
    "Azure": r"\b(?:Microsoft\s+)?Azure\b",
    "PostgreSQL": r"\bPostgres(?:QL)?\b",
    "MongoDB": r"\bMongo(?:DB)?\b",
    "Kubernetes": r"\bKubernetes\b|\bk8s\b",
}


def _build_skill_regex_patterns() -> List[Tuple[str, re.Pattern, str]]:
    """
    Pre-compile regular expressions for all skills to optimize extraction speed.
    Returns list of (Canonical_Name, Compiled_Regex, Category).
    """
    compiled = []

    # 1. Add Special patterns
    for skill_name, pattern_str in SPECIAL_PATTERN_MAP.items():
        cat = CATEGORY_MAPPING.get(skill_name.lower(), "Technical Skills")
        compiled.append((skill_name, re.compile(pattern_str, re.IGNORECASE), cat))

    # 2. Add Case-sensitive patterns
    for skill_name, pattern_str in CASE_SENSITIVE_SKILLS.items():
        if skill_name not in SPECIAL_PATTERN_MAP:
            cat = CATEGORY_MAPPING.get(skill_name.lower(), "Technical Skills")
            compiled.append((skill_name, re.compile(pattern_str), cat))

    # 3. Add all remaining canonical skills
    handled = set(SPECIAL_PATTERN_MAP.keys()) | set(CASE_SENSITIVE_SKILLS.keys())

    for skill in CANONICAL_SKILLS:
        if skill in handled:
            continue
        cat = CATEGORY_MAPPING.get(skill.lower(), "Other Skills")
        # Escape any special characters and construct boundary regex
        escaped = re.escape(skill)
        pat = re.compile(rf"\b{escaped}\b", re.IGNORECASE)
        compiled.append((skill, pat, cat))

    # 4. Add aliases that map to canonical names
    for alias, canonical in SKILL_ALIASES.items():
        if alias.lower() == canonical.lower():
            continue
        cat = CATEGORY_MAPPING.get(canonical.lower(), "Other Skills")
        escaped = re.escape(alias)
        pat = re.compile(rf"\b{escaped}\b", re.IGNORECASE)
        compiled.append((canonical, pat, cat))

    return compiled


COMPILED_SKILL_PATTERNS = _build_skill_regex_patterns()


def extract_skills(text: str) -> Dict[str, Any]:
    """
    Extract all recognized skills from input text with counts and category grouping.

    Args:
        text: Raw or lightly cleaned text from resume or job description.

    Returns:
        Dictionary containing:
        - 'skills': List of unique canonical skill names detected.
        - 'categorized_skills': Dict of Category -> List of detected skills.
        - 'skill_counts': Dict of Skill -> Number of occurrences.
        - 'total_skills_found': Total count of unique skills found.
    """
    if not text or not isinstance(text, str):
        return {
            "skills": [],
            "categorized_skills": {},
            "skill_counts": {},
            "total_skills_found": 0
        }

    detected_counts: Counter = Counter()
    detected_categories: Dict[str, str] = {}

    for canonical_name, pattern, category in COMPILED_SKILL_PATTERNS:
        matches = pattern.findall(text)
        if matches:
            detected_counts[canonical_name] += len(matches)
            detected_categories[canonical_name] = category

    # Organize by category
    categorized: Dict[str, List[str]] = {}
    for cat_name in SKILL_TAXONOMY.keys():
        categorized[cat_name] = []

    categorized["Other Skills"] = []

    for skill in sorted(detected_counts.keys()):
        cat = detected_categories.get(skill, "Other Skills")
        if cat not in categorized:
            categorized[cat] = []
        categorized[cat].append(skill)

    # Clean out empty categories
    categorized = {k: v for k, v in categorized.items() if len(v) > 0}

    unique_skills = sorted(list(detected_counts.keys()))

    return {
        "skills": unique_skills,
        "categorized_skills": categorized,
        "skill_counts": dict(detected_counts),
        "total_skills_found": len(unique_skills)
    }


def extract_skills_from_sections(sections: Dict[str, str]) -> Dict[str, Any]:
    """
    Extract skills partitioned by detected resume sections (e.g. Skills vs Experience).
    """
    section_results = {}
    aggregated_counts = Counter()

    for sec_name, sec_text in sections.items():
        res = extract_skills(sec_text)
        section_results[sec_name] = res["skills"]
        aggregated_counts.update(res["skill_counts"])

    return {
        "section_skills": section_results,
        "aggregated_counts": dict(aggregated_counts)
    }
