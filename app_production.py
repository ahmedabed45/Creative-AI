#!/usr/bin/env python3
"""
CreativeStudio AI Backend - Production Version
Enhanced with production configurations, logging, and error handling
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
import logging
from datetime import datetime
import json
from production_config import config

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE) if config.LOG_FILE else logging.StreamHandler(),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Import AI services with error handling
try:
    from services.document_analyzer import DocumentAnalyzer
    from services.character_generator import CharacterGenerator
    from services.video_generator import VideoGenerator
    from services.project_manager import ProjectManager
    from services.canva_integration import CanvaIntegration
    from services.abyss_ascending_integration import AbyssAscendingIntegration
    logger.info("✅ All AI services imported successfully")
except ImportError as e:
    logger.error(f"❌ Failed to import AI services: {e}")
    raise

# Create Flask app
app = Flask(__name__)

# Configure Flask app
app.config['DEBUG'] = config.DEBUG
app.config['TESTING'] = config.TESTING
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = config.OUTPUT_FOLDER

# Configure CORS
CORS(app, origins=config.CORS_ORIGINS)

# Initialize AI services with error handling
services = {}
service_status = {}

def initialize_services():
    """Initialize all AI services"""
    global services, service_status
    
    logger.info("🔄 Initializing AI services...")
    
    try:
        logger.info("🔄 Initializing Document Analyzer...")
        services['document_analyzer'] = DocumentAnalyzer()
        service_status['document_analyzer'] = 'ready'
        logger.info("✅ Document Analyzer initialized")
    except Exception as e:
        logger.error(f"❌ Document Analyzer failed: {e}")
        service_status['document_analyzer'] = f'error: {str(e)}'
    
    try:
        logger.info("🔄 Initializing Character Generator...")
        services['character_generator'] = CharacterGenerator()
        service_status['character_generator'] = 'ready'
        logger.info("✅ Character Generator initialized")
    except Exception as e:
        logger.error(f"❌ Character Generator failed: {e}")
        service_status['character_generator'] = f'error: {str(e)}'
    
    try:
        logger.info("🔄 Initializing Video Generator...")
        services['video_generator'] = VideoGenerator()
        service_status['video_generator'] = 'ready'
        logger.info("✅ Video Generator initialized")
    except Exception as e:
        logger.error(f"❌ Video Generator failed: {e}")
        service_status['video_generator'] = f'error: {str(e)}'
    
    try:
        logger.info("🔄 Initializing Project Manager...")
        services['project_manager'] = ProjectManager()
        service_status['project_manager'] = 'ready'
        logger.info("✅ Project Manager initialized")
    except Exception as e:
        logger.error(f"❌ Project Manager failed: {e}")
        service_status['project_manager'] = f'error: {str(e)}'
    
    try:
        logger.info("🔄 Initializing Canva Integration...")
        services['canva_integration'] = CanvaIntegration()
        service_status['canva_integration'] = 'ready'
        logger.info("✅ Canva Integration initialized")
    except Exception as e:
        logger.error(f"❌ Canva Integration failed: {e}")
        service_status['canva_integration'] = f'error: {str(e)}'
    
    try:
        logger.info("🔄 Initializing Abyss Ascending Integration...")
        services['abyss_integration'] = AbyssAscendingIntegration()
        service_status['abyss_integration'] = 'ready'
        logger.info("✅ Abyss Ascending Integration initialized")
    except Exception as e:
        logger.error(f"❌ Abyss Ascending Integration failed: {e}")
        service_status['abyss_integration'] = f'error: {str(e)}'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)
os.makedirs(os.path.dirname(config.LOG_FILE) if config.LOG_FILE else 'logs', exist_ok=True)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def too_large(error):
    return jsonify({'error': 'File too large'}), 413

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Enhanced health check endpoint"""
    logger.info("Health check requested")
    
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0',
        'environment': 'production',
        'services': service_status,
        'config': {
            'max_file_size': app.config['MAX_CONTENT_LENGTH'],
            'upload_folder': app.config['UPLOAD_FOLDER'],
            'output_folder': app.config['OUTPUT_FOLDER']
        }
    })

# Import all the original endpoints from app.py
# (For brevity, I'm including just a few key endpoints - in production you'd include all)

@app.route('/api/upload-document', methods=['POST'])
def upload_document():
    """Upload and analyze document for insights, characters, and story elements"""
    try:
        logger.info("Document upload requested")
        
        if 'document_analyzer' not in services:
            return jsonify({'error': 'Document analyzer service not available'}), 503
        
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        file_id = str(uuid.uuid4())
        filename = f"{file_id}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        logger.info(f"File saved: {filepath}")
        
        # Analyze document using AI
        analysis_result = services['document_analyzer'].analyze_document(filepath)
        
        # Create project
        project_data = {
            'id': file_id,
            'name': file.filename,
            'type': 'document_analysis',
            'created_at': datetime.now().isoformat(),
            'file_path': filepath,
            'analysis': analysis_result
        }
        
        if 'project_manager' in services:
            services['project_manager'].save_project(project_data)
        
        logger.info(f"Document analyzed successfully: {file_id}")
        
        return jsonify({
            'success': True,
            'project_id': file_id,
            'analysis': analysis_result,
            'message': 'Document analyzed successfully'
        })
        
    except Exception as e:
        logger.error(f"Document upload error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-character', methods=['POST'])
def generate_character():
    """Generate 3D character from text description"""
    try:
        logger.info("Character generation requested")
        
        if 'character_generator' not in services:
            return jsonify({'error': 'Character generator service not available'}), 503
        
        data = request.get_json()
        description = data.get('description', '')
        style = data.get('style', 'realistic')
        
        if not description:
            return jsonify({'error': 'Character description is required'}), 400
        
        logger.info(f"Generating character: {description[:50]}...")
        
        # Generate character using AI
        character_result = services['character_generator'].generate_character(description, style)
        
        # Integrate with Canva if available
        canva_result = None
        if 'canva_integration' in services:
            try:
                canva_result = services['canva_integration'].create_character_design(character_result)
            except Exception as e:
                logger.warning(f"Canva integration failed: {e}")
        
        # Create project
        project_id = str(uuid.uuid4())
        project_data = {
            'id': project_id,
            'name': f"Character: {description[:50]}...",
            'type': 'character_generation',
            'created_at': datetime.now().isoformat(),
            'description': description,
            'style': style,
            'character_data': character_result,
            'canva_design': canva_result
        }
        
        if 'project_manager' in services:
            services['project_manager'].save_project(project_data)
        
        logger.info(f"Character generated successfully: {project_id}")
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'character': character_result,
            'canva_design': canva_result,
            'message': 'Character generated successfully'
        })
        
    except Exception as e:
        logger.error(f"Character generation error: {e}")
        return jsonify({'error': str(e)}), 500

# Add more endpoints as needed...

def create_app():
    """Application factory"""
    # Validate configuration
    config.validate_config()
    
    # Initialize services
    initialize_services()
    
    logger.info("🚀 CreativeStudio AI Backend (Production) initialized")
    logger.info(f"📊 Services status: {service_status}")
    
    return app

if __name__ == '__main__':
    # This should not be used in production
    # Use wsgi_server.py instead
    logger.warning("⚠️  Running in development mode. Use wsgi_server.py for production!")
    app = create_app()
    app.run(debug=config.DEBUG, host=config.HOST, port=config.PORT)
