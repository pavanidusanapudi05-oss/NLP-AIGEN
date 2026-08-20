"""
Recommendations & Insights Engine
Provides actionable ATS improvement suggestions, keyword frequency comparisons,
and best-fit job role recommendations.
"""

import re
from typing import Dict, List, Any, Tuple
from collections import Counter

try:
    from src.skills_db import JOB_ROLE_PROFILES, get_skill_category_mapping
    from src.text_preprocessing import clean_text, tokenize, remove_stopwords
    from src.skill_extractor import extract_skills
except (ImportError, ModuleNotFoundError):
    from skills_db import JOB_ROLE_PROFILES, get_skill_category_mapping
    from text_preprocessing import clean_text, tokenize, remove_stopwords
    from skill_extractor import extract_skills

CATEGORY_MAP = get_skill_category_mapping()

# Strong action verbs for ATS and engineering resumes
STRONG_ACTION_VERBS = [
    "accelerated", "accomplished", "achieved", "administered", "analyzed", "architected",
    "automated", "built", "centralized", "championed", "collaborated", "configured",
    "constructed", "consolidated", "containerized", "created", "decreased", "delivered",
    "deployed", "designed", "developed", "devised", "diminished", "directed", "discovered",
    "documented", "doubled", "drove", "engineered", "enhanced", "established", "evaluated",
    "executed", "expanded", "expedited", "formulated", "founded", "generated", "guided",
    "implemented", "improved", "increased", "initiated", "innovated", "installed", "integrated",
    "launched", "led", "leveraged", "maintained", "managed", "maximized", "mentored",
    "migrated", "minimized", "modeled", "modernized", "monitored", "negotiated", "optimized",
    "orchestrated", "overhauled", "oversaw", "pioneered", "planned", "produced", "programmed",
    "reduced", "refactored", "resolved", "restructured", "revamped", "saved", "scaled",
    "simplified", "spearheaded", "standardized", "streamlined", "structured", "surpassed",
    "transformed", "troubleshot", "unified", "upgraded", "validated", "yielded"
]


def analyze_action_verbs(text: str) -> Dict[str, Any]:
    """
    Detect strong action verbs in the resume text and provide verb strength score.
    """
    text_lower = text.lower()
    found_verbs = []
    for verb in STRONG_ACTION_VERBS:
        if re.search(rf"\b{verb}\b", text_lower):
            found_verbs.append(verb)

    score = min(100, int((len(found_verbs) / 10) * 100))

    return {
        "found_verbs": sorted(list(set(found_verbs))),
        "verb_count": len(found_verbs),
        "strength_score": score,
        "is_strong": len(found_verbs) >= 6
    }


def analyze_quantifiable_metrics(text: str) -> Dict[str, Any]:
    """
    Check if the resume contains quantifiable results (%, $, multipliers, numbers).
    """
    # Patterns for metrics: 30%, $100k, 2x, 500+ users, 10ms, etc.
    metric_patterns = [
        r"\b\d+\s*%",                         # 45%, 10 %
        r"\$\s*\d+(?:[\.,]\d+)?[kKmMbB]?",    # $50k, $1.2M, $500
        r"\b\d+x\b",                          # 2x, 10x
        r"\b\d+(?:\.\d+)?\s*(?:ms|sec|hours|days|weeks|months|years)\b",  # time metrics
        r"\b\d+(?:\.\d+)?\s*(?:GB|TB|PB|MB|users|clients|requests|transactions)\b", # volume
        r"\b\d{2,}\b"                         # any 2+ digit numbers
    ]

    combined_regex = re.compile("|".join(metric_patterns), re.IGNORECASE)
    matches = combined_regex.findall(text)

    score = min(100, int((len(matches) / 6) * 100))

    return {
        "has_metrics": len(matches) > 0,
        "metric_count": len(matches),
        "score": score,
        "is_sufficient": len(matches) >= 4
    }


def analyze_keyword_frequencies(resume_text: str, jd_text: str, top_n: int = 15) -> List[Dict[str, Any]]:
    """
    Compare frequency of top meaningful terms in Job Description vs Resume.
    """
    jd_clean = clean_text(jd_text, lowercase=True)
    res_clean = clean_text(resume_text, lowercase=True)

    jd_tokens = remove_stopwords(tokenize(jd_clean))
    res_tokens = remove_stopwords(tokenize(res_clean))

    # Filter out single character tokens
    jd_tokens = [t for t in jd_tokens if len(t) > 2]
    res_tokens = [t for t in res_tokens if len(t) > 2]

    jd_counter = Counter(jd_tokens)
    res_counter = Counter(res_tokens)

    top_jd_words = jd_counter.most_common(top_n)

    results = []
    for word, jd_freq in top_jd_words:
        res_freq = res_counter.get(word, 0)
        results.append({
            "keyword": word,
            "jd_frequency": jd_freq,
            "resume_frequency": res_freq,
            "status": "Present" if res_freq > 0 else "Missing"
        })

    return results


def generate_improvement_suggestions(
    resume_text: str,
    jd_text: str,
    match_analysis: Dict[str, Any],
    detected_sections: Dict[str, str] = None
) -> List[Dict[str, Any]]:
    """
    Generate tailored, actionable ATS resume improvement suggestions.

    Args:
        resume_text: Extracted resume text.
        jd_text: Job description text.
        match_analysis: Results from calculate_match_analysis.
        detected_sections: Sections detected during PDF parsing.

    Returns:
        List of suggestion items with category, priority, and recommendation text.
    """
    suggestions = []
    skill_metrics = match_analysis.get("skill_metrics", {})
    missing_skills = skill_metrics.get("missing_skills", [])
    overall_score = match_analysis.get("overall_score", 0)

    # 1. Missing Critical Skills
    if missing_skills:
        # Categorize missing skills
        tech_missing = []
        soft_missing = []
        for s in missing_skills:
            cat = CATEGORY_MAP.get(s.lower(), "Technical Skills")
            if "Soft" in cat or "Leadership" in cat:
                soft_missing.append(s)
            else:
                tech_missing.append(s)

        if tech_missing:
            top_tech = tech_missing[:8]
            suggestions.append({
                "category": "Hard Skills & Tech Stack",
                "priority": "High",
                "title": f"Integrate {len(top_tech)} High-Priority Technical Skills",
                "description": f"The job description explicitly mentions technical skills that are missing from your resume: **{', '.join(top_tech)}**. If you have experience with these, incorporate them into your Skills and Experience bullet points.",
                "type": "skills"
            })

        if soft_missing:
            suggestions.append({
                "category": "Methodologies & Soft Skills",
                "priority": "Medium",
                "title": "Highlight Key Methodologies & Collaboration Skills",
                "description": f"Consider demonstrating competencies such as: **{', '.join(soft_missing[:5])}** by linking them to project outcomes.",
                "type": "soft_skills"
            })

    # 2. Section Completeness Check
    if detected_sections is not None:
        standard_sections = ["Summary", "Experience", "Skills", "Education", "Projects"]
        missing_sections = [sec for sec in standard_sections if sec not in detected_sections]
        if missing_sections:
            suggestions.append({
                "category": "Resume Structure",
                "priority": "Medium",
                "title": f"Add Missing Resume Section(s): {', '.join(missing_sections)}",
                "description": f"Standard ATS parsers search for explicit section headers. Ensure your resume contains clear headings for: **{', '.join(missing_sections)}**.",
                "type": "structure"
            })

    # 3. Action Verb Analysis
    verb_analysis = analyze_action_verbs(resume_text)
    if not verb_analysis["is_strong"]:
        suggestions.append({
            "category": "Impact & Phrasing",
            "priority": "Medium",
            "title": "Strengthen Experience with Action-Oriented Verbs",
            "description": f"Only {verb_analysis['verb_count']} strong action verbs were identified. Begin each bullet point with decisive verbs like *Architected, Engineered, Automated, Spearheaded, Optimized, Scaled* instead of passive phrases like *'Responsible for'*.",
            "type": "action_verbs"
        })

    # 4. Quantifiable Impact Analysis
    metric_analysis = analyze_quantifiable_metrics(resume_text)
    if not metric_analysis["is_sufficient"]:
        suggestions.append({
            "category": "Quantifiable Achievements",
            "priority": "High",
            "title": "Add Measurable Metrics, Percentages, and Business Impact",
            "description": "Recruiters and hiring managers prioritize data-backed impact. Add specific metrics (e.g. *'Reduced API response time by 40%'*, *'Automated pipeline saving 15 engineering hours/week'*, *'Scaled service to 500k monthly active users'*).",
            "type": "metrics"
        })

    # 5. Keyword Density & Context
    keyword_metrics = match_analysis.get("keyword_metrics", {})
    missing_kw = keyword_metrics.get("missing_keywords", [])
    if missing_kw:
        top_missing_kw = [k for k in missing_kw if len(k) > 3][:6]
        if top_missing_kw:
            suggestions.append({
                "category": "ATS Keyword Optimization",
                "priority": "Low",
                "title": "Natural Keyword Alignment",
                "description": f"Ensure your summary and project descriptions naturally weave in key industry terminology found in the JD: **{', '.join(top_missing_kw)}**.",
                "type": "keywords"
            })

    # 6. Overall Match Assessment
    if overall_score >= 80:
        suggestions.append({
            "category": "Readiness",
            "priority": "Low",
            "title": "Strong Profile Alignment",
            "description": "Your resume has high alignment with the target role. Perform a final proofread for formatting consistency and tailor your cover letter around your matched competencies.",
            "type": "readiness"
        })

    return suggestions


def recommend_job_roles(resume_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """
    Match candidate's extracted skills against industry job role benchmark profiles.

    Args:
        resume_text: Extracted resume text.
        top_k: Number of top fitting roles to return.

    Returns:
        List of ranked role dictionaries with fit percentage, matched core skills,
        and recommended skills to acquire.
    """
    skill_res = extract_skills(resume_text)
    candidate_skills = set(skill_res["skills"])

    if not candidate_skills:
        return []

    role_scores = []

    for role_name, profile in JOB_ROLE_PROFILES.items():
        core_set = set(profile["core_skills"])
        sec_set = set(profile["secondary_skills"])

        matched_core = candidate_skills.intersection(core_set)
        missing_core = core_set.difference(candidate_skills)

        matched_sec = candidate_skills.intersection(sec_set)
        missing_sec = sec_set.difference(candidate_skills)

        core_score = (len(matched_core) / len(core_set)) if len(core_set) > 0 else 0
        sec_score = (len(matched_sec) / len(sec_set)) if len(sec_set) > 0 else 0

        # Weighted: 75% core requirements + 25% secondary bonuses
        fit_score = round((0.75 * core_score + 0.25 * sec_score) * 100, 1)

        role_scores.append({
            "role": role_name,
            "description": profile["description"],
            "fit_score": fit_score,
            "matched_core_skills": sorted(list(matched_core)),
            "matched_core_count": len(matched_core),
            "total_core_skills": len(core_set),
            "missing_core_skills": sorted(list(missing_core)),
            "matched_secondary_skills": sorted(list(matched_sec)),
            "recommended_skills_to_learn": sorted(list(missing_core))[:5]
        })

    # Sort descending by fit score
    role_scores.sort(key=lambda x: x["fit_score"], reverse=True)

    return role_scores[:top_k]
