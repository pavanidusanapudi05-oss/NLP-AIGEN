"""
Sample Data Generator
Generates sample PDF resumes using ReportLab and JSON job descriptions
for instant testing and demonstration in the application.
"""

import os
import json
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def create_sample_resumes(output_dir: str):
    """
    Generate realistic test PDF resumes.
    """
    os.makedirs(output_dir, exist_ok=True)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E293B'),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#475569'),
        spaceAfter=12
    )
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#0F172A'),
        borderPadding=2,
        spaceBefore=8,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor('#334155'),
        spaceAfter=4
    )
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155'),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=3
    )

    # 1. Data Scientist Resume
    ds_path = os.path.join(output_dir, "sample_resume_data_scientist.pdf")
    doc_ds = SimpleDocTemplate(ds_path, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    story_ds = []

    story_ds.append(Paragraph("<b>ALEXANDER MORGAN</b>", title_style))
    story_ds.append(Paragraph("San Francisco, CA | alex.morgan@example.com | (555) 019-2834 | linkedin.com/in/alexmorgan-ds | github.com/alexmorgan-ml", subtitle_style))

    story_ds.append(Paragraph("<b>PROFESSIONAL SUMMARY</b>", heading_style))
    story_ds.append(Paragraph("Accomplished Senior Data Scientist and Machine Learning Engineer with 5+ years of experience designing and deploying scalable deep learning, NLP, and predictive modeling solutions. Proven track record of boosting predictive accuracy by 28% and reducing inference latency by 45% in high-throughput production environments.", body_style))

    story_ds.append(Paragraph("<b>TECHNICAL SKILLS</b>", heading_style))
    story_ds.append(Paragraph("<b>Programming Languages:</b> Python, SQL, R, Bash, C++", body_style))
    story_ds.append(Paragraph("<b>Machine Learning & AI:</b> Scikit-Learn, PyTorch, TensorFlow, Keras, NLP, Natural Language Processing, HuggingFace, Transformers, BERT, XGBoost, LightGBM, Feature Engineering, Deep Learning, Statistical Modeling, A/B Testing", body_style))
    story_ds.append(Paragraph("<b>Data Engineering & Tools:</b> Pandas, NumPy, SciPy, Matplotlib, Seaborn, Plotly, Apache Spark, PySpark, Apache Airflow, SQL, PostgreSQL", body_style))
    story_ds.append(Paragraph("<b>Cloud & DevOps:</b> AWS, Amazon Web Services (EC2, S3, SageMaker, Lambda), Docker, Git, GitHub Actions, CI/CD, MLflow, Linux", body_style))

    story_ds.append(Paragraph("<b>WORK EXPERIENCE</b>", heading_style))
    story_ds.append(Paragraph("<b>Senior Data Scientist</b> | Nexus AI Labs | 2022 - Present", body_style))
    story_ds.append(Paragraph("• Architected and deployed production NLP pipelines using PyTorch and HuggingFace Transformers, improving customer sentiment classification accuracy from 81% to 94%.", bullet_style))
    story_ds.append(Paragraph("• Engineered an automated Feature Engineering and A/B Testing framework in Python and Pandas, accelerating experimentation velocity by 3.5x across 12 product teams.", bullet_style))
    story_ds.append(Paragraph("• Containerized ML microservices using Docker and orchestrated model deployment on AWS SageMaker, reducing endpoint latency by 40% while serving 10M daily inference requests.", bullet_style))
    story_ds.append(Paragraph("• Spearheaded model monitoring using MLflow and Prometheus, preventing silent data drift and saving an estimated $180,000 annually in misclassified fraud transactions.", bullet_style))

    story_ds.append(Paragraph("<b>Data Scientist</b> | Apex Financial Analytics | 2019 - 2022", body_style))
    story_ds.append(Paragraph("• Developed credit risk scoring models using XGBoost, Scikit-Learn, and SQL, yielding a 16% decrease in loan default rates.", bullet_style))
    story_ds.append(Paragraph("• Built interactive KPI reporting dashboards using Plotly and Streamlit to communicate analytical insights to C-suite stakeholders.", bullet_style))
    story_ds.append(Paragraph("• Automated ETL data pipelines in PySpark and Apache Airflow on AWS S3, processing 5TB of raw financial transactions daily.", bullet_style))

    story_ds.append(Paragraph("<b>EDUCATION & CERTIFICATIONS</b>", heading_style))
    story_ds.append(Paragraph("<b>Master of Science in Computer Science (Machine Learning Specialization)</b> | Stanford University (2019)", body_style))
    story_ds.append(Paragraph("<b>Bachelor of Science in Statistics & Mathematics</b> | UC Berkeley (2017)", body_style))
    story_ds.append(Paragraph("<b>Certifications:</b> AWS Certified Machine Learning - Specialty | DeepLearning.AI Deep Learning Specialization", body_style))

    doc_ds.build(story_ds)

    # 2. Full Stack Developer Resume
    fs_path = os.path.join(output_dir, "sample_resume_fullstack.pdf")
    doc_fs = SimpleDocTemplate(fs_path, pagesize=letter, leftMargin=40, rightMargin=40, topMargin=40, bottomMargin=40)
    story_fs = []

    story_fs.append(Paragraph("<b>SARAH CHEN</b>", title_style))
    story_fs.append(Paragraph("New York, NY | sarah.chen@example.com | (555) 382-9912 | linkedin.com/in/sarahchen-dev | github.com/sarahchen-stack", subtitle_style))

    story_fs.append(Paragraph("<b>PROFESSIONAL SUMMARY</b>", heading_style))
    story_fs.append(Paragraph("Full Stack Software Engineer with 6+ years of experience architecting highly scalable web applications, responsive user interfaces, and robust RESTful APIs using React, TypeScript, Node.js, Express, and PostgreSQL. Passionate about clean code, test-driven development (TDD), and cloud-native microservices.", body_style))

    story_fs.append(Paragraph("<b>TECHNICAL SKILLS</b>", heading_style))
    story_fs.append(Paragraph("<b>Frontend:</b> React, React.js, TypeScript, JavaScript, Next.js, Redux, HTML5, CSS3, Tailwind CSS, Material-UI, Responsive Design, Webpack, Vite", body_style))
    story_fs.append(Paragraph("<b>Backend & APIs:</b> Node.js, Express.js, REST APIs, GraphQL, Microservices, Python, Django, FastAPI, WebSockets", body_style))
    story_fs.append(Paragraph("<b>Databases & Caching:</b> PostgreSQL, MySQL, MongoDB, Redis, Prisma, Sequelize", body_style))
    story_fs.append(Paragraph("<b>DevOps & Testing:</b> Docker, Kubernetes, AWS (S3, EC2, CloudFront), Git, GitHub Actions, CI/CD, Jest, Cypress, PyTest, TDD, Agile, Scrum", body_style))

    story_fs.append(Paragraph("<b>WORK EXPERIENCE</b>", heading_style))
    story_fs.append(Paragraph("<b>Lead Full Stack Engineer</b> | CloudScale Technologies | 2021 - Present", body_style))
    story_fs.append(Paragraph("• Architected a multi-tenant enterprise SaaS platform frontend with React, Next.js, and TypeScript, improving page load speeds by 55% and Core Web Vitals to 98/100.", bullet_style))
    story_fs.append(Paragraph("• Designed high-concurrency Node.js and Express microservices with PostgreSQL and Redis caching, handling 25,000 requests/sec with 99.99% uptime.", bullet_style))
    story_fs.append(Paragraph("• Built comprehensive end-to-end and unit testing pipelines using Jest and Cypress, achieving 88% code coverage and cutting production bugs by 60%.", bullet_style))
    story_fs.append(Paragraph("• Orchestrated automated CI/CD pipelines via GitHub Actions and Docker containers deployed to AWS ECS.", bullet_style))

    story_fs.append(Paragraph("<b>Software Engineer</b> | Beacon Digital Commerce | 2018 - 2021", body_style))
    story_fs.append(Paragraph("• Developed responsive e-commerce checkout flows using React, Redux, and Tailwind CSS, increasing checkout conversion rate by 22%.", bullet_style))
    story_fs.append(Paragraph("• Integrated secure Stripe payment processing, OAuth2 authentication, and REST APIs for over 500,000 active retail customers.", bullet_style))
    story_fs.append(Paragraph("• Optimized complex SQL database queries and indexed PostgreSQL tables, reducing database query execution times by 35%.", bullet_style))

    story_fs.append(Paragraph("<b>EDUCATION</b>", heading_style))
    story_fs.append(Paragraph("<b>Bachelor of Science in Software Engineering</b> | University of Michigan (2018)", body_style))

    doc_fs.build(story_fs)

    # 3. Sample Job Descriptions JSON
    jd_path = os.path.join(output_dir, "sample_job_descriptions.json")
    jds = {
        "Senior Data Scientist / ML Engineer": """Job Title: Senior Data Scientist / Machine Learning Engineer
Company: Alpha Intelligence Inc.
Location: San Francisco, CA / Remote

About the Role:
We are seeking an experienced and passionate Senior Data Scientist & ML Engineer to lead the design and production deployment of intelligent algorithms. You will build cutting-edge machine learning and deep learning models, develop automated NLP pipelines, and scale feature stores in high-volume cloud environments.

Key Responsibilities:
• Build, evaluate, and deploy production-grade Machine Learning and Deep Learning models using Python, PyTorch, TensorFlow, and Scikit-Learn.
• Design NLP (Natural Language Processing) and Generative AI solutions using HuggingFace Transformers, BERT, and vector search techniques.
• Collaborate with cross-functional product and engineering teams using Agile and Scrum methodologies.
• Design robust Feature Engineering, data cleaning, and statistical modeling workflows in Pandas, NumPy, and SQL.
• Containerize machine learning pipelines using Docker and deploy scalable microservices on AWS (EC2, S3, SageMaker, Lambda).
• Implement automated A/B testing and model tracking using MLflow.
• Write clean, modular, and testable code with Git version control and CI/CD automation.

Requirements & Qualifications:
• 4+ years of professional experience in Data Science, Machine Learning, or AI Engineering.
• Strong programming proficiency in Python, SQL, and Git.
• Deep expertise in Scikit-Learn, PyTorch, TensorFlow, Pandas, and NumPy.
• Practical experience with Natural Language Processing (NLP), Deep Learning, and Statistical Modeling.
• Experience deploying models into cloud infrastructure (AWS or GCP) with Docker and CI/CD.
• Strong problem-solving, analytical skills, and communication capabilities.
• Master's or Bachelor's degree in Computer Science, Data Science, Statistics, or related technical field.""",

        "Senior Full Stack React & Node Developer": """Job Title: Senior Full Stack Developer (React / TypeScript / Node.js)
Company: Elevate Cloud Systems
Location: New York, NY / Hybrid

About the Role:
We are looking for a Senior Full Stack Software Engineer to build scalable, secure, and delightful cloud-native web applications. You will own features end-to-end, from modern responsive UI components down to backend microservices and database architecture.

Responsibilities:
• Architect and develop dynamic web applications using React, TypeScript, Next.js, HTML5, and CSS3 / Tailwind CSS.
• Design scalable REST APIs, GraphQL services, and backend microservices using Node.js, Express.js, and TypeScript.
• Model, optimize, and maintain relational and NoSQL databases using PostgreSQL, MySQL, and MongoDB with Redis caching.
• Write automated unit and integration tests using Jest, Cypress, and Test-Driven Development (TDD) principles.
• Containerize services using Docker and manage CI/CD pipelines in GitHub Actions for automated deployment to AWS.
• Collaborate with product managers and UX designers using Agile, Scrum, and Jira.

Requirements:
• 4+ years of full stack software engineering experience.
• Mastery of JavaScript, TypeScript, React, HTML5, CSS3, and Node.js.
• Experience designing robust RESTful APIs, GraphQL, and microservices architecture.
• Strong database skills in SQL, PostgreSQL, and Redis.
• Familiarity with Docker, CI/CD, Git, GitHub, and AWS cloud services.
• Excellent communication, leadership, and problem-solving skills.""",

        "Cloud DevOps & Platform Engineer": """Job Title: Senior DevOps & Cloud Infrastructure Engineer
Company: CloudPulse Dynamics
Location: Austin, TX / Remote

About the Role:
We are seeking a seasoned DevOps & Cloud Platform Engineer to architect, automate, and manage our multi-cloud infrastructure, Kubernetes clusters, and continuous delivery pipelines.

Key Responsibilities:
• Build and manage Infrastructure as Code (IaC) using Terraform and Ansible across AWS and Microsoft Azure.
• Design and maintain container orchestration platforms using Docker, Kubernetes (K8s), and Helm charts.
• Build automated CI/CD pipelines using GitHub Actions, GitLab CI, and Jenkins.
• Implement observability, logging, and monitoring using Prometheus, Grafana, and ELK Stack.
• Enforce cloud security best practices, IAM policies, network security, and vulnerability assessments.
• Write automation scripts in Python, Bash, and Linux shell.

Qualifications:
• 4+ years in DevOps, SRE, or Cloud Infrastructure Engineering.
• Strong proficiency in Linux, Bash, and Python scripting.
• Production expertise with AWS, Docker, Kubernetes, and Terraform.
• Proven track record of configuring CI/CD pipelines and infrastructure monitoring with Prometheus & Grafana.
• Solid grasp of networking, SSL/TLS, Git, and Agile methodologies.""",

        "Data Analyst / BI Specialist": """Job Title: Senior Data Analyst
Company: Metro Analytics Group
Location: Chicago, IL / Hybrid

About the Role:
We are seeking a talented Data Analyst to transform complex datasets into actionable business intelligence, executive dashboards, and strategic growth insights.

Responsibilities:
• Write advanced SQL queries, joins, and window functions to extract data from PostgreSQL and Snowflake data warehouses.
• Perform exploratory data analysis, data cleaning, and statistical modeling using Python, Pandas, and NumPy.
• Design and maintain executive dashboards in Tableau, Power BI, and Plotly.
• Design and analyze A/B testing experiments to evaluate product feature launches and marketing campaigns.
• Partner with stakeholders and cross-functional leadership to communicate analytical findings.

Qualifications:
• 3+ years of experience in data analysis, business intelligence, or quantitative analytics.
• Advanced SQL and Python (Pandas, NumPy, Matplotlib, Seaborn) skills.
• Experience with data visualization tools (Tableau, Power BI, or Plotly).
• Strong foundation in statistics, hypothesis testing, and A/B testing.
• Outstanding presentation, storytelling, and communication skills."""
    }

    with open(jd_path, "w", encoding="utf-8") as f:
        json.dump(jds, f, indent=2)

    print(f"Sample data generated in {output_dir}")


if __name__ == "__main__":
    create_sample_resumes(os.path.join(os.path.dirname(__file__)))
