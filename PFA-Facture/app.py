from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import uuid
import logging
from config import Config
from services.ocr_service import extract_text
from services.llm_service import analyze_invoice

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)
app.config.from_object(Config)

# Configure logging
logging.basicConfig(level=logging.INFO)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok", "message": "Backend is running"}), 200

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    if file and allowed_file(file.filename):
        filename = f"{uuid.uuid4()}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Step 1: Extract Text
            logging.info(f"Extracting text from {filename}...")
            text = extract_text(filepath)
            
            if not text or len(text.strip()) < 10:
                # Cleanup
                os.remove(filepath)
                return jsonify({"error": "Failed to extract text or file is empty."}), 400

            # Step 2: Analyze with LLM
            logging.info(f"Analyzing text with LLM...")
            analysis_result = analyze_invoice(text)
            
            # Step 3: Return result
            # Cleanup can be done here or via a scheduled job. 
            # For now, we'll keep the file for debugging or delete it.
            # os.remove(filepath) 
            
            return jsonify({
                "message": "Analysis complete",
                "extracted_text_preview": text[:500],
                "data": analysis_result
            }), 200
            
        except Exception as e:
            logging.error(f"Processing error: {str(e)}")
            return jsonify({"error": str(e)}), 500
            
    return jsonify({"error": "File type not allowed"}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)
