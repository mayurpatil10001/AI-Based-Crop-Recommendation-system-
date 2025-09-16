# Agricultural AI Decision Support System
# Complete Python implementation for farmers

import requests
import json
import sqlite3
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import joblib
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import cv2
import tensorflow as tf
from PIL import Image
import speech_recognition as sr
import pyttsx3
from googletrans import Translator
import warnings
warnings.filterwarnings('ignore')

class DatabaseManager:
    """Manages local SQLite database for offline functionality"""
    
    def __init__(self, db_path="agricultural_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS soil_data (
                id INTEGER PRIMARY KEY,
                latitude REAL,
                longitude REAL,
                ph_level REAL,
                moisture REAL,
                nitrogen REAL,
                phosphorus REAL,
                potassium REAL,
                timestamp DATETIME
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crop_recommendations (
                id INTEGER PRIMARY KEY,
                location TEXT,
                recommended_crop TEXT,
                yield_prediction REAL,
                profit_margin REAL,
                sustainability_score REAL,
                timestamp DATETIME
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_cache (
                id INTEGER PRIMARY KEY,
                location TEXT,
                temperature REAL,
                humidity REAL,
                rainfall REAL,
                date DATE
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def store_soil_data(self, lat, lon, soil_data):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO soil_data (latitude, longitude, ph_level, moisture, nitrogen, phosphorus, potassium, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (lat, lon, soil_data['ph'], soil_data['moisture'], 
              soil_data['nitrogen'], soil_data['phosphorus'], soil_data['potassium'], datetime.now()))
        conn.commit()
        conn.close()

class SoilDataCollector:
    """Collects soil data from satellite APIs and IoT sensors"""
    
    def __init__(self):
        self.soilgrids_base_url = "https://rest.soilgrids.org"
        
    def get_satellite_soil_data(self, latitude, longitude):
        """Fetch soil data from SoilGrids API"""
        try:
            url = f"{self.soilgrids_base_url}/soilgrids/v2.0/properties/query"
            params = {
                'lon': longitude,
                'lat': latitude,
                'property': ['phh2o', 'soc', 'nitrogen', 'cec'],
                'depth': '0-5cm',
                'value': 'mean'
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                
                # Extract relevant soil properties
                soil_data = {
                    'ph': self._extract_property_value(data, 'phh2o'),
                    'organic_carbon': self._extract_property_value(data, 'soc'),
                    'nitrogen': self._extract_property_value(data, 'nitrogen'),
                    'cec': self._extract_property_value(data, 'cec'),
                    'moisture': self._estimate_moisture(latitude, longitude),
                    'phosphorus': self._estimate_phosphorus(),
                    'potassium': self._estimate_potassium()
                }
                return soil_data
            
        except Exception as e:
            print(f"Error fetching satellite data: {e}")
            return self._get_default_soil_data()
    
    def _extract_property_value(self, data, property_name):
        try:
            return data['properties'][property_name]['depths'][0]['values']['mean']
        except:
            return 7.0 if property_name == 'phh2o' else 50.0
    
    def _estimate_moisture(self, lat, lon):
        """Estimate soil moisture based on weather patterns"""
        # Simplified estimation - in real implementation, use weather API
        return np.random.uniform(20, 80)
    
    def _estimate_phosphorus(self):
        return np.random.uniform(15, 45)
    
    def _estimate_potassium(self):
        return np.random.uniform(100, 300)
    
    def _get_default_soil_data(self):
        """Return default soil values when API fails"""
        return {
            'ph': 6.5,
            'moisture': 45,
            'nitrogen': 25,
            'phosphorus': 30,
            'potassium': 200,
            'organic_carbon': 15,
            'cec': 20
        }
    
    def simulate_iot_sensor_data(self):
        """Simulate IoT sensor readings"""
        return {
            'ph': np.random.normal(6.5, 0.5),
            'moisture': np.random.normal(45, 10),
            'temperature': np.random.normal(25, 5),
            'conductivity': np.random.normal(500, 100)
        }

class WeatherService:
    """Handles weather data collection and forecasting"""
    
    def __init__(self, api_key=None):
        self.api_key = api_key or "demo_key"
        self.base_url = "http://api.openweathermap.org/data/2.5"
    
    def get_current_weather(self, latitude, longitude):
        """Get current weather conditions"""
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return {
                    'temperature': data['main']['temp'],
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'description': data['weather'][0]['description']
                }
        except:
            pass
        
        # Return mock data if API fails
        return {
            'temperature': 25.0,
            'humidity': 65.0,
            'pressure': 1013.0,
            'description': 'partly cloudy'
        }
    
    def get_weather_forecast(self, latitude, longitude, days=7):
        """Get weather forecast for next few days"""
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                forecast = []
                for item in data['list'][:days*8]:  # 8 forecasts per day (3-hour intervals)
                    forecast.append({
                        'datetime': item['dt_txt'],
                        'temperature': item['main']['temp'],
                        'humidity': item['main']['humidity'],
                        'rainfall': item.get('rain', {}).get('3h', 0)
                    })
                return forecast
        except:
            pass
        
        # Return mock forecast data
        forecast = []
        for i in range(days):
            date = datetime.now() + timedelta(days=i)
            forecast.append({
                'date': date.strftime('%Y-%m-%d'),
                'temperature': 25 + np.random.normal(0, 3),
                'humidity': 65 + np.random.normal(0, 10),
                'rainfall': max(0, np.random.normal(2, 5))
            })
        return forecast

class MarketDataCollector:
    """Collects market prices and demand data"""
    
    def __init__(self):
        self.market_apis = {
            'agmarknet': 'https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070',
            'commodities': 'https://api.commodities-api.com'
        }
    
    def get_crop_prices(self, crop_name, state="Maharashtra"):
        """Get current market prices for crops"""
        # Mock implementation - replace with actual API calls
        base_prices = {
            'rice': 2500,
            'wheat': 2200,
            'corn': 1800,
            'cotton': 5500,
            'sugarcane': 350,
            'soybean': 4200,
            'tomato': 2000,
            'onion': 1500
        }
        
        base_price = base_prices.get(crop_name.lower(), 2000)
        # Add some market volatility
        current_price = base_price * (1 + np.random.normal(0, 0.1))
        
        return {
            'crop': crop_name,
            'current_price': round(current_price, 2),
            'price_trend': np.random.choice(['increasing', 'decreasing', 'stable']),
            'demand_level': np.random.choice(['high', 'medium', 'low']),
            'state': state
        }
    
    def get_market_forecast(self, crop_name, months=3):
        """Predict market trends for next few months"""
        current_data = self.get_crop_prices(crop_name)
        base_price = current_data['current_price']
        
        forecast = []
        for i in range(months):
            month = datetime.now() + timedelta(days=30*i)
            price_change = np.random.normal(0.02, 0.05)  # 2% average growth with 5% volatility
            projected_price = base_price * (1 + price_change) ** (i + 1)
            
            forecast.append({
                'month': month.strftime('%Y-%m'),
                'projected_price': round(projected_price, 2),
                'confidence': max(0.5, 0.9 - i*0.1)  # Decreasing confidence over time
            })
        
        return forecast

class CropDiseaseDetector:
    """AI model for crop disease detection from images"""
    
    def __init__(self):
        self.model = self._load_or_create_model()
        self.disease_classes = [
            'healthy', 'bacterial_blight', 'brown_spot', 'leaf_blast',
            'tungro', 'leaf_scald', 'narrow_brown_spot'
        ]
    
    def _load_or_create_model(self):
        """Load pre-trained model or create a simple CNN"""
        try:
            # In production, load a real pre-trained model
            # model = tf.keras.models.load_model('crop_disease_model.h5')
            
            # For demo, create a simple model
            model = tf.keras.Sequential([
                tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
                tf.keras.layers.MaxPooling2D(2, 2),
                tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
                tf.keras.layers.MaxPooling2D(2, 2),
                tf.keras.layers.Conv2D(128, (3, 3), activation='relu'),
                tf.keras.layers.MaxPooling2D(2, 2),
                tf.keras.layers.Flatten(),
                tf.keras.layers.Dense(512, activation='relu'),
                tf.keras.layers.Dropout(0.5),
                tf.keras.layers.Dense(len(self.disease_classes), activation='softmax')
            ])
            return model
        except:
            return None
    
    def detect_disease(self, image_path):
        """Detect crop disease from image"""
        try:
            if self.model is None:
                return self._mock_disease_detection()
            
            # Load and preprocess image
            img = Image.open(image_path)
            img = img.resize((224, 224))
            img_array = np.array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            
            # Make prediction
            predictions = self.model.predict(img_array)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = predictions[0][predicted_class_idx]
            
            disease = self.disease_classes[predicted_class_idx]
            
            return {
                'disease': disease,
                'confidence': float(confidence),
                'recommendations': self._get_treatment_recommendations(disease)
            }
            
        except Exception as e:
            print(f"Error in disease detection: {e}")
            return self._mock_disease_detection()
    
    def _mock_disease_detection(self):
        """Mock disease detection for demo"""
        disease = np.random.choice(self.disease_classes)
        return {
            'disease': disease,
            'confidence': np.random.uniform(0.7, 0.95),
            'recommendations': self._get_treatment_recommendations(disease)
        }
    
    def _get_treatment_recommendations(self, disease):
        """Get treatment recommendations for detected disease"""
        treatments = {
            'healthy': ['Continue current care practices', 'Monitor regularly'],
            'bacterial_blight': ['Apply copper-based fungicide', 'Improve drainage', 'Remove infected plants'],
            'brown_spot': ['Use resistant varieties', 'Apply appropriate fungicide', 'Improve field sanitation'],
            'leaf_blast': ['Apply systemic fungicide', 'Manage nitrogen fertilization', 'Ensure proper spacing'],
            'tungro': ['Control insect vectors', 'Remove infected plants', 'Use resistant varieties'],
            'leaf_scald': ['Improve air circulation', 'Apply preventive fungicide', 'Remove debris'],
            'narrow_brown_spot': ['Use certified seeds', 'Apply fungicide', 'Practice crop rotation']
        }
        return treatments.get(disease, ['Consult agricultural expert', 'Apply general fungicide'])

class CropRecommendationEngine:
    """ML-based crop recommendation system"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.crop_data = self._load_crop_database()
        self._train_model()
    
    def _load_crop_database(self):
        """Load crop requirements database"""
        return {
            'rice': {'ph_min': 5.5, 'ph_max': 7.0, 'temp_min': 20, 'temp_max': 35, 'rainfall_min': 1000},
            'wheat': {'ph_min': 6.0, 'ph_max': 7.5, 'temp_min': 15, 'temp_max': 25, 'rainfall_min': 300},
            'corn': {'ph_min': 6.0, 'ph_max': 7.0, 'temp_min': 18, 'temp_max': 27, 'rainfall_min': 500},
            'cotton': {'ph_min': 5.8, 'ph_max': 8.0, 'temp_min': 21, 'temp_max': 30, 'rainfall_min': 500},
            'sugarcane': {'ph_min': 6.0, 'ph_max': 7.5, 'temp_min': 26, 'temp_max': 32, 'rainfall_min': 1000},
            'soybean': {'ph_min': 6.0, 'ph_max': 7.0, 'temp_min': 20, 'temp_max': 30, 'rainfall_min': 450},
            'tomato': {'ph_min': 6.0, 'ph_max': 6.8, 'temp_min': 18, 'temp_max': 27, 'rainfall_min': 400},
            'onion': {'ph_min': 6.0, 'ph_max': 7.0, 'temp_min': 13, 'temp_max': 24, 'rainfall_min': 350}
        }
    
    def _train_model(self):
        """Train the crop recommendation model"""
        # Generate synthetic training data
        np.random.seed(42)
        n_samples = 1000
        
        features = []
        labels = []
        crop_names = list(self.crop_data.keys())
        
        for _ in range(n_samples):
            crop = np.random.choice(crop_names)
            crop_info = self.crop_data[crop]
            
            # Generate features within suitable ranges for the crop
            ph = np.random.uniform(crop_info['ph_min'], crop_info['ph_max'])
            temp = np.random.uniform(crop_info['temp_min'], crop_info['temp_max'])
            humidity = np.random.uniform(40, 90)
            rainfall = np.random.uniform(crop_info['rainfall_min'], crop_info['rainfall_min'] + 500)
            nitrogen = np.random.uniform(10, 50)
            phosphorus = np.random.uniform(10, 50)
            potassium = np.random.uniform(50, 300)
            
            features.append([ph, temp, humidity, rainfall, nitrogen, phosphorus, potassium])
            labels.append(crop)
        
        # Train the model
        X = np.array(features)
        y = np.array(labels)
        
        X_scaled = self.scaler.fit_transform(X)
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.model.fit(X_scaled, y)
    
    def recommend_crop(self, soil_data, weather_data, location_data=None):
        """Recommend best crops based on conditions"""
        try:
            # Prepare features
            features = np.array([[
                soil_data['ph'],
                weather_data['temperature'],
                weather_data['humidity'],
                weather_data.get('rainfall', 50),
                soil_data['nitrogen'],
                soil_data['phosphorus'],
                soil_data['potassium']
            ]])
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Get predictions and probabilities
            predictions = self.model.predict(features_scaled)
            probabilities = self.model.predict_proba(features_scaled)
            
            # Get top 3 recommendations
            crop_names = self.model.classes_
            top_indices = np.argsort(probabilities[0])[::-1][:3]
            
            recommendations = []
            for idx in top_indices:
                crop = crop_names[idx]
                probability = probabilities[0][idx]
                
                # Calculate additional metrics
                yield_pred = self._predict_yield(crop, soil_data, weather_data)
                profit_margin = self._calculate_profit_margin(crop, yield_pred)
                sustainability_score = self._calculate_sustainability_score(crop, soil_data)
                
                recommendations.append({
                    'crop': crop,
                    'suitability_score': round(probability * 100, 2),
                    'predicted_yield': yield_pred,
                    'profit_margin': profit_margin,
                    'sustainability_score': sustainability_score,
                    'reasons': self._get_recommendation_reasons(crop, soil_data, weather_data)
                })
            
            return recommendations
            
        except Exception as e:
            print(f"Error in crop recommendation: {e}")
            return self._get_default_recommendations()
    
    def _predict_yield(self, crop, soil_data, weather_data):
        """Predict crop yield based on conditions"""
        base_yields = {
            'rice': 4.5, 'wheat': 3.2, 'corn': 5.8, 'cotton': 2.1,
            'sugarcane': 75, 'soybean': 2.8, 'tomato': 25, 'onion': 18
        }
        
        base_yield = base_yields.get(crop, 3.0)
        
        # Adjust based on conditions
        ph_factor = 1.0
        if crop in self.crop_data:
            optimal_ph = (self.crop_data[crop]['ph_min'] + self.crop_data[crop]['ph_max']) / 2
            ph_diff = abs(soil_data['ph'] - optimal_ph)
            ph_factor = max(0.7, 1.0 - ph_diff * 0.1)
        
        # Add some randomness for realism
        yield_variation = np.random.uniform(0.8, 1.2)
        
        return round(base_yield * ph_factor * yield_variation, 2)
    
    def _calculate_profit_margin(self, crop, yield_pred):
        """Calculate estimated profit margin"""
        # Mock calculation - in real implementation, use actual costs and prices
        production_costs = {
            'rice': 25000, 'wheat': 20000, 'corn': 18000, 'cotton': 35000,
            'sugarcane': 45000, 'soybean': 22000, 'tomato': 40000, 'onion': 30000
        }
        
        market_data = MarketDataCollector().get_crop_prices(crop)
        cost_per_hectare = production_costs.get(crop, 25000)
        revenue = yield_pred * 1000 * market_data['current_price'] / 100  # Convert to tons
        
        profit = revenue - cost_per_hectare
        margin_percentage = (profit / revenue) * 100 if revenue > 0 else 0
        
        return round(margin_percentage, 2)
    
    def _calculate_sustainability_score(self, crop, soil_data):
        """Calculate sustainability score based on soil health impact"""
        # Mock sustainability scoring
        sustainability_scores = {
            'rice': 65, 'wheat': 75, 'corn': 70, 'cotton': 45,
            'sugarcane': 55, 'soybean': 85, 'tomato': 60, 'onion': 70
        }
        
        base_score = sustainability_scores.get(crop, 70)
        
        # Adjust based on soil conditions
        if soil_data['ph'] < 6.0 or soil_data['ph'] > 7.5:
            base_score -= 10
        if soil_data.get('organic_carbon', 15) > 20:
            base_score += 5
        
        return max(0, min(100, base_score))
    
    def _get_recommendation_reasons(self, crop, soil_data, weather_data):
        """Provide reasons for crop recommendation"""
        reasons = []
        
        if crop in self.crop_data:
            crop_req = self.crop_data[crop]
            
            if crop_req['ph_min'] <= soil_data['ph'] <= crop_req['ph_max']:
                reasons.append(f"Soil pH ({soil_data['ph']:.1f}) is optimal for {crop}")
            
            if crop_req['temp_min'] <= weather_data['temperature'] <= crop_req['temp_max']:
                reasons.append(f"Temperature ({weather_data['temperature']:.1f}°C) is suitable")
            
            if weather_data['humidity'] > 60:
                reasons.append("High humidity favors this crop")
        
        if not reasons:
            reasons.append("Good overall environmental conditions")
        
        return reasons
    
    def _get_default_recommendations(self):
        """Return default recommendations when model fails"""
        return [
            {
                'crop': 'wheat',
                'suitability_score': 75.0,
                'predicted_yield': 3.2,
                'profit_margin': 25.0,
                'sustainability_score': 75,
                'reasons': ['Suitable for general conditions']
            }
        ]

class MultilingualSupport:
    """Handles multiple languages and voice interaction"""
    
    def __init__(self):
        self.translator = Translator()
        self.recognizer = sr.Recognizer()
        self.tts_engine = pyttsx3.init()
        
        self.supported_languages = {
            'en': 'English',
            'hi': 'Hindi',
            'mr': 'Marathi',
            'ta': 'Tamil',
            'te': 'Telugu',
            'kn': 'Kannada',
            'gu': 'Gujarati',
            'bn': 'Bengali'
        }
    
    def speech_to_text(self, audio_file=None, language='en'):
        """Convert speech to text"""
        try:
            with sr.Microphone() if not audio_file else sr.AudioFile(audio_file) as source:
                self.recognizer.adjust_for_ambient_noise(source)
                audio = self.recognizer.listen(source, timeout=5)
                
                # Use Google Speech Recognition
                text = self.recognizer.recognize_google(audio, language=language)
                return text
        except Exception as e:
            print(f"Speech recognition error: {e}")
            return None
    
    def text_to_speech(self, text, language='en'):
        """Convert text to speech"""
        try:
            # Translate if not English
            if language != 'en':
                text = self.translate_text(text, target_lang=language)
            
            self.tts_engine.setProperty('rate', 150)
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
            
        except Exception as e:
            print(f"Text-to-speech error: {e}")
    
    def translate_text(self, text, source_lang='auto', target_lang='en'):
        """Translate text between languages"""
        try:
            translation = self.translator.translate(
                text, 
                src=source_lang, 
                dest=target_lang
            )
            return translation.text
        except Exception as e:
            print(f"Translation error: {e}")
            return text
    
    def get_localized_recommendations(self, recommendations, language='en'):
        """Translate crop recommendations to local language"""
        if language == 'en':
            return recommendations
        
        localized = []
        for rec in recommendations:
            try:
                localized_rec = rec.copy()
                localized_rec['crop'] = self.translate_text(rec['crop'], target_lang=language)
                localized_rec['reasons'] = [
                    self.translate_text(reason, target_lang=language) 
                    for reason in rec['reasons']
                ]
                localized.append(localized_rec)
            except:
                localized.append(rec)
        
        return localized

class AgriAISystem:
    """Main Agricultural AI Decision Support System"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.soil_collector = SoilDataCollector()
        self.weather_service = WeatherService()
        self.market_collector = MarketDataCollector()
        self.disease_detector = CropDiseaseDetector()
        self.recommendation_engine = CropRecommendationEngine()
        self.multilingual = MultilingualSupport()
        
        print("Agricultural AI Decision Support System initialized successfully!")
    
    def get_comprehensive_recommendations(self, latitude, longitude, language='en'):
        """Get complete crop recommendations for a location"""
        try:
            print(f"Analyzing conditions for location: {latitude}, {longitude}")
            
            # Collect data from various sources
            soil_data = self.soil_collector.get_satellite_soil_data(latitude, longitude)
            weather_data = self.weather_service.get_current_weather(latitude, longitude)
            weather_forecast = self.weather_service.get_weather_forecast(latitude, longitude)
            
            # Store soil data for offline access
            self.db_manager.store_soil_data(latitude, longitude, soil_data)
            
            # Get crop recommendations
            recommendations = self.recommendation_engine.recommend_crop(
                soil_data, weather_data
            )
            
            # Add market data to recommendations
            for rec in recommendations:
                market_data = self.market_collector.get_crop_prices(rec['crop'])
                market_forecast = self.market_collector.get_market_forecast(rec['crop'])
                
                rec['market_price'] = market_data['current_price']
                rec['price_trend'] = market_data['price_trend']
                rec['demand_level'] = market_data['demand_level']
                rec['market_forecast'] = market_forecast
            
            # Translate to local language if needed
            if language != 'en':
                recommendations = self.multilingual.get_localized_recommendations(
                    recommendations, language
                )
            
            result = {
                'location': {'latitude': latitude, 'longitude': longitude},
                'soil_analysis': soil_data,
                'weather_current': weather_data,
                'weather_forecast': weather_forecast[:3],  # Next 3 days
                'crop_recommendations': recommendations,
                'timestamp': datetime.now().isoformat()
            }
            
            return result
            
        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return {'error': str(e)}
    
    def analyze_crop_image(self, image_path, language='en'):
        """Analyze crop image for disease detection"""
        try:
            result = self.disease_detector.detect_disease(image_path)
            
            if language != 'en':
                # Translate disease name and recommendations
                result['disease'] = self.multilingual.translate_text(
                    result['disease'], target_lang=language
                )
                result['recommendations'] = [
                    self.multilingual.translate_text(rec, target_lang=language)
                    for rec in result['recommendations']
                ]
            
            return result
            
        except Exception as e:
            print(f"Error analyzing image: {e}")
            return {'error': str(e)}
    
    def voice_interaction(self, language='en'):
        """Handle voice-based interaction"""
        try:
            print("Listening... Please speak your question.")
            
            # Convert speech to text
            question = self.multilingual.speech_to_text(language=language)
            if not question:
                response = "Sorry, I couldn't understand your question."
                self.multilingual.text_to_speech(response, language)
                return
            
            print(f"Question: {question}")
            
            # Process the question and generate response
            response = self.process_natural_language_query(question, language)
            
            # Convert response to speech
            self.multilingual.text_to_speech(response, language)
            
            return response
            
        except Exception as e:
            print(f"Error in voice interaction: {e}")
            return "Voice interaction error"
    
    def process_natural_language_query(self, query, language='en'):
        """Process natural language queries about agriculture"""
        try:
            # Translate query to English for processing if needed
            if language != 'en':
                query_en = self.multilingual.translate_text(query, target_lang='en')
            else:
                query_en = query
            
            query_lower = query_en.lower()
            
            # Intent classification based on keywords
            if any(word in query_lower for word in ['crop', 'recommend', 'plant', 'grow', 'suitable']):
                response = "To provide crop recommendations, I need your location coordinates. Could you provide latitude and longitude?"
                
            elif any(word in query_lower for word in ['disease', 'sick', 'pest', 'problem', 'leaf']):
                response = "For disease detection, please upload an image of the affected plant. I can analyze it and provide treatment recommendations."
                
            elif any(word in query_lower for word in ['price', 'market', 'sell', 'profit']):
                response = "Market prices vary by crop and location. Which crop are you interested in? I can provide current prices and trends."
                
            elif any(word in query_lower for word in ['weather', 'rain', 'temperature', 'climate']):
                response = "I can provide weather information for your area. Please share your location coordinates."
                
            elif any(word in query_lower for word in ['soil', 'ph', 'fertility', 'nutrients']):
                response = "I can analyze soil conditions using satellite data or IoT sensor readings. What's your farm location?"
                
            else:
                response = "I can help you with crop recommendations, disease detection, market prices, weather information, and soil analysis. What would you like to know?"
            
            # Translate response back to user's language
            if language != 'en':
                response = self.multilingual.translate_text(response, target_lang=language)
            
            return response
            
        except Exception as e:
            return f"Error processing query: {e}"
    
    def get_offline_recommendations(self, latitude, longitude):
        """Provide recommendations using cached data for offline functionality"""
        try:
            conn = sqlite3.connect(self.db_manager.db_path)
            cursor = conn.cursor()
            
            # Get cached soil data
            cursor.execute('''
                SELECT * FROM soil_data 
                WHERE latitude = ? AND longitude = ? 
                ORDER BY timestamp DESC LIMIT 1
            ''', (latitude, longitude))
            
            soil_row = cursor.fetchone()
            
            if soil_row:
                soil_data = {
                    'ph': soil_row[3],
                    'moisture': soil_row[4],
                    'nitrogen': soil_row[5],
                    'phosphorus': soil_row[6],
                    'potassium': soil_row[7]
                }
                
                # Use default weather data for offline mode
                weather_data = {
                    'temperature': 25.0,
                    'humidity': 65.0,
                    'rainfall': 50.0
                }
                
                recommendations = self.recommendation_engine.recommend_crop(
                    soil_data, weather_data
                )
                
                return {
                    'mode': 'offline',
                    'soil_analysis': soil_data,
                    'crop_recommendations': recommendations,
                    'note': 'Using cached data - connect to internet for latest information'
                }
            
            conn.close()
            return {'error': 'No cached data available for this location'}
            
        except Exception as e:
            return {'error': f'Offline mode error: {e}'}
    
    def generate_farming_report(self, latitude, longitude, language='en'):
        """Generate comprehensive farming report"""
        try:
            # Get comprehensive data
            data = self.get_comprehensive_recommendations(latitude, longitude, language)
            
            if 'error' in data:
                return data
            
            report = {
                'report_title': 'Agricultural Analysis Report',
                'location': data['location'],
                'generated_at': data['timestamp'],
                'executive_summary': self._generate_executive_summary(data),
                'soil_health_assessment': self._assess_soil_health(data['soil_analysis']),
                'weather_analysis': self._analyze_weather_conditions(data['weather_current'], data['weather_forecast']),
                'crop_recommendations_detailed': self._detailed_crop_analysis(data['crop_recommendations']),
                'market_insights': self._generate_market_insights(data['crop_recommendations']),
                'sustainability_assessment': self._assess_sustainability(data['crop_recommendations']),
                'action_plan': self._generate_action_plan(data['crop_recommendations']),
                'risk_assessment': self._assess_risks(data),
                'seasonal_calendar': self._generate_seasonal_calendar(data['crop_recommendations'])
            }
            
            return report
            
        except Exception as e:
            return {'error': f'Report generation error: {e}'}
    
    def _generate_executive_summary(self, data):
        """Generate executive summary of analysis"""
        top_crop = data['crop_recommendations'][0]
        soil_ph = data['soil_analysis']['ph']
        temp = data['weather_current']['temperature']
        
        summary = f"""
        Based on comprehensive analysis of your farm conditions:
        
        • Top recommended crop: {top_crop['crop']} (suitability: {top_crop['suitability_score']}%)
        • Soil pH level: {soil_ph:.1f} ({'Optimal' if 6.0 <= soil_ph <= 7.5 else 'Needs adjustment'})
        • Current temperature: {temp:.1f}°C ({'Suitable' if 15 <= temp <= 35 else 'Monitor closely'})
        • Predicted yield for top crop: {top_crop['predicted_yield']} tons/hectare
        • Estimated profit margin: {top_crop['profit_margin']}%
        """
        
        return summary.strip()
    
    def _assess_soil_health(self, soil_data):
        """Assess overall soil health"""
        assessments = []
        
        # pH Assessment
        ph = soil_data['ph']
        if 6.0 <= ph <= 7.5:
            assessments.append(f"pH Level: Optimal ({ph:.1f})")
        elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
            assessments.append(f"pH Level: Acceptable ({ph:.1f}) - Minor adjustment recommended")
        else:
            assessments.append(f"pH Level: Needs correction ({ph:.1f})")
        
        # Nutrient Assessment
        n = soil_data['nitrogen']
        p = soil_data['phosphorus']
        k = soil_data['potassium']
        
        assessments.append(f"Nitrogen: {'High' if n > 40 else 'Medium' if n > 20 else 'Low'} ({n:.1f})")
        assessments.append(f"Phosphorus: {'High' if p > 35 else 'Medium' if p > 20 else 'Low'} ({p:.1f})")
        assessments.append(f"Potassium: {'High' if k > 250 else 'Medium' if k > 150 else 'Low'} ({k:.1f})")
        
        # Moisture Assessment
        moisture = soil_data['moisture']
        assessments.append(f"Moisture: {'Optimal' if 30 <= moisture <= 70 else 'Monitor'} ({moisture:.1f}%)")
        
        return assessments
    
    def _analyze_weather_conditions(self, current, forecast):
        """Analyze weather conditions"""
        analysis = {
            'current_conditions': f"Temperature: {current['temperature']}°C, Humidity: {current['humidity']}%, {current['description']}",
            'forecast_summary': f"Next 3 days average temperature: {np.mean([f['temperature'] for f in forecast]):.1f}°C",
            'irrigation_advice': self._get_irrigation_advice(current, forecast),
            'weather_alerts': self._check_weather_alerts(current, forecast)
        }
        
        return analysis
    
    def _get_irrigation_advice(self, current, forecast):
        """Provide irrigation advice based on weather"""
        avg_temp = np.mean([current['temperature']] + [f['temperature'] for f in forecast])
        total_rainfall = sum([f.get('rainfall', 0) for f in forecast])
        
        if total_rainfall < 10 and avg_temp > 30:
            return "High irrigation needed - hot and dry conditions expected"
        elif total_rainfall > 50:
            return "Reduce irrigation - sufficient rainfall expected"
        else:
            return "Moderate irrigation required - monitor soil moisture"
    
    def _check_weather_alerts(self, current, forecast):
        """Check for weather-related alerts"""
        alerts = []
        
        if current['temperature'] > 40:
            alerts.append("Heat stress alert - provide shade for crops")
        
        if current['humidity'] > 85:
            alerts.append("High humidity - monitor for fungal diseases")
        
        for day in forecast:
            if day.get('rainfall', 0) > 50:
                alerts.append("Heavy rainfall expected - ensure proper drainage")
        
        return alerts if alerts else ["No weather alerts"]
    
    def _detailed_crop_analysis(self, recommendations):
        """Provide detailed analysis of crop recommendations"""
        detailed = []
        
        for i, rec in enumerate(recommendations, 1):
            analysis = {
                'rank': i,
                'crop': rec['crop'],
                'suitability_score': rec['suitability_score'],
                'yield_potential': f"{rec['predicted_yield']} tons/hectare",
                'profit_potential': f"{rec['profit_margin']}% margin",
                'sustainability_rating': f"{rec['sustainability_score']}/100",
                'market_price': f"₹{rec.get('market_price', 2000)}/quintal",
                'price_trend': rec.get('price_trend', 'stable'),
                'key_benefits': rec['reasons'],
                'growing_season': self._get_growing_season(rec['crop']),
                'input_requirements': self._get_input_requirements(rec['crop'])
            }
            detailed.append(analysis)
        
        return detailed
    
    def _get_growing_season(self, crop):
        """Get optimal growing season for crop"""
        seasons = {
            'rice': 'Kharif (June-November)',
            'wheat': 'Rabi (November-April)',
            'corn': 'Kharif (April-September)',
            'cotton': 'Kharif (April-December)',
            'sugarcane': 'Annual (February planting)',
            'soybean': 'Kharif (June-October)',
            'tomato': 'Winter (October-March)',
            'onion': 'Rabi (November-May)'
        }
        return seasons.get(crop, 'Consult local agricultural officer')
    
    def _get_input_requirements(self, crop):
        """Get input requirements for crop"""
        inputs = {
            'rice': 'High water, moderate fertilizer, pest management',
            'wheat': 'Moderate water, high nitrogen, weed control',
            'corn': 'Moderate water, balanced NPK, pest control',
            'cotton': 'Low water, high potash, insect management',
            'sugarcane': 'High water, heavy fertilization, long-term commitment',
            'soybean': 'Low water, minimal nitrogen (fixes own), pest management',
            'tomato': 'High water, balanced nutrition, disease prevention',
            'onion': 'Moderate water, phosphorus-rich soil, storage planning'
        }
        return inputs.get(crop, 'Standard agricultural practices')
    
    def _generate_market_insights(self, recommendations):
        """Generate market insights"""
        insights = {
            'price_comparison': [],
            'market_trends': {},
            'demand_analysis': {},
            'profit_ranking': []
        }
        
        for rec in recommendations:
            crop = rec['crop']
            price = rec.get('market_price', 2000)
            trend = rec.get('price_trend', 'stable')
            demand = rec.get('demand_level', 'medium')
            
            insights['price_comparison'].append({
                'crop': crop,
                'current_price': f"₹{price}/quintal",
                'trend': trend
            })
            
            insights['market_trends'][crop] = trend
            insights['demand_analysis'][crop] = demand
            
            insights['profit_ranking'].append({
                'crop': crop,
                'profit_margin': rec['profit_margin']
            })
        
        # Sort by profit margin
        insights['profit_ranking'].sort(key=lambda x: x['profit_margin'], reverse=True)
        
        return insights
    
    def _assess_sustainability(self, recommendations):
        """Assess sustainability of recommendations"""
        sustainability = {
            'environmental_impact': [],
            'soil_health_impact': {},
            'water_usage_efficiency': {},
            'carbon_footprint': {},
            'biodiversity_score': {}
        }
        
        for rec in recommendations:
            crop = rec['crop']
            score = rec['sustainability_score']
            
            if score >= 80:
                impact = "Very Low Environmental Impact"
            elif score >= 60:
                impact = "Low Environmental Impact"
            elif score >= 40:
                impact = "Moderate Environmental Impact"
            else:
                impact = "High Environmental Impact"
            
            sustainability['environmental_impact'].append({
                'crop': crop,
                'impact_level': impact,
                'score': score
            })
        
        return sustainability
    
    def _generate_action_plan(self, recommendations):
        """Generate actionable farming plan"""
        top_crop = recommendations[0]
        
        plan = {
            'immediate_actions': [
                f"Prepare land for {top_crop['crop']} cultivation",
                "Test soil pH and adjust if necessary",
                "Arrange quality seeds/seedlings",
                "Plan irrigation system"
            ],
            'short_term_goals': [
                "Implement recommended fertilization schedule",
                "Set up pest monitoring system",
                "Establish market connections",
                "Monitor weather conditions regularly"
            ],
            'long_term_strategy': [
                "Implement sustainable farming practices",
                "Diversify crops based on market demands",
                "Invest in soil health improvement",
                "Build climate resilience"
            ],
            'resource_requirements': {
                'seeds': f"High-quality {top_crop['crop']} seeds",
                'fertilizers': "Balanced NPK based on soil test",
                'irrigation': "Efficient irrigation system",
                'labor': "Skilled agricultural labor"
            }
        }
        
        return plan
    
    def _assess_risks(self, data):
        """Assess potential risks"""
        risks = {
            'weather_risks': [],
            'market_risks': [],
            'pest_disease_risks': [],
            'soil_risks': [],
            'mitigation_strategies': []
        }
        
        # Weather risks
        temp = data['weather_current']['temperature']
        if temp > 35:
            risks['weather_risks'].append("Heat stress on crops")
        if temp < 15:
            risks['weather_risks'].append("Cold damage potential")
        
        # Soil risks
        ph = data['soil_analysis']['ph']
        if ph < 5.5 or ph > 8.0:
            risks['soil_risks'].append("Soil pH imbalance affecting nutrient uptake")
        
        # Market risks
        for rec in data['crop_recommendations']:
            if rec.get('price_trend') == 'decreasing':
                risks['market_risks'].append(f"{rec['crop']} prices showing downward trend")
        
        # Mitigation strategies
        risks['mitigation_strategies'] = [
            "Diversify crop selection to spread risk",
            "Implement integrated pest management",
            "Use climate-resilient varieties",
            "Maintain soil health through organic matter",
            "Stay updated with market trends"
        ]
        
        return risks
    
    def _generate_seasonal_calendar(self, recommendations):
        """Generate seasonal farming calendar"""
        calendar = {
            'kharif_season': {'months': 'June-November', 'crops': []},
            'rabi_season': {'months': 'November-April', 'crops': []},
            'zaid_season': {'months': 'April-June', 'crops': []},
            'year_round': {'months': 'All seasons', 'crops': []}
        }
        
        season_mapping = {
            'rice': 'kharif_season',
            'corn': 'kharif_season',
            'cotton': 'kharif_season',
            'soybean': 'kharif_season',
            'wheat': 'rabi_season',
            'onion': 'rabi_season',
            'tomato': 'rabi_season',
            'sugarcane': 'year_round'
        }
        
        for rec in recommendations:
            crop = rec['crop']
            season = season_mapping.get(crop, 'year_round')
            calendar[season]['crops'].append({
                'crop': crop,
                'suitability': rec['suitability_score'],
                'yield': rec['predicted_yield']
            })
        
        return calendar

# Example usage and testing functions
def run_example_analysis():
    """Run example analysis for demonstration"""
    print("=" * 50)
    print("Agricultural AI Decision Support System Demo")
    print("=" * 50)
    
    # Initialize the system
    agri_ai = AgriAISystem()
    
    # Example coordinates (Mumbai, Maharashtra)
    lat, lon = 19.0760, 72.8777
    
    print(f"\n1. Getting crop recommendations for location: {lat}, {lon}")
    recommendations = agri_ai.get_comprehensive_recommendations(lat, lon)
    
    if 'error' not in recommendations:
        print(f"\nSoil Analysis:")
        for key, value in recommendations['soil_analysis'].items():
            print(f"  {key}: {value}")
        
        print(f"\nTop 3 Crop Recommendations:")
        for i, rec in enumerate(recommendations['crop_recommendations'][:3], 1):
            print(f"  {i}. {rec['crop'].title()}")
            print(f"     Suitability: {rec['suitability_score']}%")
            print(f"     Predicted Yield: {rec['predicted_yield']} tons/hectare")
            print(f"     Profit Margin: {rec['profit_margin']}%")
            print(f"     Market Price: ₹{rec.get('market_price', 'N/A')}/quintal")
    
    print(f"\n2. Generating comprehensive farming report...")
    report = agri_ai.generate_farming_report(lat, lon)
    
    if 'error' not in report:
        print(f"\nExecutive Summary:")
        print(report['executive_summary'])
        
        print(f"\nSoil Health Assessment:")
        for assessment in report['soil_health_assessment'][:3]:
            print(f"  • {assessment}")
    
    print(f"\n3. Testing offline functionality...")
    offline_rec = agri_ai.get_offline_recommendations(lat, lon)
    print(f"Offline mode: {'Available' if 'error' not in offline_rec else 'No cached data'}")
    
    print(f"\n4. Natural language query processing...")
    sample_queries = [
        "What crop should I plant this season?",
        "How is the market price for wheat?",
        "My crop leaves are turning yellow, what should I do?"
    ]
    
    for query in sample_queries:
        response = agri_ai.process_natural_language_query(query)
        print(f"Q: {query}")
        print(f"A: {response[:100]}...")
        print()

if __name__ == "__main__":
    # Run the example analysis
    run_example_analysis()
    
    # Additional utility functions for mobile app integration
    print("\n" + "="*50)
    print("System ready for mobile app integration!")
    print("Key APIs available:")
    print("- get_comprehensive_recommendations(lat, lon, language)")
    print("- analyze_crop_image(image_path, language)")
    print("- voice_interaction(language)")
    print("- get_offline_recommendations(lat, lon)")
    print("- generate_farming_report(lat, lon, language)")
    print("="*50)