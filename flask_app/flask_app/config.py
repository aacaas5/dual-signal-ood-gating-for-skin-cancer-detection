# Configuration for Skin Cancer OOD Detection Flask App

import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Model paths
MODEL_DIR = os.path.join(BASE_DIR, 'models')
RESNET_MODEL_PATH = os.path.join(MODEL_DIR, 'resnet50_skin_cancer.pth')
VIT_CENTER_PATH = os.path.join(MODEL_DIR, 'vit_center.npy')
THRESHOLDS_PATH = os.path.join(MODEL_DIR, 'thresholds.json')

# Upload settings
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max

# Class names (3 classes)
CLASS_NAMES = ['basal cell carcinoma', 'melanoma', 'squamous cell carcinoma']
NUM_CLASSES = 3

# Image settings
IMAGE_SIZE = 224
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

# OOD Detection settings
REACT_PERCENTILE = 90  # ReAct clipping percentile

# Flask settings
SECRET_KEY = 'skin-cancer-ood-detection-2024'
DEBUG = True
