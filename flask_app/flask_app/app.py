# Flask Web Application for Skin Cancer OOD Detection
# Using ViT + Energy with ReAct

from flask import Flask, render_template, request, jsonify, redirect, url_for
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime

import config
from model_utils import SkinCancerOODDetector

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH

# Create upload folder if not exists
os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.MODEL_DIR, exist_ok=True)

# Initialize model (lazy loading)
detector = None

def get_detector():
    """Lazy load the detector"""
    global detector
    if detector is None:
        print("Initializing OOD Detector...")
        detector = SkinCancerOODDetector(config)
    return detector

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Home page with upload form"""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """Handle image upload and prediction"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg'}), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Get prediction
        det = get_detector()
        result = det.predict(filepath)
        
        # Add image path for display
        result['image_url'] = url_for('static', filename=f'uploads/{unique_filename}')
        result['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        return render_template('result.html', result=result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for prediction (returns JSON)"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg'}), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Get prediction
        det = get_detector()
        result = det.predict(filepath)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model_loaded': detector is not None})


if __name__ == '__main__':
    print("="*60)
    print("Skin Cancer OOD Detection - Flask Web Application")
    print("Using: ViT + Energy with ReAct")
    print("="*60)
    
    # Pre-load model
    get_detector()
    
    # Run app
    app.run(host='0.0.0.0', port=5000, debug=config.DEBUG)
