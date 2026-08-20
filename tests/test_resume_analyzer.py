"""
Unit and Integration Tests for AI Resume Analyzer
"""

import os
import sys
import unittest
import io
from pathlib import Path

# Ensure project root is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.pdf_parser import extract_text_from_pdf, parse_resume, detect_sections
from src.text_preprocessing import (
    clean_text,
    tokenize,
    lemmatize_word,
    remove_stopwords,
    preprocess_text,
    get_all_ngrams,
    ensure_nltk_resources
)
from src.skills_db import SKILL_TAXONOMY, JOB_ROLE_PROFILES
from src.skill_extractor import extract_skills
from src.similarity import (
    compute_tfidf_cosine_similarity,
    compute_skill_overlap_metrics,
    compute_keyword_coverage,
    calculate_match_analysis,
    categorize_match_level
)
from src.recommendations import (
    analyze_action_verbs,
    analyze_quantifiable_metrics,
    analyze_keyword_frequencies,
    generate_improvement_suggestions,
    recommend_job_roles
)


class TestTextPreprocessing(unittest.TestCase):
    """Test text cleaning, tokenization, lemmatization, and stopword removal."""

    def setUp(self):
        ensure_nltk_resources()

    def test_clean_text(self):
        raw = "Contact me at user@example.com or visit https://myportfolio.io. • Proficient in C++ and Python."
        cleaned = clean_text(raw, remove_urls=True, remove_emails=True, lowercase=True)
        self.assertNotIn("user@example.com", cleaned)
        self.assertNotIn("https://myportfolio.io", cleaned)
        self.assertIn("c++", cleaned)
        self.assertIn("python", cleaned)

    def test_stopwords_preserve_tech_keywords(self):
        tokens = ["the", "developer", "uses", "c", "and", "r", "with", "ai", "and", "go"]
        filtered = remove_stopwords(tokens)
        self.assertIn("c", filtered)
        self.assertIn("r", filtered)
        self.assertIn("ai", filtered)
        self.assertIn("go", filtered)
        self.assertNotIn("the", filtered)
        self.assertNotIn("and", filtered)

    def test_preprocess_text(self):
        text = "Engineers are building scalable distributed microservices with Python and Docker."
        res = preprocess_text(text)
        self.assertIsInstance(res, str)
        self.assertTrue(len(res) > 0)
        self.assertIn("python", res)
        self.assertIn("docker", res)

    def test_ngrams_generation(self):
        text = "natural language processing with transformers"
        ngrams = get_all_ngrams(text, max_n=3)
        self.assertIn("natural language processing", ngrams)
        self.assertIn("natural language", ngrams)


class TestPDFParser(unittest.TestCase):
    """Test PDF text extraction and error handling."""

    def test_invalid_pdf_bytes(self):
        fake_data = b"This is plain text and not a PDF file header."
        text, meta, err = extract_text_from_pdf(fake_data)
        self.assertEqual(text, "")
        self.assertIsNotNone(err)
        self.assertIn("Invalid file format", err)

    def test_empty_input(self):
        text, meta, err = extract_text_from_pdf(b"")
        self.assertEqual(text, "")
        self.assertIsNotNone(err)

    def test_valid_pdf_parsing(self):
        sample_path = os.path.join(os.path.dirname(__file__), "..", "sample_data", "sample_resume_data_scientist.pdf")
        if os.path.exists(sample_path):
            result = parse_resume(sample_path)
            self.assertTrue(result["success"])
            self.assertGreater(result["metadata"]["word_count"], 100)
            self.assertGreater(result["metadata"]["page_count"], 0)
            self.assertIn("ALEXANDER MORGAN", result["raw_text"])

    def test_section_detection(self):
        resume_text = (
            "PROFESSIONAL SUMMARY\nExperienced developer.\n\n"
            "TECHNICAL SKILLS\nPython, Docker, SQL.\n\n"
            "WORK EXPERIENCE\nSenior Developer at Tech Corp."
        )
        sections = detect_sections(resume_text)
        self.assertIn("Summary", sections)
        self.assertIn("Skills", sections)
        self.assertIn("Experience", sections)


class TestSkillExtractor(unittest.TestCase):
    """Test regex extraction of skills, symbols, and aliases."""

    def test_symbol_and_casing_skills(self):
        sample = "Experienced in C++, C#, .NET Core, Node.js, React, CI/CD, and REST APIs."
        extracted = extract_skills(sample)
        skills = extracted["skills"]

        self.assertIn("C++", skills)
        self.assertIn("C#", skills)
        self.assertIn(".NET Core", skills)
        self.assertIn("Node.js", skills)
        self.assertIn("React", skills)
        self.assertIn("CI/CD", skills)
        self.assertIn("REST APIs", skills)

    def test_case_sensitive_languages(self):
        # "Go" and "R" and "AI"
        sample = "We use Go, R, Python, and AI algorithms."
        extracted = extract_skills(sample)
        skills = extracted["skills"]
        self.assertIn("Go", skills)
        self.assertIn("R", skills)
        self.assertIn("Python", skills)
        self.assertIn("AI", skills)

    def test_alias_resolution(self):
        sample = "Deploying with k8s and sklearn on aws and postgres."
        extracted = extract_skills(sample)
        skills = extracted["skills"]
        self.assertIn("Kubernetes", skills)
        self.assertIn("Scikit-Learn", skills)
        self.assertIn("AWS", skills)
        self.assertIn("PostgreSQL", skills)

    def test_categorization(self):
        sample = "Python, PyTorch, Docker, PostgreSQL, Problem Solving"
        extracted = extract_skills(sample)
        cats = extracted["categorized_skills"]
        self.assertIn("Programming Languages", cats)
        self.assertIn("Data Science & Machine Learning", cats)
        self.assertIn("Cloud & DevOps", cats)
        self.assertIn("Databases & Storage", cats)
        self.assertIn("Soft Skills & Leadership", cats)


class TestSimilarityAndScoring(unittest.TestCase):
    """Test TF-IDF cosine similarity, skill overlap, and composite score."""

    def test_identical_text_similarity(self):
        t = "Senior Python developer building scalable cloud microservices with FastAPI and Docker."
        sim = compute_tfidf_cosine_similarity(t, t)
        self.assertAlmostEqual(sim, 1.0, places=2)

    def test_disjoint_text_similarity(self):
        t1 = "Pediatric clinical surgery and medical diagnosis protocol."
        t2 = "Kubernetes cluster orchestration with Terraform and Helm charts."
        sim = compute_tfidf_cosine_similarity(t1, t2)
        self.assertLess(sim, 0.15)

    def test_skill_overlap_metrics(self):
        res_skills = ["Python", "Docker", "SQL", "Git"]
        jd_skills = ["Python", "Docker", "Kubernetes", "AWS"]

        overlap = compute_skill_overlap_metrics(res_skills, jd_skills)
        self.assertEqual(overlap["matched_count"], 2)
        self.assertIn("Python", overlap["matched_skills"])
        self.assertIn("Docker", overlap["matched_skills"])
        self.assertIn("Kubernetes", overlap["missing_skills"])
        self.assertIn("AWS", overlap["missing_skills"])
        self.assertEqual(overlap["skill_recall_score"], 0.5)

    def test_composite_score_bounds(self):
        resume = "Python, SQL, Machine Learning, Scikit-Learn, Docker, Git"
        jd = "Looking for a Python Developer with SQL, Docker, Machine Learning, and AWS."

        res = calculate_match_analysis(resume, jd)
        self.assertIn("overall_score", res)
        self.assertGreaterEqual(res["overall_score"], 0.0)
        self.assertLessEqual(res["overall_score"], 100.0)
        self.assertIn(res["match_tier"], ["Strong Match", "Good Match", "Moderate Match", "Low Match"])

    def test_empty_inputs_handling(self):
        res = calculate_match_analysis("", "Some JD")
        self.assertIn("error", res)

        res2 = calculate_match_analysis("Some resume", "")
        self.assertIn("error", res2)


class TestRecommendations(unittest.TestCase):
    """Test action verbs, quantifiable metrics, and job role recommendations."""

    def test_action_verbs_analysis(self):
        text = "Architected a scalable pipeline. Spearheaded the cloud migration. Automated 50 tests. Optimized query performance."
        verbs = analyze_action_verbs(text)
        self.assertGreaterEqual(verbs["verb_count"], 4)
        self.assertIn("architected", verbs["found_verbs"])
        self.assertIn("spearheaded", verbs["found_verbs"])

    def test_quantifiable_metrics(self):
        text = "Increased revenue by 35%, saved $200k, and decreased API latency by 50ms across 100k users."
        metrics = analyze_quantifiable_metrics(text)
        self.assertTrue(metrics["has_metrics"])
        self.assertGreaterEqual(metrics["metric_count"], 3)

    def test_role_recommendations(self):
        resume_ds = "Python, R, SQL, Machine Learning, PyTorch, TensorFlow, Scikit-Learn, Pandas, NumPy, A/B Testing, Statistical Modeling, Data Cleaning, Matplotlib, Seaborn, Feature Engineering"
        roles = recommend_job_roles(resume_ds, top_k=3)
        self.assertGreater(len(roles), 0)
        # Data Scientist should be ranked top
        self.assertEqual(roles[0]["role"], "Data Scientist")
        self.assertGreater(roles[0]["fit_score"], 70.0)


if __name__ == "__main__":
    unittest.main()
