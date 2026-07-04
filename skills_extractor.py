import spacy

nlp = spacy.load("en_core_web_sm")

SKILL_KEYWORDS = [
    "python", "java", "sql", "machine learning", "deep learning",
    "streamlit", "react", "excel", "communication", "leadership",
    "data analysis", "aws", "docker", "git", "nlp"
]

def extract_skills(text):
    text_lower = text.lower()
    found_skills = [skill for skill in SKILL_KEYWORDS if skill in text_lower]
    return list(set(found_skills))
