from ml_module import LeakageDetector
import os

if __name__ == "__main__":
    print("Initializing training for AI Detection models...")
    detector = LeakageDetector(model_dir='models')
    msg = detector.train_models()
    print(msg)
    print("Models saved in backend/models/")
