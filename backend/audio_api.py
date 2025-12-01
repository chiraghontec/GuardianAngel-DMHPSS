"""
Flask API endpoints for Guardian Angel Audio Processing
Provides REST APIs for audio upload, transcription, and bullying detection
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import tempfile
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
import json

from audio_processor import AudioProcessor, analyze_text_only

app = Flask(__name__)
CORS(app)  # Enable CORS for React Native app

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'wav', 'mp3', 'm4a', 'mp4', 'ogg', 'flac'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize audio processor
audio_processor = AudioProcessor()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/audio/upload', methods=['POST'])
def upload_audio():
    """
    Upload and process audio file for bullying detection
    
    Expected form data:
    - audio: Audio file (wav, mp3, m4a, etc.)
    - user_id: User identifier (optional)
    - student_id: Student identifier (optional)
    
    Returns JSON with transcription and analysis results
    """
    try:
        # Check if audio file is present
        if 'audio' not in request.files:
            return jsonify({
                'success': False,
                'error': 'No audio file provided'
            }), 400
        
        file = request.files['audio']
        
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': 'No file selected'
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'File type not allowed. Supported: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Get additional parameters
        user_id = request.form.get('user_id', 'anonymous')
        student_id = request.form.get('student_id', user_id)
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Process audio file
        result = audio_processor.process_audio_file(file_path, user_id)
        
        # Add additional metadata
        result['student_id'] = student_id
        result['original_filename'] = filename
        result['file_size'] = os.path.getsize(file_path)
        
        # Clean up uploaded file
        try:
            os.remove(file_path)
        except:
            pass
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/audio/analyze-text', methods=['POST'])
def analyze_text():
    """
    Analyze text for bullying content without audio processing
    
    Expected JSON:
    {
        "text": "Text to analyze",
        "user_id": "optional_user_id"
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'success': False,
                'error': 'Text content required'
            }), 400
        
        text = data['text']
        user_id = data.get('user_id', 'anonymous')
        
        if not text.strip():
            return jsonify({
                'success': False,
                'error': 'Empty text provided'
            }), 400
        
        # Analyze text
        result = analyze_text_only(text)
        result['user_id'] = user_id
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/audio/trigger-words', methods=['GET'])
def get_trigger_words():
    """Get current trigger words configuration"""
    try:
        return jsonify({
            'success': True,
            'trigger_words': audio_processor.trigger_words,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/audio/trigger-words', methods=['POST'])
def update_trigger_words():
    """Update trigger words configuration"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        # Update trigger words
        audio_processor.trigger_words = data
        
        # Save to file
        with open('trigger_words.json', 'w') as f:
            json.dump(data, f, indent=2)
        
        return jsonify({
            'success': True,
            'message': 'Trigger words updated successfully',
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/audio/emergency-alert', methods=['POST'])
def create_emergency_alert():
    """
    Create emergency alert for severe bullying cases
    
    Expected JSON:
    {
        "student_id": "student_identifier",
        "type": "bullying_detected",
        "severity": "high|critical",
        "transcription": "Audio transcription",
        "trigger_words": ["word1", "word2"],
        "location": "optional_location"
    }
    """
    try:
        data = request.get_json()
        
        required_fields = ['student_id', 'type', 'severity']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Create alert record
        alert = {
            'id': str(uuid.uuid4()),
            'student_id': data['student_id'],
            'type': data['type'],
            'severity': data['severity'],
            'transcription': data.get('transcription', ''),
            'trigger_words': data.get('trigger_words', []),
            'location': data.get('location', ''),
            'timestamp': datetime.now().isoformat(),
            'status': 'active',
            'recipients': ['parents', 'counselor', 'admin'],
            'actions_taken': []
        }
        
        # In production, this would:
        # 1. Send push notifications
        # 2. Email alerts
        # 3. Create incident report
        # 4. Update dashboard
        # 5. Log to audit trail
        
        print(f"🚨 EMERGENCY ALERT CREATED: {alert['id']}")
        print(f"Student: {alert['student_id']}")
        print(f"Severity: {alert['severity']}")
        
        return jsonify({
            'success': True,
            'alert': alert,
            'message': 'Emergency alert created successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/audio/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'service': 'Guardian Angel Audio Processing API',
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': MAX_CONTENT_LENGTH / (1024 * 1024)
    })

@app.route('/api/audio/stats', methods=['GET'])
def get_stats():
    """Get processing statistics"""
    try:
        # In production, these would come from database
        stats = {
            'total_audio_processed': 0,
            'bullying_incidents_detected': 0,
            'emergency_alerts_sent': 0,
            'average_processing_time_ms': 1500,
            'supported_languages': ['en-US', 'en-UK'],
            'uptime': '99.9%'
        }
        
        return jsonify({
            'success': True,
            'stats': stats,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Error handlers
@app.errorhandler(413)
def file_too_large(e):
    return jsonify({
        'success': False,
        'error': f'File too large. Maximum size: {MAX_CONTENT_LENGTH / (1024 * 1024):.0f}MB'
    }), 413

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500

if __name__ == '__main__':
    print("🎤 Starting Guardian Angel Audio Processing API")
    print("=" * 50)
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Supported formats: {', '.join(ALLOWED_EXTENSIONS)}")
    print(f"Max file size: {MAX_CONTENT_LENGTH / (1024 * 1024):.0f}MB")
    print("=" * 50)
    
    # Test the audio processor
    print("Testing audio processor...")
    test_result = analyze_text_only("This is a test message")
    print(f"Audio processor status: {'✅ Working' if test_result['success'] else '❌ Error'}")
    
    app.run(debug=True, host='0.0.0.0', port=5001)