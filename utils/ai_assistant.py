import google.generativeai as genai
import json
import os

class ResumeAssistant:
    def __init__(self):
        api_key = os.environ.get('GEMINI_API_KEY')
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        self.conversation_history = []
    
    def ask_next_question(self, user_response=None, user_data=None):
        if not self.model:
            return "Please configure GEMINI_API_KEY to use AI features."
        
        if user_data is None:
            user_data = {}
        
        if user_response:
            self.conversation_history.append(f"User: {user_response}")
        
        prompt = f"""
You are helping a blue-collar worker create their resume in a friendly, conversational way.

Previous conversation:
{chr(10).join(self.conversation_history[-6:])}

Information collected so far:
{json.dumps(user_data, indent=2)}

Based on what we know, ask the NEXT relevant question to complete their profile.
Questions should be simple, clear, and in conversational tone.

Focus on collecting:
- Full name (if not provided)
- Trade/occupation (e.g., plumber, electrician, carpenter)
- Years of experience
- Key skills (ask them to describe what they can do)
- Certifications or training (if any)
- Previous work/employers (brief)
- Location (city, state)
- Contact (phone, email)

If all essential information is collected, respond with exactly: "COMPLETE"
Otherwise, ask ONE clear question.

Response format: Just the question, nothing else.
"""
        
        try:
            response = self.model.generate_content(prompt)
            question = response.text.strip()
            self.conversation_history.append(f"Assistant: {question}")
            return question
        except Exception as e:
            return f"Error: {str(e)}"
    
    def extract_structured_data(self, conversation):
        if not self.model:
            return {}
        
        prompt = f"""
From this conversation, extract structured resume information:

{conversation}

Return ONLY a valid JSON object with these fields (use empty strings or empty arrays if information not provided):
{{
    "name": "",
    "trade": "",
    "experience_years": 0,
    "skills": [],
    "certifications": [],
    "work_history": "",
    "location": "",
    "city": "",
    "state": "",
    "phone": "",
    "email": "",
    "summary": ""
}}

Return only the JSON, no other text.
"""
        
        try:
            response = self.model.generate_content(prompt)
            json_str = response.text.strip()
            if json_str.startswith('```json'):
                json_str = json_str.split('```json')[1].split('```')[0].strip()
            elif json_str.startswith('```'):
                json_str = json_str.split('```')[1].split('```')[0].strip()
            
            data = json.loads(json_str)
            return data
        except Exception as e:
            print(f"Error extracting data: {e}")
            return {}
    
    def enhance_skills(self, raw_skills, trade):
        if not self.model:
            return raw_skills
        
        prompt = f"""
A {trade} mentioned these skills: {raw_skills}

1. Standardize the skill names (e.g., "fixing pipes" → "Plumbing Repairs")
2. Add 2-3 related skills they likely have based on the trade
3. Return as a comma-separated list

Return only the skills list, nothing else.
"""
        
        try:
            response = self.model.generate_content(prompt)
            enhanced = response.text.strip()
            return enhanced
        except:
            return raw_skills
    
    def generate_ats_resume(self, user_data):
        if not self.model:
            return "Resume generation unavailable. Please configure GEMINI_API_KEY."
        
        prompt = f"""
Create a professional, ATS-optimized resume for:

Name: {user_data.get('name', '')}
Trade: {user_data.get('trade', '')}
Experience: {user_data.get('experience_years', 0)} years
Skills: {user_data.get('skills', '')}
Certifications: {user_data.get('certifications', '')}
Work History: {user_data.get('work_history', '')}
Location: {user_data.get('location', '')}
Phone: {user_data.get('phone', '')}
Email: {user_data.get('email', '')}

Requirements:
1. Use standard section headers (PROFESSIONAL SUMMARY, EXPERIENCE, SKILLS, CERTIFICATIONS)
2. Include action verbs and specific achievements
3. Format for ATS scanning (no tables, simple formatting)
4. Highlight safety certifications and compliance knowledge
5. Keep professional yet accessible language
6. Maximum 1 page equivalent

Return formatted resume text with clear sections.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            return f"Error generating resume: {str(e)}"
    
    def translate_text(self, text, target_language='hi'):
        if not self.model:
            return text
        
        lang_name = 'Hindi' if target_language == 'hi' else 'English'
        
        prompt = f"""
Translate the following text to {lang_name}:

{text}

Maintain professional tone suitable for job applications.
Return only the translated text, nothing else.
"""
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except:
            return text

def calculate_job_match_score(user_profile, job):
    if not os.environ.get('GEMINI_API_KEY'):
        trade_match = 1.0 if user_profile.get('trade', '').lower() == job.trade.lower() else 0.3
        
        user_skills = set(s.strip().lower() for s in user_profile.get('skills', '').split(','))
        job_skills = set(s.strip().lower() for s in job.skills_required.split(','))
        skill_match = len(user_skills & job_skills) / max(len(job_skills), 1)
        
        exp_match = 1.0
        if job.experience_required:
            user_exp = user_profile.get('experience_years', 0)
            if user_exp >= job.experience_required:
                exp_match = 1.0
            else:
                exp_match = user_exp / job.experience_required if job.experience_required > 0 else 0.5
        
        location_match = 0.5
        if user_profile.get('city', '').lower() == job.city.lower():
            location_match = 1.0
        elif user_profile.get('state', '').lower() == job.state.lower():
            location_match = 0.7
        
        score = (trade_match * 0.4 + skill_match * 0.3 + exp_match * 0.2 + location_match * 0.1) * 10
        return round(score, 1)
    
    try:
        genai.configure(api_key=os.environ.get('GEMINI_API_KEY'))
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        prompt = f"""
        User Profile:
        - Trade: {user_profile.get('trade', '')}
        - Experience: {user_profile.get('experience_years', 0)} years
        - Skills: {user_profile.get('skills', '')}
        - Location: {user_profile.get('city', '')}, {user_profile.get('state', '')}
        
        Job Posting:
        - Title: {job.job_title}
        - Trade: {job.trade}
        - Required Skills: {job.skills_required}
        - Experience Required: {job.experience_required} years
        - Location: {job.city}, {job.state}
        
        Rate this job match for the candidate on a scale of 1-10 considering:
        1. Skill match (40% weight)
        2. Experience level fit (30% weight)
        3. Location proximity (20% weight)
        4. Trade alignment (10% weight)
        
        Return ONLY a single number between 1 and 10 (one decimal allowed).
        """
        
        response = model.generate_content(prompt)
        score_text = response.text.strip()
        score = float(score_text)
        return min(max(score, 1.0), 10.0)
    except:
        return 5.0
