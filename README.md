# SkillLink - AI Resume & Job Connector for Blue-Collar Workers

An AI-powered Flask application that helps blue-collar workers create professional resumes and connect with job opportunities.

## Features

### For Workers
- 🎤 **Voice Input Support**: Create resumes using voice (Web Speech API)
- 🤖 **AI-Powered Resume Builder**: Conversational interface with Gemini AI
- 📄 **Professional Resume Generation**: ATS-optimized resumes with PDF download
- 🎯 **Smart Job Matching**: AI-ranked job recommendations based on skills
- 🌐 **Multilingual Support**: English and Hindi interface
- 📱 **Mobile-Responsive**: Optimized for low-end devices

### For Employers
- 📝 **Easy Job Posting**: Simple interface to post job opportunities
- 👥 **Candidate Matching**: AI-scored candidate recommendations
- 📊 **Application Tracking**: Manage and track applications
- 📞 **Direct Contact**: Access to candidate contact information

## Setup Instructions

### Prerequisites
- Python 3.11+
- Gemini API Key (optional, for AI features)

### Installation

1. **Install Dependencies** (already done):
   ```bash
   pip install flask flask-sqlalchemy flask-login google-generativeai reportlab werkzeug
   ```

2. **Set up Gemini API Key** (optional):
   - Get your API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Set the environment variable:
     ```bash
     export GEMINI_API_KEY='your-api-key-here'
     ```

3. **Run the Application**:
   ```bash
   python app.py
   ```

4. **Access the Application**:
   - Open your browser to `http://localhost:5000`

## Project Structure

```
skilllink/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── models/                     # Database models
│   ├── user.py                # Worker model
│   ├── organization.py        # Employer model
│   └── job.py                 # Job and Application models
├── utils/                      # Utility functions
│   ├── ai_assistant.py        # Gemini AI integration
│   └── pdf_generator.py       # PDF resume generation
├── templates/                  # HTML templates
│   ├── worker/                # Worker interface templates
│   └── employer/              # Employer interface templates
└── static/                     # CSS, JS, and assets
    ├── css/
    ├── js/
    └── resumes/               # Generated PDF resumes
```

## Usage

### Worker Flow
1. Register with phone number and basic details
2. Chat with AI to build your resume
3. Preview and edit your resume
4. Download PDF resume
5. Browse AI-matched job opportunities
6. Apply to jobs with one click

### Employer Flow
1. Register your organization
2. Login to dashboard
3. Post job opportunities
4. View AI-matched candidates
5. Contact suitable candidates

## Technologies Used

- **Backend**: Flask, SQLAlchemy, Flask-Login
- **Database**: SQLite
- **AI**: Google Gemini API
- **PDF Generation**: ReportLab
- **Frontend**: Bootstrap 5, Vanilla JavaScript
- **Voice Input**: Web Speech API

## AI Features

- **Conversational Resume Builder**: Multi-turn dialogue to extract resume information
- **Skill Enhancement**: AI expands and standardizes skill descriptions
- **Job Matching**: Intelligent scoring based on skills, experience, and location
- **Resume Generation**: Creates ATS-optimized professional resumes
- **Multilingual Translation**: English/Hindi support

## Database Schema

- **Users**: Worker profiles with skills and experience
- **Organizations**: Employer accounts
- **Jobs**: Job postings with requirements
- **Applications**: Worker job applications

## License

MIT License - Feel free to use and modify for your needs.
