def calculate_ats_score(resume_skills, job_skills):
    if not job_skills:
        return 0, []
    matched = [s for s in job_skills if s in resume_skills]
    missing = [s for s in job_skills if s not in resume_skills]
    score = round((len(matched) / len(job_skills)) * 100, 2)
    return score, missing

def get_performance_metrics(resume_text, resume_skills):
    word_count = len(resume_text.split())

    sections = ["experience", "education", "skills", "projects", "certification", "summary"]
    text_lower = resume_text.lower()
    sections_found = [s for s in sections if s in text_lower]

    has_email = "@" in resume_text
    has_numbers = any(char.isdigit() for char in resume_text)

    length_rating = "Good" if 300 <= word_count <= 900 else (
        "Too Short" if word_count < 300 else "Too Long"
    )

    return {
        "word_count": word_count,
        "length_rating": length_rating,
        "sections_found": sections_found,
        "total_skills_detected": len(resume_skills),
        "has_contact_info": has_email,
        "has_quantified_results": has_numbers
    }
