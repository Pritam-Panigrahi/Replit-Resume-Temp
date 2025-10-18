from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db
from models.user import User
from models.organization import Organization
from models.job import Job, Application
from config import Config
from utils.ai_assistant import ResumeAssistant, calculate_job_match_score
from utils.pdf_generator import generate_resume_pdf
import os
import json
from datetime import datetime

# add Gemini client
import google.generativeai as genai

app = Flask(__name__)
app.config.from_object(Config)

# Hardcoded GEMINI API KEY (inserted here)
os.environ['GEMINI_API_KEY'] = 'AIzaSyCbLQotCTUSbiVINFtP33Lblu5FlqDOBcI'
app.config['GEMINI_API_KEY'] = os.environ['GEMINI_API_KEY']

# Configure google generative ai and instantiate model safely
try:
    genai.configure(api_key=app.config['GEMINI_API_KEY'])
    # Use the correct model name
    gemini_model = genai.GenerativeModel("gemini-1.5-flash")

    # Optional: list available models (safe to run at startup; wrapped in try)
    try:
        for m in genai.list_models():
            print("Gemini model available:", getattr(m, "name", m))
    except Exception as e:
        # non-fatal: continue if listing fails (network/auth issues)
        print("Warning: could not list Gemini models:", e)
except Exception as e:
    gemini_model = None
    print("Warning: Gemini client not configured:", e)

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'index'

@login_manager.user_loader
def load_user(user_id):
    user_type = session.get('user_type')
    if user_type == 'worker':
        return User.query.get(int(user_id))
    elif user_type == 'employer':
        return Organization.query.get(int(user_id))
    return None

with app.app_context():
    db.create_all()
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/worker/register', methods=['GET', 'POST'])
def worker_register():
    if request.method == 'POST':
        phone = request.form.get('phone')
        
        existing_user = User.query.filter_by(phone=phone).first()
        if existing_user:
            session['user_id'] = existing_user.id
            session['user_type'] = 'worker'
            login_user(existing_user)
            
            if existing_user.profile_completed:
                return redirect(url_for('worker_jobs'))
            else:
                return redirect(url_for('worker_chat'))
        
        user = User(
            name=request.form.get('name', ''),
            phone=phone,
            trade=request.form.get('trade', ''),
            location=request.form.get('location', ''),
            preferred_language=request.form.get('language', 'en')
        )
        
        db.session.add(user)
        db.session.commit()
        
        session['user_id'] = user.id
        session['user_type'] = 'worker'
        login_user(user)
        
        return redirect(url_for('worker_chat'))
    
    return render_template('worker/register.html', trades=Config.TRADES)

@app.route('/worker/chat', methods=['GET', 'POST'])
@login_required
def worker_chat():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    
    if request.method == 'POST':
        user_message = request.form.get('message', '').strip()
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        conversation = user.conversation_history or ''
        conversation += f"\nUser: {user_message}"
        
        assistant = ResumeAssistant()
        
        if user.conversation_history:
            lines = user.conversation_history.strip().split('\n')
            for line in lines:
                if line.strip():
                    assistant.conversation_history.append(line.strip())
        
        user_data = {
            'name': user.name,
            'trade': user.trade,
            'location': user.location,
            'experience_years': user.experience_years,
            'skills': user.skills,
            'certifications': user.certifications,
            'email': user.email,
            'city': user.city,
            'state': user.state
        }
        
        response = assistant.ask_next_question(user_message, user_data)
        
        conversation += f"\nAssistant: {response}"
        user.conversation_history = conversation
        db.session.commit()
        
        if response == 'COMPLETE':
            extracted_data = assistant.extract_structured_data(conversation)
            
            user.name = extracted_data.get('name', user.name)
            user.trade = extracted_data.get('trade', user.trade)
            user.experience_years = extracted_data.get('experience_years', 0)
            user.skills = ', '.join(extracted_data.get('skills', [])) if isinstance(extracted_data.get('skills'), list) else extracted_data.get('skills', '')
            user.certifications = ', '.join(extracted_data.get('certifications', [])) if isinstance(extracted_data.get('certifications'), list) else extracted_data.get('certifications', '')
            user.email = extracted_data.get('email', user.email)
            user.city = extracted_data.get('city', user.city)
            user.state = extracted_data.get('state', user.state)
            user.location = extracted_data.get('location', user.location)
            
            if user.skills:
                user.skills = assistant.enhance_skills(user.skills, user.trade)
            
            resume_text = assistant.generate_ats_resume({
                'name': user.name,
                'trade': user.trade,
                'experience_years': user.experience_years,
                'skills': user.skills,
                'certifications': user.certifications,
                'work_history': extracted_data.get('work_history', ''),
                'location': user.location,
                'phone': user.phone,
                'email': user.email
            })
            
            user.resume_text = resume_text
            db.session.commit()
            
            return jsonify({
                'response': 'Your resume is ready! Redirecting to preview...',
                'complete': True,
                'redirect': url_for('worker_resume_preview')
            })
        
        return jsonify({'response': response, 'complete': False})
    
    conversation = user.conversation_history or ''
    history = []
    
    if conversation:
        lines = conversation.strip().split('\n')
        for line in lines:
            if line.startswith('User: '):
                history.append({'type': 'user', 'message': line[6:]})
            elif line.startswith('Assistant: '):
                history.append({'type': 'assistant', 'message': line[11:]})
    
    return render_template('worker/chat.html', history=history, user=user)

@app.route('/worker/resume/preview')
@login_required
def worker_resume_preview():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    return render_template('worker/resume_preview.html', user=user)

@app.route('/worker/resume/save', methods=['POST'])
@login_required
def worker_resume_save():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    user.profile_completed = True
    db.session.commit()
    
    flash('Resume saved successfully!', 'success')
    return redirect(url_for('worker_jobs'))

@app.route('/worker/resume/edit', methods=['GET', 'POST'])
@login_required
def worker_resume_edit():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    
    if request.method == 'POST':
        user.name = request.form.get('name', user.name)
        user.trade = request.form.get('trade', user.trade)
        user.experience_years = int(request.form.get('experience_years', 0))
        user.skills = request.form.get('skills', user.skills)
        user.certifications = request.form.get('certifications', user.certifications)
        user.email = request.form.get('email', user.email)
        user.location = request.form.get('location', user.location)
        user.resume_text = request.form.get('resume_text', user.resume_text)
        
        db.session.commit()
        flash('Resume updated successfully!', 'success')
        return redirect(url_for('worker_resume_preview'))
    
    return render_template('worker/edit_resume.html', user=user, trades=Config.TRADES)

@app.route('/worker/resume/download')
@login_required
def worker_resume_download():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    
    filename = f"{user.name.replace(' ', '_')}_Resume.pdf"
    output_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    user_data = {
        'name': user.name,
        'phone': user.phone,
        'email': user.email,
        'location': user.location
    }
    
    generate_resume_pdf(user_data, user.resume_text, output_path)
    
    return send_file(output_path, as_attachment=True, download_name=filename)

@app.route('/worker/jobs')
@login_required
def worker_jobs():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    
    if not user.profile_completed:
        flash('Please complete your profile first', 'warning')
        return redirect(url_for('worker_chat'))
    
    jobs = Job.query.filter_by(is_active=True).all()
    
    user_profile = {
        'trade': user.trade,
        'experience_years': user.experience_years,
        'skills': user.skills,
        'city': user.city,
        'state': user.state
    }
    
    job_matches = []
    for job in jobs:
        score = calculate_job_match_score(user_profile, job)
        job_matches.append({
            'job': job,
            'score': score,
            'applied': Application.query.filter_by(user_id=user.id, job_id=job.id).first() is not None
        })
    
    job_matches.sort(key=lambda x: x['score'], reverse=True)
    
    return render_template('worker/jobs.html', job_matches=job_matches, user=user)

@app.route('/worker/apply/<int:job_id>', methods=['POST'])
@login_required
def worker_apply(job_id):
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    
    existing_application = Application.query.filter_by(user_id=user.id, job_id=job_id).first()
    if existing_application:
        flash('You have already applied for this job', 'info')
        return redirect(url_for('worker_jobs'))
    
    application = Application(user_id=user.id, job_id=job_id)
    db.session.add(application)
    db.session.commit()
    
    flash('Application submitted successfully!', 'success')
    return redirect(url_for('worker_jobs'))

@app.route('/worker/applications')
@login_required
def worker_applications():
    if session.get('user_type') != 'worker':
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    applications = Application.query.filter_by(user_id=user.id).order_by(Application.applied_at.desc()).all()
    
    return render_template('worker/applications.html', applications=applications)

@app.route('/employer/register', methods=['GET', 'POST'])
def employer_register():
    if request.method == 'POST':
        email = request.form.get('email')
        
        existing_org = Organization.query.filter_by(email=email).first()
        if existing_org:
            flash('Organization already registered. Please login.', 'warning')
            return redirect(url_for('employer_login'))
        
        org = Organization(
            org_name=request.form.get('org_name'),
            contact_person=request.form.get('contact_person'),
            phone=request.form.get('phone'),
            email=email,
            location=request.form.get('location'),
            city=request.form.get('city'),
            state=request.form.get('state')
        )
        org.set_password(request.form.get('password'))
        
        db.session.add(org)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('employer_login'))
    
    return render_template('employer/register.html')

@app.route('/employer/login', methods=['GET', 'POST'])
def employer_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        org = Organization.query.filter_by(email=email).first()
        
        if org and org.check_password(password):
            session['user_id'] = org.id
            session['user_type'] = 'employer'
            login_user(org)
            return redirect(url_for('employer_dashboard'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('employer/login.html')

@app.route('/employer/logout')
@login_required
def employer_logout():
    logout_user()
    session.clear()
    return redirect(url_for('index'))

@app.route('/employer/dashboard')
@login_required
def employer_dashboard():
    if session.get('user_type') != 'employer':
        return redirect(url_for('index'))
    
    org = Organization.query.get(current_user.id)
    jobs = Job.query.filter_by(org_id=org.id).order_by(Job.posted_at.desc()).all()
    
    job_stats = []
    for job in jobs:
        application_count = Application.query.filter_by(job_id=job.id).count()
        job_stats.append({
            'job': job,
            'applications': application_count
        })
    
    return render_template('employer/dashboard.html', org=org, job_stats=job_stats)

@app.route('/employer/jobs/post', methods=['GET', 'POST'])
@login_required
def employer_post_job():
    if session.get('user_type') != 'employer':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        job = Job(
            org_id=current_user.id,
            job_title=request.form.get('job_title'),
            trade=request.form.get('trade'),
            job_description=request.form.get('job_description'),
            skills_required=request.form.get('skills_required'),
            experience_required=int(request.form.get('experience_required', 0)),
            salary_range=request.form.get('salary_range'),
            location=request.form.get('location'),
            city=request.form.get('city'),
            state=request.form.get('state')
        )
        
        db.session.add(job)
        db.session.commit()
        
        flash('Job posted successfully!', 'success')
        return redirect(url_for('employer_dashboard'))
    
    return render_template('employer/post_job.html', trades=Config.TRADES)

@app.route('/employer/jobs/<int:job_id>/matches')
@login_required
def employer_job_matches(job_id):
    if session.get('user_type') != 'employer':
        return redirect(url_for('index'))
    
    job = Job.query.get_or_404(job_id)
    
    if job.org_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('employer_dashboard'))
    
    applications = Application.query.filter_by(job_id=job_id).all()
    
    candidates = []
    for app in applications:
        user = User.query.get(app.user_id)
        if user:
            user_profile = {
                'trade': user.trade,
                'experience_years': user.experience_years,
                'skills': user.skills,
                'city': user.city,
                'state': user.state
            }
            score = calculate_job_match_score(user_profile, job)
            candidates.append({
                'application': app,
                'user': user,
                'score': score
            })
    
    candidates.sort(key=lambda x: x['score'], reverse=True)
    
    return render_template('employer/matches.html', job=job, candidates=candidates)

@app.route('/employer/jobs/<int:job_id>/delete', methods=['POST'])
@login_required
def employer_delete_job(job_id):
    if session.get('user_type') != 'employer':
        return redirect(url_for('index'))
    
    job = Job.query.get_or_404(job_id)
    
    if job.org_id != current_user.id:
        flash('Unauthorized access', 'danger')
        return redirect(url_for('employer_dashboard'))
    
    db.session.delete(job)
    db.session.commit()
    
    flash('Job deleted successfully', 'success')
    return redirect(url_for('employer_dashboard'))

@app.route('/worker/logout')
@login_required
def worker_logout():
    logout_user()
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
