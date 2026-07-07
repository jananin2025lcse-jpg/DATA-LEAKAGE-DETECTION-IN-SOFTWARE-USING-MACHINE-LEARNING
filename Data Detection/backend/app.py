now ifrom flask import Flask, request, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
import os
import uuid
from datetime import datetime

from config import Config
from models import db, User, FileTransfer, SystemLog
from encryption import AESCipher
from ml_module import LeakageDetector
from leaky_bucket import LeakyBucket

print(">>> Initializing SecureLeak Backend Server...")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, '..', 'frontend'))

app = Flask(__name__, 
            static_folder=FRONTEND_DIR, 
            static_url_path='')
app.config.from_object(Config)

@app.before_request
def log_request():
    print(f"Request: {request.method} {request.path}")

@app.route('/')
def index():
    path = os.path.join(FRONTEND_DIR, 'index.html')
    if os.path.exists(path):
        return send_file(path)
    return f"Index Not Found at {path}", 404

CORS(app)
db.init_app(app)
mail = Mail(app)

# Initialize modules
cipher = AESCipher(app.config['AES_KEY'])
detector = LeakageDetector()
network_bucket = LeakyBucket(capacity=10000, leak_rate=50)

# Ensure folders exist
UPLOAD_FOLDER = 'uploads'
ENCRYPTED_FOLDER = 'encrypted_data'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(ENCRYPTED_FOLDER, exist_ok=True)

with app.app_context():
    db.create_all()

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(email=data['email']).first():
        return jsonify({"message": "User already exists"}), 400
    
    hashed_pw = generate_password_hash(data['password'], method='pbkdf2:sha256')
    new_user = User(
        username=data['username'],
        email=data['email'],
        password=hashed_pw
    )
    db.session.add(new_user)
    db.session.commit()
    print(f"User {data['email']} registered successfully.")
    return jsonify({"message": "User registered. Please verify your email."}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(email=data['email']).first()
    if user and check_password_hash(user.password, data['password']):
        return jsonify({
            "message": "Login successful",
            "user": {"id": user.id, "username": user.username, "email": user.email}
        }), 200
    return jsonify({"message": "Invalid credentials"}), 401

@app.route('/api/transfer/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"message": "No file part"}), 400
    
    file = request.files['file']
    sender_id = request.form.get('sender_id')
    receiver_email = request.form.get('receiver_email')
    
    receiver = User.query.filter_by(email=receiver_email).first()
    if not receiver:
        return jsonify({"message": "Receiver not found"}), 404

    file_size = len(file.read())
    file.seek(0)
    
    if not network_bucket.add_token(file_size / 1024):
        log = SystemLog(event_type='burst_detected', description=f"Transfer from {sender_id} blocked", severity='warning')
        db.session.add(log)
        db.session.commit()
        return jsonify({"message": "Network traffic too high."}), 429

    filename = str(uuid.uuid4()) + "_" + file.filename
    temp_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(temp_path)

    file_content = ""
    try:
        with open(temp_path, 'rb') as f:
            file_content = f.read().decode('utf-8', errors='ignore')
    except: pass
        
    has_sensitive = detector.scan_content(file_content)
    transfer_freq = FileTransfer.query.filter_by(sender_id=sender_id).count() 
    user_risk = 0.1 
    hour = datetime.now().hour
    
    classification, score = detector.predict([file_size / 1024, transfer_freq, user_risk, hour, has_sensitive])
    
    if classification == 'leakage':
        log = SystemLog(event_type='leakage_prevented', description=f"Blocked leak from user {sender_id}.", severity='critical')
        db.session.add(log)
        new_transfer = FileTransfer(
            sender_id=sender_id, receiver_id=receiver.id, filename=file.filename,
            encrypted_path="BLOCKED", status='leakage', classification_score=score, file_size=file_size
        )
        db.session.add(new_transfer)
        db.session.commit()
        os.remove(temp_path)
        return jsonify({"message": "File transfer blocked!", "status": classification, "score": score}), 403

    encrypted_filename = filename + ".enc"
    encrypted_path = os.path.join(ENCRYPTED_FOLDER, encrypted_filename)
    cipher.encrypt_file(temp_path, encrypted_path)
    os.remove(temp_path)

    new_transfer = FileTransfer(
        sender_id=sender_id, receiver_id=receiver.id, filename=file.filename,
        encrypted_path=encrypted_path, status=classification, classification_score=score, file_size=file_size
    )
    db.session.add(new_transfer)
    log = SystemLog(event_type='transfer_authorized', description=f"File {file.filename} securely encrypted.", severity='info')
    db.session.add(log)
    db.session.commit()

    return jsonify({
        "message": "File uploaded and encrypted", "status": classification, "transfer_id": new_transfer.id
    }), 200

@app.route('/api/transfer/list/<int:user_id>', methods=['GET'])
def list_files(user_id):
    transfers = FileTransfer.query.filter((FileTransfer.receiver_id == user_id) | (FileTransfer.sender_id == user_id)).order_by(FileTransfer.transfer_time.desc()).all()
    result = []
    for t in transfers:
        other_party = "Unknown"
        if t.sender_id == user_id:
            direction = "sent"
            dest = User.query.get(t.receiver_id)
            if dest: other_party = dest.email
        else:
            direction = "received"
            src = User.query.get(t.sender_id)
            if src: other_party = src.email
        result.append({"id": t.id, "filename": t.filename, "direction": direction, "other_party": other_party, "time": t.transfer_time, "status": t.status})
    return jsonify(result), 200

@app.route('/api/transfer/download/<int:transfer_id>', methods=['GET'])
def download_file(transfer_id):
    transfer = FileTransfer.query.get(transfer_id)
    if not transfer: return jsonify({"message": "File not found"}), 404
    temp_decrypt_path = os.path.join(UPLOAD_FOLDER, "dec_" + transfer.filename)
    cipher.decrypt_file(transfer.encrypted_path, temp_decrypt_path)
    return send_file(temp_decrypt_path, as_attachment=True, download_name=transfer.filename)

@app.route('/api/transfer/download_encrypted/<int:transfer_id>', methods=['GET'])
def download_encrypted(transfer_id):
    print(f"Processing download_encrypted request for ID: {transfer_id}")
    transfer = FileTransfer.query.get(transfer_id)
    if not transfer: return jsonify({"message": "File not found"}), 404
    if not os.path.exists(transfer.encrypted_path): return jsonify({"message": "Encrypted file missing"}), 404
    return send_file(transfer.encrypted_path, as_attachment=True, download_name=transfer.filename + ".enc")

@app.route('/api/admin/logs', methods=['GET'])
def get_logs():
    logs = SystemLog.query.order_by(SystemLog.timestamp.desc()).all()
    return jsonify([{"type": l.event_type, "desc": l.description, "severity": l.severity, "time": l.timestamp} for l in logs])

@app.errorhandler(404)
def page_not_found(e):
    print(f"NOT FOUND: {request.path}")
    return "Custom 404 Error: The route " + request.path + " does not exist in the system core.", 404

if __name__ == '__main__':
    app.run(debug=True, port=5001)
