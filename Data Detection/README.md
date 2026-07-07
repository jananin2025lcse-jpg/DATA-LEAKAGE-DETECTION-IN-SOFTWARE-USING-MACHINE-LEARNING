# SecureLeak: AI-Assisted Data Leakage Detection Software

SecureLeak is an intelligent, secure communication platform designed to prevent unauthorized data exposure, detect insider threats, and ensure confidential file sharing.

## Key Features

1.  **Multi-Layer Security Architecture**:
    *   **User Authentication**: Secure registration, email verification, and login system.
    *   **AES Encryption**: All files are encrypted using AES-256 before transmission.
    *   **End-to-End Privacy**: Receivers only see decrypted content within the secure dashboard.

2.  **AI-Driven Anomaly Detection**:
    *   **ML Classifiers**: Utilizes Random Forest and XGBoost models to analyze transfer patterns.
    *   **Leakage Prevention**: Classes each transfer as `SAFE`, `SUSPICIOUS`, or `LEAKAGE`.
    *   **Automatic Blocking**: Potential leaks are flagged or blocked in real-time.

3.  **Network Flow Regulation**:
    *   **Leaky Bucket Algorithm**: Detects abnormal burst transmissions and regulates data flow to prevent data exfiltration.

4.  **Security Dashboards**:
    *   Professional React-style dashboard for users and administrators.
    *   Real-time security activity logs.

## Technical Stack

*   **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-Cors
*   **Security**: PyCryptodome (AES-256)
*   **AI/ML**: Scikit-Learn, XGBoost, Pandas
*   **Frontend**: React (Structured), HTML5, Vanilla CSS (Glassmorphism design)

## How to Run

1.  **Backend**:
    ```bash
    cd backend
    python app.py
    ```
2.  **Frontend**:
    Open `frontend/index.html` in any modern browser.

## AI Prediction Logic
The system analyzes:
- File Size
- Transfer Frequency
- User Risk Score
- Time of Transfer (Anomaly Detection)
