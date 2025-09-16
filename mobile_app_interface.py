# Mobile App Interface and REST API
# Flask-based backend for mobile app integration

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import base64
from io import BytesIO
from PIL import Image
import threading
import queue
import time

# Import the main agricultural system
from agri_ai_system import AgriAISystem

app = Flask(__name__)
CORS(app)  # Enable CORS for mobile app integration

# Initialize the agricultural AI system
agri_system = AgriAISystem()

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Agricultural AI System is running',
        'timestamp': time.time()
    })

@app.route('/api/crop-recommendations', methods=['POST'])
def get_crop_recommendations():
    """Get crop recommendations based on location"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data or 'latitude' not in data or 'longitude' not in data:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        language = data.get('language', 'en')
        
        # Validate coordinates
        if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            return jsonify({'error': 'Invalid coordinates'}), 400
        
        # Get recommendations
        recommendations = agri_system.get_comprehensive_recommendations(
            latitude, longitude, language
        )
        
        return jsonify(recommendations)
        
    except ValueError as e:
        return jsonify({'error': 'Invalid coordinate format'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/crop-recommendations/offline', methods=['POST'])
def get_offline_recommendations():
    """Get offline crop recommendations using cached data"""
    try:
        data = request.get_json()
        
        if not data or 'latitude' not in data or 'longitude' not in data:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        
        recommendations = agri_system.get_offline_recommendations(latitude, longitude)
        return jsonify(recommendations)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/disease-detection', methods=['POST'])
def detect_crop_disease():
    """Detect crop disease from uploaded image"""
    try:
        # Check if image is provided
        if 'image' not in request.files and 'image_data' not in request.form:
            return jsonify({'error': 'No image provided'}), 400
        
        language = request.form.get('language', 'en')
        
        # Handle file upload
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                return jsonify({'error': 'No file selected'}), 400
            
            if file and allowed_file(file.filename):
                filename = f"disease_analysis_{int(time.time())}.jpg"
                filepath = os.path.join(UPLOAD_FOLDER, filename)
                file.save(filepath)
        
        # Handle base64 image data
        elif 'image_data' in request.form:
            image_data = request.form['image_data']
            # Remove data URL prefix if present
            if 'data:image' in image_data:
                image_data = image_data.split(',')[1]
            
            # Decode base64 image
            img_data = base64.b64decode(image_data)
            img = Image.open(BytesIO(img_data))
            
            filename = f"disease_analysis_{int(time.time())}.jpg"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            img.save(filepath)
        
        # Analyze the image
        result = agri_system.analyze_crop_image(filepath, language)
        
        # Clean up uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/voice-query', methods=['POST'])
def process_voice_query():
    """Process voice-based queries"""
    try:
        data = request.get_json()
        
        if not data or 'query' not in data:
            return jsonify({'error': 'Query text is required'}), 400
        
        query = data['query']
        language = data.get('language', 'en')
        
        response = agri_system.process_natural_language_query(query, language)
        
        return jsonify({
            'query': query,
            'response': response,
            'language': language
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/farming-report', methods=['POST'])
def generate_farming_report():
    """Generate comprehensive farming report"""
    try:
        data = request.get_json()
        
        if not data or 'latitude' not in data or 'longitude' not in data:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        language = data.get('language', 'en')
        
        report = agri_system.generate_farming_report(latitude, longitude, language)
        
        return jsonify(report)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/market-data', methods=['GET'])
def get_market_data():
    """Get market data for specific crop"""
    try:
        crop_name = request.args.get('crop', 'wheat')
        state = request.args.get('state', 'Maharashtra')
        
        market_data = agri_system.market_collector.get_crop_prices(crop_name, state)
        market_forecast = agri_system.market_collector.get_market_forecast(crop_name)
        
        return jsonify({
            'current_data': market_data,
            'forecast': market_forecast
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/weather', methods=['POST'])
def get_weather_data():
    """Get weather data for location"""
    try:
        data = request.get_json()
        
        if not data or 'latitude' not in data or 'longitude' not in data:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        days = data.get('days', 7)
        
        current_weather = agri_system.weather_service.get_current_weather(latitude, longitude)
        forecast = agri_system.weather_service.get_weather_forecast(latitude, longitude, days)
        
        return jsonify({
            'current': current_weather,
            'forecast': forecast
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/soil-data', methods=['POST'])
def get_soil_data():
    """Get soil data for location"""
    try:
        data = request.get_json()
        
        if not data or 'latitude' not in data or 'longitude' not in data:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        
        soil_data = agri_system.soil_collector.get_satellite_soil_data(latitude, longitude)
        
        # Also get IoT sensor simulation if available
        iot_data = agri_system.soil_collector.simulate_iot_sensor_data()
        
        return jsonify({
            'satellite_data': soil_data,
            'iot_simulation': iot_data
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/translate', methods=['POST'])
def translate_text():
    """Translate text to specified language"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Text is required'}), 400
        
        text = data['text']
        target_language = data.get('target_language', 'en')
        source_language = data.get('source_language', 'auto')
        
        translated_text = agri_system.multilingual.translate_text(
            text, source_language, target_language
        )
        
        return jsonify({
            'original_text': text,
            'translated_text': translated_text,
            'source_language': source_language,
            'target_language': target_language
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/supported-languages', methods=['GET'])
def get_supported_languages():
    """Get list of supported languages"""
    return jsonify({
        'languages': agri_system.multilingual.supported_languages
    })

@app.route('/api/crop-calendar', methods=['POST'])
def get_crop_calendar():
    """Get seasonal crop calendar for location"""
    try:
        data = request.get_json()
        
        if not data or 'latitude' not in data or 'longitude' not in data:
            return jsonify({'error': 'Latitude and longitude are required'}), 400
        
        latitude = float(data['latitude'])
        longitude = float(data['longitude'])
        language = data.get('language', 'en')
        
        # Get recommendations first
        recommendations = agri_system.get_comprehensive_recommendations(
            latitude, longitude, language
        )
        
        if 'error' in recommendations:
            return jsonify(recommendations), 500
        
        # Generate seasonal calendar
        calendar = agri_system._generate_seasonal_calendar(
            recommendations['crop_recommendations']
        )
        
        return jsonify({
            'location': {'latitude': latitude, 'longitude': longitude},
            'seasonal_calendar': calendar,
            'language': language
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Mobile App Configuration and Setup
@app.route('/api/app-config', methods=['GET'])
def get_app_config():
    """Get mobile app configuration"""
    config = {
        'api_version': '1.0',
        'supported_languages': agri_system.multilingual.supported_languages,
        'max_image_size': '10MB',
        'supported_image_formats': ['jpg', 'jpeg', 'png', 'gif'],
        'offline_mode_available': True,
        'features': {
            'crop_recommendations': True,
            'disease_detection': True,
            'weather_forecasting': True,
            'market_data': True,
            'soil_analysis': True,
            'voice_interaction': True,
            'multilingual_support': True,
            'offline_functionality': True,
            'farming_reports': True
        },
        'api_endpoints': {
            'crop_recommendations': '/api/crop-recommendations',
            'offline_recommendations': '/api/crop-recommendations/offline',
            'disease_detection': '/api/disease-detection',
            'voice_query': '/api/voice-query',
            'farming_report': '/api/farming-report',
            'market_data': '/api/market-data',
            'weather': '/api/weather',
            'soil_data': '/api/soil-data',
            'translate': '/api/translate',
            'crop_calendar': '/api/crop-calendar'
        }
    }
    
    return jsonify(config)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(413)
def too_large(error):
    return jsonify({'error': 'File too large'}), 413

# Background task for data synchronization
class DataSyncManager:
    """Manages background data synchronization for offline functionality"""
    
    def __init__(self, agri_system):
        self.agri_system = agri_system
        self.sync_queue = queue.Queue()
        self.is_running = False
    
    def start_sync_worker(self):
        """Start background worker for data synchronization"""
        if not self.is_running:
            self.is_running = True
            thread = threading.Thread(target=self._sync_worker, daemon=True)
            thread.start()
    
    def _sync_worker(self):
        """Background worker that processes sync requests"""
        while self.is_running:
            try:
                if not self.sync_queue.empty():
                    sync_request = self.sync_queue.get(timeout=1)
                    self._process_sync_request(sync_request)
                else:
                    time.sleep(5)  # Wait 5 seconds before checking again
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Sync worker error: {e}")
    
    def _process_sync_request(self, request):
        """Process individual sync request"""
        try:
            if request['type'] == 'weather_cache':
                lat, lon = request['latitude'], request['longitude']
                weather = self.agri_system.weather_service.get_current_weather(lat, lon)
                # Cache weather data in database
                print(f"Cached weather data for {lat}, {lon}")
            
            elif request['type'] == 'soil_data':
                lat, lon = request['latitude'], request['longitude']
                soil = self.agri_system.soil_collector.get_satellite_soil_data(lat, lon)
                self.agri_system.db_manager.store_soil_data(lat, lon, soil)
                print(f"Cached soil data for {lat}, {lon}")
                
        except Exception as e:
            print(f"Error processing sync request: {e}")
    
    def request_sync(self, sync_type, **kwargs):
        """Request data synchronization"""
        sync_request = {'type': sync_type, **kwargs}
        self.sync_queue.put(sync_request)

# Initialize data sync manager
data_sync = DataSyncManager(agri_system)

@app.route('/api/sync/request', methods=['POST'])
def request_data_sync():
    """Request background data synchronization"""
    try:
        data = request.get_json()
        
        if not data or 'type' not in data:
            return jsonify({'error': 'Sync type is required'}), 400
        
        sync_type = data['type']
        
        if sync_type in ['weather_cache', 'soil_data']:
            if 'latitude' not in data or 'longitude' not in data:
                return jsonify({'error': 'Coordinates required for this sync type'}), 400
            
            data_sync.request_sync(
                sync_type, 
                latitude=data['latitude'], 
                longitude=data['longitude']
            )
        
        return jsonify({'message': f'Sync requested for {sync_type}'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Database management endpoints
@app.route('/api/database/status', methods=['GET'])
def get_database_status():
    """Get database status and statistics"""
    try:
        import sqlite3
        conn = sqlite3.connect(agri_system.db_manager.db_path)
        cursor = conn.cursor()
        
        # Get table statistics
        stats = {}
        
        cursor.execute("SELECT COUNT(*) FROM soil_data")
        stats['soil_data_records'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM crop_recommendations")
        stats['recommendation_records'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM weather_cache")
        stats['weather_cache_records'] = cursor.fetchone()[0]
        
        # Get database size
        cursor.execute("SELECT page_count * page_size as size FROM pragma_page_count(), pragma_page_size()")
        size_bytes = cursor.fetchone()[0]
        stats['database_size_mb'] = round(size_bytes / (1024 * 1024), 2)
        
        conn.close()
        
        return jsonify({
            'status': 'healthy',
            'statistics': stats,
            'last_updated': time.time()
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/database/cleanup', methods=['POST'])
def cleanup_database():
    """Clean up old database records"""
    try:
        data = request.get_json() or {}
        days_to_keep = data.get('days_to_keep', 30)
        
        import sqlite3
        from datetime import datetime, timedelta
        
        conn = sqlite3.connect(agri_system.db_manager.db_path)
        cursor = conn.cursor()
        
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        
        # Clean up old records
        cursor.execute("DELETE FROM weather_cache WHERE date < ?", (cutoff_date.date(),))
        weather_deleted = cursor.rowcount
        
        cursor.execute("DELETE FROM soil_data WHERE timestamp < ?", (cutoff_date,))
        soil_deleted = cursor.rowcount
        
        cursor.execute("DELETE FROM crop_recommendations WHERE timestamp < ?", (cutoff_date,))
        recommendations_deleted = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Database cleanup completed',
            'records_deleted': {
                'weather_cache': weather_deleted,
                'soil_data': soil_deleted,
                'crop_recommendations': recommendations_deleted
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Agricultural AI Mobile Backend...")
    print("Available endpoints:")
    print("- GET  /api/health")
    print("- POST /api/crop-recommendations")
    print("- POST /api/crop-recommendations/offline")
    print("- POST /api/disease-detection")
    print("- POST /api/voice-query")
    print("- POST /api/farming-report")
    print("- GET  /api/market-data")
    print("- POST /api/weather")
    print("- POST /api/soil-data")
    print("- POST /api/translate")
    print("- GET  /api/supported-languages")
    print("- POST /api/crop-calendar")
    print("- GET  /api/app-config")
    print("- POST /api/sync/request")
    print("- GET  /api/database/status")
    print("- POST /api/database/cleanup")
    
    # Start background sync worker
    data_sync.start_sync_worker()
    
    # Configure Flask app
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # Run the Flask app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        threaded=True
    )