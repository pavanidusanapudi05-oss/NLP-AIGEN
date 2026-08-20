"""
Comprehensive Skills Database & Job Role Profiles
Contains curated taxonomy of technical, cloud, AI/ML, database, framework, and soft skills,
as well as standard benchmark profiles for job role recommendations.
"""

from typing import Dict, List, Set

# Master taxonomy categorized by domain
SKILL_TAXONOMY: Dict[str, List[str]] = {
    "Programming Languages": [
        "Python", "Java", "C++", "C#", "C", "JavaScript", "TypeScript", "Go", "Rust",
        "Ruby", "PHP", "Swift", "Kotlin", "Scala", "R", "Dart", "MATLAB", "Perl",
        "Bash", "Shell", "PowerShell", "SQL", "HTML", "CSS", "Sass", "GraphQL", "Solidity",
        "Assembly", "Julia", "Groovy", "Haskell", "Elixir", "Lua"
    ],
    "Web & Frontend Frameworks": [
        "React", "Angular", "Vue.js", "Next.js", "Nuxt.js", "Svelte",
        "Redux", "Tailwind CSS", "Bootstrap", "jQuery", "Webpack", "Vite", "HTML5",
        "CSS3", "Responsive Design", "WebSockets", "Material-UI", "Chakra UI", "Three.js"
    ],
    "Backend & API Frameworks": [
        "Node.js", "Express.js", "Django", "Flask", "FastAPI", "Spring Boot",
        "ASP.NET", ".NET Core", "Ruby on Rails", "Laravel", "NestJS", "Fastify",
        "Koa", "Celery", "gRPC", "REST APIs", "Microservices",
        "SOAP", "Webhooks", "Apollo Server"
    ],
    "Data Science & Machine Learning": [
        "Machine Learning", "Deep Learning", "Supervised Learning", "Unsupervised Learning",
        "Reinforcement Learning", "Natural Language Processing", "Computer Vision",
        "Scikit-Learn", "TensorFlow", "PyTorch", "Keras", "Pandas", "NumPy", "SciPy",
        "OpenCV", "NLTK", "spaCy", "Transformers", "HuggingFace", "BERT", "XGBoost",
        "LightGBM", "CatBoost", "Feature Engineering", "Data Cleaning", "Model Evaluation",
        "Time Series Analysis", "Statistical Modeling", "A/B Testing", "Hyperparameter Tuning",
        "Matplotlib", "Seaborn", "Plotly", "Statsmodels", "MLflow", "Weights & Biases"
    ],
    "Generative AI & LLMs": [
        "Generative AI", "Large Language Models", "RAG",
        "LangChain", "LlamaIndex", "Prompt Engineering",
        "Fine-tuning", "LoRA", "Vector Databases", "Embeddings", "OpenAI API", "Anthropic Claude",
        "Gemini", "Llama", "Mistral", "Ollama", "vLLM", "Agentic AI", "Semantic Search",
        "ChromaDB", "Pinecone", "Milvus", "Weaviate", "FAISS", "Qdrant"
    ],
    "Cloud & DevOps": [
        "AWS", "Azure", "GCP",
        "Docker", "Kubernetes", "Terraform", "Ansible", "CI/CD",
        "Jenkins", "GitHub Actions", "GitLab CI", "CircleCI", "ArgoCD",
        "Helm", "Prometheus", "Grafana", "ELK Stack", "Splunk", "AWS EC2", "AWS S3",
        "AWS Lambda", "AWS RDS", "Serverless", "CloudFormation", "Linux", "Unix", "Nginx", "Apache"
    ],
    "Databases & Storage": [
        "PostgreSQL", "MySQL", "MongoDB", "Redis", "Cassandra", "DynamoDB", "Oracle",
        "SQLite", "Microsoft SQL Server", "Neo4j", "Elasticsearch", "CouchDB",
        "MariaDB", "Firebase", "Supabase", "Memcached", "Snowflake", "BigQuery", "Redshift"
    ],
    "Big Data & Data Engineering": [
        "Apache Spark", "PySpark", "Apache Kafka", "Hadoop", "Apache Airflow",
        "dbt", "ETL", "ELT", "Data Pipeline", "Data Warehousing",
        "Data Lake", "Databricks", "Apache Flink", "Hive", "Presto", "Trino", "Delta Lake"
    ],
    "Software Engineering & Methodologies": [
        "Git", "GitHub", "GitLab", "Bitbucket", "Jira", "Confluence", "Agile", "Scrum",
        "Kanban", "TDD", "BDD",
        "Unit Testing", "Integration Testing", "PyTest", "Jest", "Mocha", "Selenium",
        "Cypress", "Postman", "Swagger", "OpenAPI", "Object-Oriented Programming",
        "Design Patterns", "Clean Code", "System Design", "Microservices Architecture",
        "Event-Driven Architecture", "API Design"
    ],
    "Cybersecurity & Networking": [
        "Cybersecurity", "Network Security", "Penetration Testing", "Vulnerability Assessment",
        "OWASP", "Cryptography", "IAM", "OAuth", "JWT",
        "SAML", "SSL/TLS", "Firewalls", "SIEM", "SOC", "Ethical Hacking", "Zero Trust"
    ],
    "Soft Skills & Leadership": [
        "Problem Solving", "Critical Thinking", "Communication", "Teamwork",
        "Collaboration", "Leadership", "Mentorship", "Time Management", "Adaptability",
        "Project Management", "Agile Leadership", "Cross-Functional Collaboration",
        "Stakeholder Management", "Analytical Skills", "Decision Making", "Creativity",
        "Conflict Resolution", "Continuous Learning"
    ]
}

# Mapping common variations, aliases, acronyms to canonical display names
SKILL_ALIASES: Dict[str, str] = {
    "js": "JavaScript",
    "ts": "TypeScript",
    "py": "Python",
    "golang": "Go",
    "reactjs": "React",
    "react.js": "React",
    "vuejs": "Vue.js",
    "vue.js": "Vue.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "expressjs": "Express.js",
    "express.js": "Express.js",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mongo": "MongoDB",
    "mongodb": "MongoDB",
    "k8s": "Kubernetes",
    "k8": "Kubernetes",
    "amazon web services": "AWS",
    "aws": "AWS",
    "google cloud platform": "GCP",
    "google cloud": "GCP",
    "gcp": "GCP",
    "microsoft azure": "Azure",
    "azure": "Azure",
    "sklearn": "Scikit-Learn",
    "scikit-learn": "Scikit-Learn",
    "scikit learn": "Scikit-Learn",
    "tf": "TensorFlow",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "cv": "Computer Vision",
    "computer vision": "Computer Vision",
    "llm": "Large Language Models",
    "llms": "Large Language Models",
    "large language models": "Large Language Models",
    "genai": "Generative AI",
    "generative ai": "Generative AI",
    "rag": "RAG",
    "retrieval augmented generation": "RAG",
    "ci/cd": "CI/CD",
    "ci / cd": "CI/CD",
    "continuous integration": "CI/CD",
    "continuous deployment": "CI/CD",
    "tdd": "TDD",
    "test-driven development": "TDD",
    "oop": "OOP",
    "object-oriented programming": "OOP",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "restful": "REST APIs",
    "restful api": "REST APIs",
    "sql server": "Microsoft SQL Server",
    "mssql": "Microsoft SQL Server",
    "pyspark": "PySpark",
    "spark": "Apache Spark",
    "kafka": "Apache Kafka",
    "airflow": "Apache Airflow"
}

# Role profiles for candidate fit recommendations
JOB_ROLE_PROFILES: Dict[str, Dict[str, any]] = {
    "Data Scientist": {
        "description": "Extracts insights from data using statistical modeling, ML, and visualization.",
        "core_skills": [
            "Python", "R", "SQL", "Machine Learning", "Scikit-Learn", "Pandas",
            "NumPy", "Statistical Modeling", "Data Cleaning", "Matplotlib", "Seaborn",
            "A/B Testing", "Feature Engineering"
        ],
        "secondary_skills": [
            "Deep Learning", "TensorFlow", "PyTorch", "NLP", "BigQuery", "Apache Spark",
            "AWS", "Tableau", "Git", "Problem Solving"
        ]
    },
    "Machine Learning Engineer": {
        "description": "Designs, builds, and deploys scalable ML models into production systems.",
        "core_skills": [
            "Python", "Machine Learning", "Deep Learning", "PyTorch", "TensorFlow",
            "Scikit-Learn", "Docker", "MLflow", "Feature Engineering", "FastAPI",
            "Git", "Data Pipeline"
        ],
        "secondary_skills": [
            "Kubernetes", "AWS", "GCP", "CI/CD", "Linux", "SQL", "Apache Spark",
            "REST APIs", "Computer Vision", "NLP", "C++"
        ]
    },
    "AI / NLP & Generative AI Engineer": {
        "description": "Develops intelligent language models, RAG pipelines, and conversational AI systems.",
        "core_skills": [
            "Python", "NLP", "Large Language Models", "Generative AI", "RAG",
            "LangChain", "LlamaIndex", "HuggingFace", "PyTorch", "Vector Databases",
            "Prompt Engineering", "Fine-tuning"
        ],
        "secondary_skills": [
            "OpenAI API", "ChromaDB", "Pinecone", "FastAPI", "Docker", "Transformers",
            "BERT", "Embeddings", "Scikit-Learn", "Git"
        ]
    },
    "Full Stack Developer": {
        "description": "Builds complete web applications covering both client-side and server-side stacks.",
        "core_skills": [
            "JavaScript", "TypeScript", "React", "Node.js", "HTML", "CSS",
            "Express.js", "REST APIs", "SQL", "PostgreSQL", "Git"
        ],
        "secondary_skills": [
            "Next.js", "MongoDB", "Tailwind CSS", "Docker", "AWS", "GraphQL",
            "Redux", "CI/CD", "Unit Testing", "Jest", "Microservices"
        ]
    },
    "Backend Developer": {
        "description": "Architects robust backend services, microservices, databases, and APIs.",
        "core_skills": [
            "Python", "Java", "Go", "Node.js", "Django", "FastAPI", "Spring Boot",
            "SQL", "PostgreSQL", "REST APIs", "Git", "System Design", "Microservices"
        ],
        "secondary_skills": [
            "Docker", "Redis", "MongoDB", "gRPC", "Kafka", "AWS", "CI/CD",
            "Kubernetes", "Linux", "Unit Testing", "GraphQL"
        ]
    },
    "Frontend Developer": {
        "description": "Crafts responsive, performant user interfaces and engaging user experiences.",
        "core_skills": [
            "JavaScript", "TypeScript", "React", "HTML5", "CSS3", "HTML", "CSS",
            "Tailwind CSS", "Redux", "Responsive Design", "Git"
        ],
        "secondary_skills": [
            "Next.js", "Vue.js", "Angular", "Webpack", "Vite", "Jest", "Material-UI",
            "WebSockets", "REST APIs", "GraphQL"
        ]
    },
    "DevOps & Cloud Engineer": {
        "description": "Automates deployment pipelines, cloud infrastructure, and operational reliability.",
        "core_skills": [
            "Linux", "Docker", "Kubernetes", "Terraform", "CI/CD", "AWS", "Azure",
            "GCP", "Bash", "GitHub Actions", "Git", "Ansible"
        ],
        "secondary_skills": [
            "Jenkins", "Helm", "Prometheus", "Grafana", "Python", "Security",
            "Nginx", "Microservices", "CloudFormation"
        ]
    },
    "Data Engineer": {
        "description": "Builds and maintains large-scale data pipelines, ETL workflows, and warehouses.",
        "core_skills": [
            "Python", "SQL", "Apache Spark", "PySpark", "Apache Airflow", "ETL",
            "Data Pipeline", "Data Warehousing", "PostgreSQL", "Snowflake", "Git"
        ],
        "secondary_skills": [
            "Kafka", "Databricks", "AWS", "GCP", "BigQuery", "Docker", "dbt",
            "Hadoop", "Data Lake", "Linux"
        ]
    },
    "Data Analyst": {
        "description": "Analyzes complex datasets, extracts KPIs, and builds executive dashboards.",
        "core_skills": [
            "SQL", "Python", "Pandas", "NumPy", "Data Cleaning", "Matplotlib",
            "Seaborn", "A/B Testing", "Statistical Modeling", "Excel"
        ],
        "secondary_skills": [
            "Tableau", "Power BI", "R", "BigQuery", "Plotly", "Communication",
            "Problem Solving", "Critical Thinking"
        ]
    },
    "Cybersecurity Specialist": {
        "description": "Protects infrastructure, applications, and networks from vulnerabilities and threats.",
        "core_skills": [
            "Cybersecurity", "Network Security", "Vulnerability Assessment", "Penetration Testing",
            "Linux", "IAM", "OAuth", "Firewalls", "Python", "Bash"
        ],
        "secondary_skills": [
            "SIEM", "SOC", "OWASP", "Cryptography", "Ethical Hacking", "Zero Trust",
            "AWS", "Docker"
        ]
    },
    "Product Manager (Technical)": {
        "description": "Drives product strategy, translates technical requirements, and coordinates cross-functional teams.",
        "core_skills": [
            "Product Management", "Agile", "Scrum", "Jira", "Communication",
            "Leadership", "Stakeholder Management", "Problem Solving", "Cross-Functional Collaboration"
        ],
        "secondary_skills": [
            "SQL", "A/B Testing", "Data Analysis", "System Design", "Roadmapping",
            "Analytical Skills", "User Research"
        ]
    }
}


def get_all_canonical_skills() -> Set[str]:
    """
    Return a flat set of all unique canonical skills across all categories.
    """
    all_skills = set()
    for cat_skills in SKILL_TAXONOMY.values():
        all_skills.update(cat_skills)
    return all_skills


def get_skill_category_mapping() -> Dict[str, str]:
    """
    Return a mapping from lowercase skill name to its high-level category.
    """
    mapping = {}
    for cat, skills in SKILL_TAXONOMY.items():
        for skill in skills:
            mapping[skill.lower()] = cat
    return mapping
