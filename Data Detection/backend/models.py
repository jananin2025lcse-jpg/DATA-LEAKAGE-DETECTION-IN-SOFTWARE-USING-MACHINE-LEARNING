from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class FileTransfer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    filename = db.Column(db.String(200), nullable=False)
    encrypted_path = db.Column(db.String(500), nullable=False)
    status = db.Column(db.String(50), default='safe') # safe, suspicious, blocked
    classification_score = db.Column(db.Float, nullable=True)
    transfer_time = db.Column(db.DateTime, default=datetime.utcnow)
    file_size = db.Column(db.Integer) # in bytes

class SystemLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(100)) # e.g., 'leakage_detected', 'login_attempt'
    description = db.Column(db.Text)
    severity = db.Column(db.String(50)) # info, warning, critical
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
