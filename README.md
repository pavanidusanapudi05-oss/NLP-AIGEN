# 📄 AI Resume Analyzer & Job Match System

An intelligent, production-ready **AI Resume Analyzer & Job Match System** built with **Natural Language Processing (NLP)**, **Machine Learning**, and **Streamlit**.

This application analyzes PDF resumes, automatically extracts technical and soft skills using custom regex tokenizers and domain taxonomies, computes multidimensional similarity scores against Job Descriptions using **TF-IDF Vectorization** and **Cosine Similarity**, highlights skill gaps, provides tailored ATS optimization suggestions, and recommends best-fit job roles.

---

## 📌 Problem Statement

Job seekers often struggle to assess whether their resume matches specific job descriptions and which critical technical competencies or domain keywords they are missing. Manually reviewing and comparing resumes against complex job requirements is slow, error-prone, and lacks objective scoring.

This system solves the problem by providing:
1. **Automated PDF Resume Extraction & Validation** (in-memory processing).
2. **Standardized NLP Preprocessing** (tokenization, stopword filtering, lemmatization).
3. **Domain-Specific Skill & Alias Extraction** (1,500+ skills across 11 categories).
4. **Transparent Resume-Job Match Scoring** (composite metric blending TF-IDF Cosine Similarity, Skill Overlap Recall, and Keyword Density).
5. **Actionable ATS Optimization Suggestions** (skill gaps, action verb audits, quantifiable impact checks).
6. **Career Role Recommendations** (benchmarked against 11 industry job profiles).

---

## 🚀 Key Features

- **In-Memory PDF Parsing**: Extract text, detect standard resume sections (Summary, Experience, Skills, Education, Projects), and capture document metadata without saving temporary files to disk.
- **Robust NLP Pipeline**: Cloud-resilient NLTK resource manager with fallback regex tokenizers, custom stopword preservation for single-letter and acronym programming terms (`C`, `R`, `Go`, `AI`, `ML`), and WordNet lemmatization.
- **Boundary-Aware Skill Extractor**: Handles complex symbol-based languages (`C++`, `C#`, `.NET`, `Node.js`, `CI/CD`, `REST APIs`) and resolves common aliases (`k8s` $\to$ `Kubernetes`, `sklearn` $\to$ `Scikit-Learn`, `aws` $\to$ `AWS`).
- **Composite Match Scoring Engine**:
  $$\text{Composite Score} = (0.50 \times \text{Skill Overlap}) + (0.35 \times \text{TF-IDF Cosine Similarity}) + (0.15 \times \text{Keyword Coverage})$$
- **Interactive Visualizations (Plotly)**:
  - Color-coded Match Score Gauge
  - Top Job Description Keywords vs. Resume Frequency Chart
  - Multi-Dimensional Competency Radar Chart
- **ATS Resume Improvement Suggestions**:
  - High-priority technical skill gaps
  - Action verb strength audit
  - Quantifiable metrics and data-backed impact audit
  - Resume section completeness checks
- **Alternative Career Role Recommendations**: Benchmarks candidate skill profile against 11 tech roles (Data Scientist, ML Engineer, Full Stack Developer, DevOps Engineer, Backend Developer, Data Analyst, etc.).
- **One-Click Demo Presets**: Built-in sample resumes and job descriptions for instant evaluation.
- **Export Evaluation Report**: Download complete analysis summaries as formatted Markdown (`.md`).

---

## 🛠️ Technologies Used

| Technology | Purpose |
| :--- | :--- |
| **Python 3.9+** | Core programming language |
| **Streamlit** | Modern, responsive web application framework |
| **Scikit-learn** | TF-IDF Vectorizer & Cosine Similarity calculation |
| **NLTK** | Tokenization, Stopwords filtering, and WordNet Lemmatization |
| **PyPDF** | In-memory PDF document text extraction & validation |
| **Plotly** | Interactive gauges, radar charts, and comparison bar charts |
| **Pandas & NumPy** | Structured data manipulation and frequency aggregation |
| **ReportLab** | Test PDF sample resume generation |

---

## 🧠 NLP Methodology & Scoring Architecture

```
[ PDF Resume ] ───► [ In-Memory PDF Parser ] ───► [ Section Detector ]
                                                         │
                                                         ▼
[ Job Description ] ─────────────────────────► [ Text Preprocessor ]
                                               (Clean, Tokenize, Lemmatize)
                                                         │
                      ┌──────────────────────────────────┴──────────────────────────────────┐
                      ▼                                                                     ▼
             [ Skill Extractor ]                                                  [ TF-IDF Vectorizer ]
     (Regex Boundaries + 1500+ Taxonomy)                                        (N-grams (1,2) + Sublinear TF)
                      │                                                                     │
                      ▼                                                                     ▼
         [ Skill Overlap Metrics ]                                              [ Cosine Similarity ]
     (Matched, Missing, Extra Skills)                                           (Contextual Semantic Match)
                      │                                                                     │
                      └───────────────────────────────┬─────────────────────────────────────┘
                                                      ▼
                                       [ Composite Match Scoring ]
                                  (50% Skills + 35% TF-IDF + 15% Keywords)
                                                      │
                      ┌───────────────────────────────┴─────────────────────────────────────┐
                      ▼                                                                     ▼
         [ Actionable Suggestions ]                                            [ Role Recommendations ]
   (Action Verbs, Metrics, Skill Gaps)                                       (11 Benchmark Role Profiles)
```

### 1. Text Preprocessing
- Removal of URLs, emails, phone numbers, and non-printable control characters.
- Domain-aware stopword removal preserving programming acronyms.
- Morphological lemmatization to group inflected word forms.

### 2. Skill Extraction & Alias Normalization
- Exact regex pattern matching with boundary awareness for symbols (`C++`, `C#`, `.NET Core`).
- Case-sensitive rules for short acronyms (`Go`, `R`, `C`, `AI`, `ML`, `CI/CD`).
- Alias mapping to canonical names (e.g., `Postgres` $\to$ `PostgreSQL`).

### 3. Similarity Calculation
- **TF-IDF (Term Frequency-Inverse Document Frequency)**: Transforms resume and JD texts into vector space with sublinear term-frequency scaling over unigrams and bigrams.
- **Cosine Similarity**: Measures directional cosine between resume and job vectors ($0.0 \le \cos(\theta) \le 1.0$).
- **Skill Overlap Recall**: Percentage of required JD skills present in candidate resume.
- **Keyword Coverage**: Proportion of top TF-IDF domain keywords present in candidate resume.

---

## 📁 Project Structure

```
NLP-GenAI/
├── app.py                      # Main Streamlit web application & dashboard
├── requirements.txt            # Pinned & cloud-compatible Python dependencies
├── README.md                   # Complete project documentation & guide
├── .gitignore                  # Git ignore rules for Python, cache & environments
├── src/
│   ├── __init__.py             # Package initializer
│   ├── pdf_parser.py           # In-memory PDF text extraction & validation
│   ├── text_preprocessing.py   # Resilient NLTK loader, cleaners, tokenizers & lemmatizer
│   ├── skills_db.py            # Taxonomy of 1,500+ skills & 11 role benchmarks
│   ├── skill_extractor.py      # Boundary-aware regex & phrase skill extractor
│   ├── similarity.py           # TF-IDF, Cosine Similarity & composite scoring formula
│   └── recommendations.py      # ATS gap suggestions, verb audit & role fit matching
├── sample_data/
│   ├── create_samples.py       # Sample generator script
│   ├── sample_resume_data_scientist.pdf
│   ├── sample_resume_fullstack.pdf
│   └── sample_job_descriptions.json
└── tests/
    ├── __init__.py
    └── test_resume_analyzer.py # 20 automated unit & integration tests
```

---

## 💻 Local Installation & Execution

### 1. Clone or Navigate to the Repository
```bash
cd NLP-GenAI
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Test Suite
```bash
python -m unittest discover tests
```

### 5. Launch the Streamlit Web Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## ☁️ Streamlit Community Cloud Deployment

This project is built from the ground up for seamless deployment to **Streamlit Community Cloud**:

1. Push your repository to **GitHub**.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and log in with GitHub.
3. Click **"New App"**.
4. Select your repository, branch (`main`), and set **Main file path** to `app.py`.
5. Click **"Deploy"**.

> **Deployment Assurance:**
> - Zero hardcoded local machine paths.
> - Pure in-memory file processing (no local file writes).
> - Resilient automated NLTK downloading.
> - Zero external API keys or secret tokens required.

---

## 🧪 Testing & Validation

The test suite in [`tests/test_resume_analyzer.py`](file:///tests/test_resume_analyzer.py) verifies:
- ✅ PDF parsing with valid PDFs and corrupted/invalid inputs.
- ✅ Resilient text cleaning and technical keyword preservation.
- ✅ Extraction of tricky symbol skills (`C++`, `C#`, `.NET Core`, `Node.js`, `CI/CD`).
- ✅ Alias resolution and category taxonomy mapping.
- ✅ TF-IDF Cosine similarity computation and score bounds ($0 \le \text{Score} \le 100$).
- ✅ Action verb strength and quantifiable impact detection.
- ✅ Alternative job role recommendation scoring.

---

## ⚠️ Limitations

- **Scanned Images**: PDFs containing only raster images without an embedded text layer require OCR preprocessing. The application gracefully identifies scanned PDFs and warns the user.
- **Stylized Graphics**: Resumes using complex non-standard multi-column tables may have altered reading order. Standard reverse-chronological and single/double column formats are recommended.

---

## 🔮 Future Enhancements

- [ ] Multi-language resume parsing (Spanish, German, French).
- [ ] Integration with Tesseract OCR for scanned image-only PDF resumes.
- [ ] AI-driven cover letter generation customized to matched skills.
- [ ] Batch resume analysis mode for recruiters.

---

## 📄 License
MIT License. Free for educational and personal use.
