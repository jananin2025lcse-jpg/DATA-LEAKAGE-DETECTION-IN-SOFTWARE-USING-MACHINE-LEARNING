import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb
from sklearn.model_selection import train_test_split
import joblib
import os

class LeakageDetector:
    def __init__(self, model_dir='models'):
        self.model_dir = model_dir
        if not os.path.exists(model_dir):
            os.makedirs(model_dir)
        
        self.rf_path = os.path.join(model_dir, 'rf_model.pkl')
        self.xgb_path = os.path.join(model_dir, 'xgb_model.json')
        
        self.rf_model = None
        self.xgb_model = None
        
        self.load_models()

    def load_models(self):
        if os.path.exists(self.rf_path):
            self.rf_model = joblib.load(self.rf_path)
        if os.path.exists(self.xgb_path):
            self.xgb_model = xgb.XGBClassifier()
            self.xgb_model.load_model(self.xgb_path)

    def train_models(self, data=None):
        if data is None:
            # Generate synthetic data for demo
            # Features: file_size, transfer_frequency (count in last hour), 
            # user_risk_score, time_of_day (hour), entropy
            np.random.seed(42)
            n_samples = 1000
            
            file_size = np.random.uniform(1, 5000, n_samples) # 1KB to 5GB
            transfer_freq = np.random.poisson(5, n_samples)
            user_risk = np.random.uniform(0, 1, n_samples)
            hour = np.random.randint(0, 24, n_samples)
            
            # Label logic: high size + high freq + odd hours + sensitive content -> leakage
            sensitive_content = np.random.choice([0, 1], n_samples, p=[0.9, 0.1])
            
            leakage = ((file_size > 4000) & (transfer_freq > 10)) | \
                      ((user_risk > 0.8) & (hour < 5)) | \
                      (sensitive_content == 1) | \
                      (np.random.rand(n_samples) > 0.95) # some random noise
            
            leakage = leakage.astype(int)
            
            df = pd.DataFrame({
                'file_size': file_size,
                'transfer_freq': transfer_freq,
                'user_risk': user_risk,
                'hour': hour,
                'sensitive_content': sensitive_content,
                'label': leakage
            })
            X = df.drop('label', axis=1)
            y = df['label']
        else:
            X = data.drop('label', axis=1)
            y = data['label']

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

        # Random Forest
        self.rf_model = RandomForestClassifier(n_estimators=100)
        self.rf_model.fit(X_train, y_train)
        joblib.dump(self.rf_model, self.rf_path)

        # XGBoost
        self.xgb_model = xgb.XGBClassifier()
        self.xgb_model.fit(X_train, y_train)
        self.xgb_model.save_model(self.xgb_path)
        
        return "Models trained successfully"

    def scan_content(self, content):
        """
        Scan text content for sensitive patterns (PII, keywords)
        """
        import re
        patterns = [
            r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', # Credit Card
            r'\b\d{3}-\d{2}-\d{4}\b', # SSN
            r'(?i)password\s*[:=]\s*\S+', # Passwords
            r'(?i)internal\s*only',
            r'(?i)confidential',
            r'(?i)secret\s*key',
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b' # Emails
        ]
        
        matches = 0
        for pattern in patterns:
            if re.search(pattern, content):
                matches += 1
                
        return 1 if matches > 0 else 0

    def predict(self, features):
        """
        features: list or array [file_size, transfer_freq, user_risk, hour, sensitive_content]
        """
        if self.rf_model is None or self.xgb_model is None:
            self.train_models()
        
        feat_df = pd.DataFrame([features], columns=['file_size', 'transfer_freq', 'user_risk', 'hour', 'sensitive_content'])
        
        rf_prob = self.rf_model.predict_proba(feat_df)[0][1]
        xgb_prob = self.xgb_model.predict_proba(feat_df)[0][1]
        
        avg_prob = (rf_prob + xgb_prob) / 2
        
        classification = "safe"
        if avg_prob > 0.7: # Lowered threshold slightly for better detection
            classification = "leakage"
        elif avg_prob > 0.4:
            classification = "suspicious"
            
        return classification, float(avg_prob)
