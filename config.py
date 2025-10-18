import os

class Config:
    SECRET_KEY = os.environ.get('SESSION_SECRET') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///skilllink.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY') or 'AIzaSyCbLQotCTUSbiVINFtP33Lblu5FlqDOBcI'
    
    UPLOAD_FOLDER = 'static/resumes'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    TRADES = [
        'Plumber',
        'Electrician',
        'Carpenter',
        'Mechanic',
        'Welder',
        'Mason',
        'Painter',
        'HVAC Technician',
        'Heavy Equipment Operator',
        'Construction Worker',
        'Other'
    ]
