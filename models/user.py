from models import db
from datetime import datetime
from flask_login import UserMixin

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(200))
    trade = db.Column(db.String(100), nullable=False)
    experience_years = db.Column(db.Integer, default=0)
    skills = db.Column(db.Text, default='')
    certifications = db.Column(db.Text)
    location = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    preferred_language = db.Column(db.String(10), default='en')
    resume_text = db.Column(db.Text)
    conversation_history = db.Column(db.Text)
    profile_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    applications = db.relationship('Application', backref='user', lazy=True)
    
    def __repr__(self):
        return f'<User {self.name}>'
