# SkillLink - AI Resume & Job Connector for Blue-Collar Workers

## Overview

SkillLink is a Flask-based web application designed to empower blue-collar workers (plumbers, electricians, mechanics, carpenters, welders, etc.) by helping them create professional, ATS-friendly resumes and connect with relevant job opportunities. The platform uses AI-powered conversational interfaces to guide workers through resume creation, making it accessible for users with limited technical skills or literacy. Employers can post jobs and receive AI-ranked candidate recommendations based on skill matching.

**Core Value Proposition:**
- Voice-enabled resume creation for workers with low literacy
- AI-powered conversational guidance using Google Gemini
- Smart job-candidate matching using AI scoring algorithms
- Mobile-first, responsive design for low-end devices
- Multilingual support (English/Hindi)

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Framework
- **Backend**: Flask web framework with SQLAlchemy ORM
- **Authentication**: Flask-Login for session management with dual user types (workers and employers)
- **Database**: SQLite for data persistence (development-ready, production should migrate to PostgreSQL)
- **AI Integration**: Google Gemini API for conversational resume building and job matching

### Data Models

**User (Worker) Model:**
- Stores worker profile information (name, phone, trade, skills, experience, location)
- Supports conversation history for AI interactions
- Tracks resume content and completion status
- Phone number serves as unique identifier (no password authentication)

**Organization (Employer) Model:**
- Company information with password-based authentication
- Location tracking (city/state for job matching)
- Verification status for trusted employers

**Job Model:**
- Job postings with detailed requirements (trade, skills, experience, salary)
- Location-based fields for geographic matching
- Active/inactive status for posting management

**Application Model:**
- Tracks job applications with status workflow (pending → viewed → contacted)
- Unique constraint preventing duplicate applications

### Core Features Architecture

**Resume Building Flow:**
1. Worker registers with minimal information (phone, name, trade, location)
2. AI assistant conducts conversational interview to extract resume details
3. System generates structured resume content from conversation
4. Worker can preview, edit, and download PDF resume
5. Resume data stored for job matching algorithms

**Job Matching Algorithm:**
- AI-powered scoring system (1-10 scale) comparing worker skills against job requirements
- Considers trade alignment, experience match, skill overlap, and location proximity
- Jobs ranked by match score for personalized recommendations
- Bidirectional matching: workers see best jobs, employers see best candidates

**PDF Generation:**
- ReportLab library creates professional, ATS-optimized PDF resumes
- Structured formatting with clear sections (contact, experience, skills, certifications)
- Consistent styling for professional appearance

### Security & Session Management
- Flask sessions with configurable secret key (environment-based)
- Dual authentication paths for workers (phone-based) and employers (email/password)
- User type stored in session to route authentication correctly
- CSRF protection via Flask forms

### UI/UX Design Patterns
- Bootstrap 5 for responsive, mobile-first interface
- Progressive enhancement: works without JavaScript, enhanced with it
- Voice input support via Web Speech API (browser-based, no backend processing)
- Auto-dismissing alerts for better UX
- Form validation both client and server-side

## External Dependencies

### AI Services
- **Google Gemini API** (gemini-1.5-flash model): Powers conversational resume builder and job matching intelligence
  - Requires `GEMINI_API_KEY` environment variable
  - Gracefully degrades when API key unavailable
  - Used for: question generation, response parsing, skill extraction

### Frontend Libraries
- **Bootstrap 5.3.0**: UI framework (CDN-hosted)
- **Web Speech API**: Browser-native voice input (no external dependency)

### Python Packages
- **Flask**: Core web framework
- **Flask-SQLAlchemy**: ORM for database operations
- **Flask-Login**: User session management
- **google-generativeai**: Gemini API client
- **ReportLab**: PDF generation library
- **Werkzeug**: Password hashing and security utilities

### Storage
- **SQLite Database**: Default data persistence (`skilllink.db`)
  - Simple file-based storage for development
  - Should migrate to PostgreSQL/MySQL for production scale
- **File System**: Resume PDFs stored in `static/resumes/` directory

### Configuration Requirements
- **SESSION_SECRET**: Flask session encryption key (environment variable, falls back to dev default)
- **GEMINI_API_KEY**: Google AI API key (optional, disables AI features if missing)
- **Upload folder**: Configurable path for resume storage (default: `static/resumes`)
- **Max upload size**: 16MB limit for file uploads

### Deployment Considerations
- Static file serving for CSS/JS via Flask (production should use nginx/CDN)
- Database migrations not implemented (manual schema updates required)
- No caching layer (consider Redis for production)
- Session storage in Flask (consider external session store for scale)

## Recent Changes (October 2025)

### Critical Bug Fix - Conversation History Persistence
- **Issue**: ResumeAssistant was losing conversation context between requests, preventing resume completion
- **Resolution**: Modified `/worker/chat` route to restore conversation history from database before each AI interaction
- **Impact**: AI assistant can now properly track conversation progress and emit "COMPLETE" signal to trigger resume generation
- **Files Modified**: `app.py`, `models/user.py`

### Implementation Status
✅ Complete worker registration and phone-based authentication
✅ AI-powered conversational resume builder with Gemini integration
✅ Voice input support using Web Speech API
✅ Resume preview, editing, and PDF download functionality
✅ Employer registration with password authentication
✅ Job posting and management dashboard
✅ AI-powered job matching algorithm (1-10 scoring)
✅ Application tracking system
✅ Multilingual support (English/Hindi) framework
✅ Mobile-responsive Bootstrap UI

### Environment Setup
- **Required Secrets**: `GEMINI_API_KEY` (for AI features), `SESSION_SECRET` (optional, has default)
- **Database**: SQLite (`skilllink.db`) auto-created on first run
- **Port**: Application runs on port 5000
- **Workflow**: "SkillLink Server" configured and running

### Known Limitations & Future Enhancements
- Translation feature present but needs manual implementation for all UI text
- No email/SMS notifications yet (planned for v2)
- Worker portfolio/photo uploads not implemented
- No admin panel for employer verification
- Consider rate limiting for API calls in production