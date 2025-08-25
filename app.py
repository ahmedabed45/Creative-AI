from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import uuid
from datetime import datetime
import json

# Import our AI services
from services.document_analyzer import DocumentAnalyzer
from services.character_generator import CharacterGenerator
from services.video_generator import VideoGenerator
from services.project_manager import ProjectManager
from services.canva_integration import CanvaIntegration
from services.abyss_ascending_integration import AbyssAscendingIntegration

app = Flask(__name__)
CORS(app)

# Initialize AI services
document_analyzer = DocumentAnalyzer()
character_generator = CharacterGenerator()
video_generator = VideoGenerator()
project_manager = ProjectManager()
canva_integration = CanvaIntegration()
abyss_integration = AbyssAscendingIntegration()

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'services': {
            'document_analyzer': 'ready',
            'character_generator': 'ready',
            'video_generator': 'ready',
            'canva_integration': 'ready',
            'abyss_ascending': 'ready'
        }
    })

@app.route('/api/upload-document', methods=['POST'])
def upload_document():
    """Upload and analyze document for insights, characters, and story elements"""
    try:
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
        
        # Analyze document using AI
        analysis_result = document_analyzer.analyze_document(filepath)
        
        # Create project
        project_data = {
            'id': file_id,
            'name': file.filename,
            'type': 'document_analysis',
            'created_at': datetime.now().isoformat(),
            'file_path': filepath,
            'analysis': analysis_result
        }
        
        project_manager.save_project(project_data)
        
        return jsonify({
            'success': True,
            'project_id': file_id,
            'analysis': analysis_result,
            'message': 'Document analyzed successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-character', methods=['POST'])
def generate_character():
    """Generate 3D character from text description"""
    try:
        data = request.get_json()
        description = data.get('description', '')
        style = data.get('style', 'realistic')
        
        if not description:
            return jsonify({'error': 'Character description is required'}), 400
        
        # Generate character using AI
        character_result = character_generator.generate_character(description, style)
        
        # Integrate with Canva for enhanced visuals
        canva_result = canva_integration.create_character_design(character_result)
        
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
        
        project_manager.save_project(project_data)
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'character': character_result,
            'canva_design': canva_result,
            'message': 'Character generated successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-video', methods=['POST'])
def generate_video():
    """Transform stories into cinematic videos"""
    try:
        data = request.get_json()
        story_text = data.get('story', '')
        style = data.get('style', 'cinematic')
        duration = data.get('duration', 30)
        
        if not story_text:
            return jsonify({'error': 'Story text is required'}), 400
        
        # Generate video using AI
        video_result = video_generator.generate_video(story_text, style, duration)
        
        # Enhance with Canva integration
        canva_video = canva_integration.create_video_presentation(video_result)
        
        # Create project
        project_id = str(uuid.uuid4())
        project_data = {
            'id': project_id,
            'name': f"Video: {story_text[:50]}...",
            'type': 'video_generation',
            'created_at': datetime.now().isoformat(),
            'story': story_text,
            'style': style,
            'duration': duration,
            'video_data': video_result,
            'canva_video': canva_video
        }
        
        project_manager.save_project(project_data)
        
        return jsonify({
            'success': True,
            'project_id': project_id,
            'video': video_result,
            'canva_video': canva_video,
            'message': 'Video generated successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all user projects"""
    try:
        projects = project_manager.get_all_projects()
        return jsonify({
            'success': True,
            'projects': projects
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<project_id>', methods=['GET'])
def get_project(project_id):
    """Get specific project details"""
    try:
        project = project_manager.get_project(project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        return jsonify({
            'success': True,
            'project': project
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<project_id>', methods=['GET'])
def download_project(project_id):
    """Download project files"""
    try:
        project = project_manager.get_project(project_id)
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        # Create downloadable package
        download_path = project_manager.create_download_package(project_id)
        
        return send_file(
            download_path,
            as_attachment=True,
            download_name=f"{project['name']}.zip"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/canva/designs', methods=['GET'])
def get_canva_designs():
    """Get Canva designs for the user"""
    try:
        designs = canva_integration.get_user_designs()
        return jsonify({
            'success': True,
            'designs': designs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/canva/create-design', methods=['POST'])
def create_canva_design():
    """Create new Canva design"""
    try:
        data = request.get_json()
        design_type = data.get('type', 'presentation')
        content = data.get('content', {})
        
        design = canva_integration.create_design(design_type, content)
        
        return jsonify({
            'success': True,
            'design': design,
            'message': 'Canva design created successfully'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Abyss Ascending Integration Endpoints
@app.route('/api/abyss/generate-story', methods=['POST'])
def generate_abyss_story():
    """Generate interactive story using Abyss Ascending integration"""
    try:
        data = request.get_json()
        user_input = data.get('input', '')
        context = data.get('context', None)
        
        if not user_input:
            return jsonify({'error': 'Story input is required'}), 400
        
        # Generate story using Abyss Ascending integration
        story_result = abyss_integration.generate_interactive_story(user_input, context)
        
        # Create project if story generation was successful
        if story_result.get('success'):
            project_id = str(uuid.uuid4())
            project_data = {
                'id': project_id,
                'name': f"Abyss Story: {user_input[:50]}...",
                'type': 'abyss_story',
                'created_at': datetime.now().isoformat(),
                'story_data': story_result,
                'session_id': story_result.get('session_id')
            }
            
            project_manager.save_project(project_data)
            story_result['project_id'] = project_id
        
        return jsonify(story_result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/abyss/continue-story', methods=['POST'])
def continue_abyss_story():
    """Continue an existing Abyss Ascending story"""
    try:
        data = request.get_json()
        choice_id = data.get('choice_id', '')
        additional_input = data.get('additional_input', None)
        session_id = data.get('session_id', None)
        
        if not choice_id:
            return jsonify({'error': 'Choice ID is required'}), 400
        
        # Continue story
        continuation_result = abyss_integration.continue_story(choice_id, additional_input)
        
        # Update project if continuation was successful
        if continuation_result.get('success') and session_id:
            # Find and update the existing project
            projects = project_manager.get_all_projects()
            for project in projects:
                if project.get('session_id') == session_id:
                    project['story_data'] = continuation_result
                    project['updated_at'] = datetime.now().isoformat()
                    project_manager.save_project(project)
                    break
        
        return jsonify(continuation_result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/abyss/story-summary/<session_id>', methods=['GET'])
def get_abyss_story_summary(session_id):
    """Get summary of an Abyss Ascending story session"""
    try:
        # Note: In a real implementation, you'd need to maintain session state
        # For now, we'll return the current session summary
        summary = abyss_integration.get_story_summary()
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'summary': summary
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/abyss/export-story/<session_id>', methods=['GET'])
def export_abyss_story(session_id):
    """Export an Abyss Ascending story session"""
    try:
        format_type = request.args.get('format', 'json')
        
        export_result = abyss_integration.export_story_session(format_type)
        
        if export_result.get('success'):
            if format_type == 'narrative':
                # Return as downloadable text file
                from flask import make_response
                response = make_response(export_result['narrative_text'])
                response.headers['Content-Type'] = 'text/plain'
                response.headers['Content-Disposition'] = f'attachment; filename=abyss_story_{session_id}.txt'
                return response
            else:
                return jsonify(export_result)
        else:
            return jsonify(export_result), 500
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/abyss/test-integration', methods=['GET'])
def test_abyss_integration():
    """Test the Abyss Ascending integration"""
    try:
        from services.abyss_ascending_integration import test_integration
        test_result = test_integration()
        return jsonify(test_result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Integration test failed: {str(e)}'
        }), 500

@app.route('/api/abyss/generate-from-document', methods=['POST'])
def generate_abyss_from_document():
    """Generate Abyss Ascending story from document analysis"""
    try:
        data = request.get_json()
        project_id = data.get('project_id', '')
        story_style = data.get('style', 'cosmic_ocean')
        
        if not project_id:
            return jsonify({'error': 'Project ID is required'}), 400
        
        # Get document project
        project = project_manager.get_project(project_id)
        if not project or project.get('type') != 'document_analysis':
            return jsonify({'error': 'Document project not found'}), 404
        
        # Extract story elements from document analysis
        analysis = project.get('analysis', {})
        characters = analysis.get('characters', [])
        themes = analysis.get('themes', [])
        summary = analysis.get('summary', '')
        
        # Create story prompt based on document
        story_prompt = f"Transform this story into a cosmic ocean adventure: {summary}"
        if characters:
            story_prompt += f" Main characters: {', '.join([c.get('name', 'Unknown') for c in characters[:3]])}"
        if themes:
            story_prompt += f" Themes: {', '.join(themes[:3])}"
        
        # Generate Abyss story
        story_result = abyss_integration.generate_interactive_story(
            story_prompt, 
            {'source_document': project.get('name'), 'analysis': analysis}
        )
        
        # Create new project for the Abyss story
        if story_result.get('success'):
            abyss_project_id = str(uuid.uuid4())
            abyss_project_data = {
                'id': abyss_project_id,
                'name': f"Abyss Adaptation: {project.get('name', 'Document')}",
                'type': 'abyss_story',
                'created_at': datetime.now().isoformat(),
                'story_data': story_result,
                'source_project_id': project_id,
                'session_id': story_result.get('session_id')
            }
            
            project_manager.save_project(abyss_project_data)
            story_result['project_id'] = abyss_project_id
            story_result['source_document'] = project.get('name')
        
        return jsonify(story_result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting CreativeStudio AI Backend...")
    print("📊 Document Analysis: Ready")
    print("🎭 Character Generation: Ready") 
    print("🎬 Video Generation: Ready")
    print("🎨 Canva Integration: Ready")
    print("🌊 Abyss Ascending Integration: Ready")
    print("💾 Project Management: Ready")
    print("\n✨ CreativeStudio AI Backend is running on http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
