import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")

# temperature=0 makes output deterministic - same input always gives same output
generation_config = genai.types.GenerationConfig(
    temperature=0,
    top_p=1,
    top_k=1
)

def analyze_resume(resume_text):
    prompt = f"""
    You are a professional resume reviewer. Analyze the resume below and respond
    ONLY with valid JSON, no markdown fences, no preamble, in this exact structure:

    {{
      "overall_score": <integer 0-100>,
      "executive_summary": "<2 sentences max, plain and direct>",
      "top_strengths": ["<max 8 words>", "<max 8 words>", "<max 8 words>"],
      "main_improvements": ["<max 12 words>", "<max 12 words>", "<max 12 words>"],
      "recommended_roles": [
        {{"role": "<role name>", "reason": "<max 8 words>"}},
        {{"role": "<role name>", "reason": "<max 8 words>"}},
        {{"role": "<role name>", "reason": "<max 8 words>"}}
      ]
    }}

    Be consistent: if you see this exact resume again, give the exact same score and analysis.

    Resume:
    {resume_text}
    """
    response = model.generate_content(prompt, generation_config=generation_config)
    text = response.text.strip()
    text = re.sub(r"^```json|```$", "", text, flags=re.MULTILINE).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {
            "overall_score": 0,
            "executive_summary": "Could not parse AI response. Please try again.",
            "top_strengths": [],
            "main_improvements": [],
            "recommended_roles": []
        }
