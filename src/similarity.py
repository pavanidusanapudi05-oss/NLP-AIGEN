"""
Similarity & Match Scoring Module
Computes TF-IDF vector cosine similarity, skill overlap metrics, keyword coverage,
and composite weighted match scores.
"""

from typing import Dict, List, Set, Any, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

try:
    from src.text_preprocessing import preprocess_text, clean_text
    from src.skill_extractor import extract_skills
except (ImportError, ModuleNotFoundError):
    from text_preprocessing import preprocess_text, clean_text
    from skill_extractor import extract_skills


def compute_tfidf_cosine_similarity(text1: str, text2: str) -> float:
    """
    Compute Cosine Similarity between two text documents using TF-IDF (unigrams and bigrams).

    Args:
        text1: Preprocessed or raw text of Document 1 (Resume).
        text2: Preprocessed or raw text of Document 2 (Job Description).

    Returns:
        Cosine similarity score bounded between 0.0 and 1.0.
    """
    p1 = preprocess_text(text1)
    p2 = preprocess_text(text2)

    if not p1.strip() or not p2.strip():
        return 0.0

    try:
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b\w+(?:[\.\-\+#]\w+)*\b"
        )
        tfidf_matrix = vectorizer.fit_transform([p1, p2])
        score = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])
        return max(0.0, min(1.0, score))
    except Exception:
        # Fallback if vocabulary creation fails
        return 0.0


def compute_skill_overlap_metrics(resume_skills: List[str], jd_skills: List[str]) -> Dict[str, Any]:
    """
    Calculate intersection, missing skills, Jaccard similarity, and recall score.

    Args:
        resume_skills: List of skills extracted from Resume.
        jd_skills: List of skills extracted from Job Description.

    Returns:
        Dictionary containing matched, missing, extra skills, and overlap percentages.
    """
    res_set = set(resume_skills)
    jd_set = set(jd_skills)

    matched = sorted(list(res_set.intersection(jd_set)))
    missing = sorted(list(jd_set.difference(res_set)))
    extra = sorted(list(res_set.difference(jd_set)))

    if len(jd_set) == 0:
        # If JD has no recognized skills
        recall_score = 1.0 if len(res_set) > 0 else 0.0
        jaccard_score = 1.0 if len(res_set) == 0 else 0.5
    else:
        recall_score = len(matched) / len(jd_set)
        union_len = len(res_set.union(jd_set))
        jaccard_score = len(matched) / union_len if union_len > 0 else 0.0

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "extra_skills": extra,
        "matched_count": len(matched),
        "missing_count": len(missing),
        "extra_count": len(extra),
        "skill_recall_score": round(recall_score, 4),
        "jaccard_score": round(jaccard_score, 4),
        "skill_match_percentage": round(recall_score * 100, 1)
    }


def compute_keyword_coverage(resume_text: str, jd_text: str, top_n: int = 20) -> Dict[str, Any]:
    """
    Extract top TF-IDF keywords from Job Description and measure their presence in the Resume.

    Args:
        resume_text: Raw or cleaned resume text.
        jd_text: Raw or cleaned job description text.
        top_n: Number of top keywords from JD to evaluate.

    Returns:
        Dict with top JD keywords, presence status, and coverage score (0.0 to 1.0).
    """
    p_resume = preprocess_text(resume_text)
    p_jd = preprocess_text(jd_text)

    if not p_jd.strip():
        return {"top_keywords": [], "covered_count": 0, "coverage_score": 0.0}

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=top_n, stop_words="english")
        vectorizer.fit([p_jd])
        top_keywords = vectorizer.get_feature_names_out().tolist()
    except Exception:
        # Fallback simple word frequency
        words = [w for w in p_jd.split() if len(w) > 2]
        from collections import Counter
        top_keywords = [w for w, _ in Counter(words).most_common(top_n)]

    if not top_keywords:
        return {"top_keywords": [], "covered_count": 0, "coverage_score": 0.0}

    p_resume_lower = p_resume.lower()
    covered_keywords = []
    missing_keywords = []

    for kw in top_keywords:
        # Check presence
        if kw.lower() in p_resume_lower:
            covered_keywords.append(kw)
        else:
            missing_keywords.append(kw)

    coverage_score = len(covered_keywords) / len(top_keywords) if top_keywords else 0.0

    return {
        "top_keywords": top_keywords,
        "covered_keywords": covered_keywords,
        "missing_keywords": missing_keywords,
        "covered_count": len(covered_keywords),
        "total_evaluated": len(top_keywords),
        "coverage_score": round(coverage_score, 4)
    }


def categorize_match_level(score: float) -> Tuple[str, str, str]:
    """
    Return human-readable rating, color hex, and concise summary for a match score (0-100).
    """
    if score >= 80:
        return "Strong Match", "#10B981", "Your resume strongly aligns with the job requirements and has high ATS pass probability."
    elif score >= 60:
        return "Good Match", "#3B82F6", "Good alignment with the core requirements, with a few skill or keyword gaps."
    elif score >= 40:
        return "Moderate Match", "#F59E0B", "Moderate match. Significant skill gaps exist that should be addressed before applying."
    else:
        return "Low Match", "#EF4444", "Low alignment. Major technical and domain prerequisites appear to be missing."


def calculate_match_analysis(
    resume_text: str,
    jd_text: str,
    skill_weight: float = 0.50,
    tfidf_weight: float = 0.35,
    keyword_weight: float = 0.15
) -> Dict[str, Any]:
    """
    Comprehensive match scoring engine combining TF-IDF vector similarity,
    skill overlap recall, and domain keyword coverage into a composite ATS match score.

    Args:
        resume_text: Full extracted resume text.
        jd_text: Full job description text.
        skill_weight: Weight for skill overlap (default 0.50).
        tfidf_weight: Weight for TF-IDF cosine similarity (default 0.35).
        keyword_weight: Weight for keyword coverage (default 0.15).

    Returns:
        Structured dictionary containing all computed metrics, breakdowns, and scores.
    """
    if not resume_text or not resume_text.strip():
        return {"error": "Resume text is empty or could not be extracted."}
    if not jd_text or not jd_text.strip():
        return {"error": "Job description text is empty."}

    # 1. Skill Extraction
    resume_skills_res = extract_skills(resume_text)
    jd_skills_res = extract_skills(jd_text)

    resume_skills = resume_skills_res["skills"]
    jd_skills = jd_skills_res["skills"]

    # 2. Skill Overlap Calculation
    skill_overlap = compute_skill_overlap_metrics(resume_skills, jd_skills)

    # 3. TF-IDF Cosine Similarity
    tfidf_sim = compute_tfidf_cosine_similarity(resume_text, jd_text)

    # 4. Keyword Coverage
    keyword_cov = compute_keyword_coverage(resume_text, jd_text)

    # 5. Composite Score Calculation
    if len(jd_skills) > 0:
        composite = (
            (skill_weight * skill_overlap["skill_recall_score"]) +
            (tfidf_weight * tfidf_sim) +
            (keyword_weight * keyword_cov["coverage_score"])
        )
    else:
        # Fallback when JD contains mostly narrative text without explicit taxonomy skills
        composite = (0.70 * tfidf_sim) + (0.30 * keyword_cov["coverage_score"])

    final_score = round(max(0.0, min(100.0, composite * 100)), 1)

    tier_name, tier_color, tier_desc = categorize_match_level(final_score)

    return {
        "overall_score": final_score,
        "match_tier": tier_name,
        "tier_color": tier_color,
        "tier_description": tier_desc,
        "tfidf_cosine_similarity": round(tfidf_sim * 100, 1),
        "skill_match_percentage": skill_overlap["skill_match_percentage"],
        "keyword_coverage_percentage": round(keyword_cov["coverage_score"] * 100, 1),
        "weights": {
            "skill_weight": skill_weight,
            "tfidf_weight": tfidf_weight,
            "keyword_weight": keyword_weight
        },
        "skill_metrics": skill_overlap,
        "resume_skills_extracted": resume_skills_res,
        "jd_skills_extracted": jd_skills_res,
        "keyword_metrics": keyword_cov
    }
