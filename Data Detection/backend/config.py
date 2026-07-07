import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-secret-key-12345')
    SQLALCHEMY_DATABASE_URI = 'sqlite:///data_leakage.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Mail Config (Generic example, user should update with real creds)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_USERNAME')

    AES_KEY = os.environ.get('AES_KEY', '0123456789abcdef0123456789abcdef') # 32 bytes for AES-256
