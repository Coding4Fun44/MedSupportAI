from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func
from datetime import datetime, timedelta
import pytz
from datetime import datetime

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))
    first_name = db.Column(db.String(150))
    last_name = db.Column(db.String(150))
    gender = db.Column(db.String(150))
    age = db.Column(db.Integer)
    hypertension = db.Column(db.String(150))
    heart_disease = db.Column(db.String(150))
    smoking_status = db.Column(db.String(150))
    bmi = db.Column(db.Float)
    hba1c_level = db.Column(db.Float)
    blood_glucose_level = db.Column(db.Float)
    ever_married = db.Column(db.String(150))
    work_type = db.Column(db.String(150))
    residence_type = db.Column(db.String(150))

class Symptom_data(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    symptom = db.Column(db.String(150))
    reported_at = db.Column(db.DateTime)
    
class Disease_data(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    disease = db.Column(db.String(150))
    reported_at = db.Column(db.DateTime)

class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    symptoms = db.Column(db.JSON, nullable=True)
    symptoms_mapped = db.Column(db.JSON, nullable=True)
    disease = db.Column(db.String(100), nullable=True)

class ChatSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), default="Chat")
    session_id = db.Column(db.String(128), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    created_at = db.Column(db.DateTime)

class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(128), db.ForeignKey('chat_session.session_id'), nullable=False)
    sender = db.Column(db.String(10))
    message = db.Column(db.Text)
    