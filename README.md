# Agricultural AI Decision Support System

A comprehensive AI-powered platform that provides farmers with personalized crop recommendations, disease detection, market insights, and agricultural guidance.

## Features

### Core Functionality
- **Crop Recommendations**: ML-based recommendations using soil, weather, and market data
- **Disease Detection**: AI-powered crop disease identification from images
- **Weather Integration**: Real-time weather data and forecasts
- **Market Analysis**: Current prices and market trend predictions
- **Soil Analysis**: Satellite-based and IoT sensor soil data collection
- **Multilingual Support**: Available in 8+ Indian languages
- **Voice Interaction**: Speech-to-text and text-to-speech capabilities
- **Offline Functionality**: Works without internet connectivity

### Mobile App Features
- Simple, intuitive interface
- Image capture for disease detection
- Voice queries in local languages
- Offline mode with cached recommendations
- Comprehensive farming reports
- Seasonal crop calendars

## Installation

### Quick Start
```bash
# Clone the repository
git clone <repository-url>
cd agricultural-ai-system

# Run installation script
chmod +x install.sh
./install.sh

# Edit environment variables
nano .env

# Start development server
./run.sh
```

### Manual Installation
```bash
# Create virtual environment
python3 -m venv agri_ai_env
source agri_ai_env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir uploads models logs data

# Copy environment file
cp .env.example .env
```

## API Endpoints

### Core Endpoints
- `GET /api/health` - Health check
- `POST /api/crop-recommendations` - Get crop recommendations
- `POST /api/disease-detection` - Analyze crop diseases
- `POST /api/voice-query` - Process voice queries
- `POST /api/farming-report` - Generate comprehensive reports

### Data Endpoints
- `POST /api/weather` - Weather data and forecasts
- `POST /api/soil-data` - Soil analysis data
- `GET /api/market-data` - Market prices and trends
- `POST /api/crop-calendar` - Seasonal farming calendar

### Utility Endpoints
- `POST /api/translate` - Text translation
- `GET /api/supported-languages` - Available languages
- `GET /api/app-config` - Mobile app configuration

## Configuration

### Environment Variables
Create a `.env` file with your API keys and configuration:

```env
OPENWEATHER_API_KEY=your_api_key
SOILGRIDS_API_KEY=your_api_key
GOOGLE_TRANSLATE_API_KEY=your_api_key
FLASK_ENV=development
DATABASE_PATH=agricultural_data.db
```

### Database
The system uses SQLite for local data storage and offline functionality. The database is automatically initialized on first run.

## Deployment

### Docker Deployment
```bash
# Build and deploy with Docker Compose
./deploy.sh

# Or manually:
docker-compose up -d
```

### Manual Production Deployment
```bash
# Install production dependencies
pip install gunicorn

# Start production server
gunicorn --bind 0.0.0.0:5000 mobile_app_interface:app
```

## Testing

Run the test suite:
```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
python test_system.py
```

## Architecture

### System Components
1. **Core AI Engine** (`agri_ai_system.py`)
   - Crop recommendation ML models
   - Disease detection CNN
   - Data collection and processing

2. **Mobile Backend** (`mobile_app_interface.py`)
   - REST API endpoints
   - Image processing
   - Voice interaction

3. **Data Management**
   - SQLite database for offline storage
   - Background sync processes
   - Cache management

4. **External Integrations**
   - Weather APIs (OpenWeatherMap)
   - Soil data (SoilGrids)
   - Market data sources
   - Translation services

### Machine Learning Models
- **Crop Recommendation**: Random Forest Classifier
- **Yield Prediction**: Random Forest Regressor  
- **Disease Detection**: Convolutional Neural Network
- **Market Forecasting**: Time series analysis

## Mobile App Integration

### Frontend Requirements
- HTTP client for API communication
- Image capture and upload
- GPS/location services
- Local storage for offline mode
- Multi-language support

### Example Mobile API Usage
```javascript
// Get crop recommendations
const recommendations = await fetch('/api/crop-recommendations', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        latitude: 19.0760,
        longitude: 72.8777,
        language: 'hi'
    })
});

// Upload image for disease detection
const formData = new FormData();
formData.append('image', imageFile);
formData.append('language', 'hi');

const diseaseResult = await fetch('/api/disease-detection', {
    method: 'POST',
    body: formData
});

// Voice query processing
const voiceResponse = await fetch('/api/voice-query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        query: 'मुझे इस मौसम में कौन सी फसल लगानी चाहिए?',
        language: 'hi'
    })
});
```

## Performance Optimization

### Caching Strategy
- Weather data cached for 1 hour
- Soil data cached for 24 hours
- Market data cached for 30 minutes
- Crop recommendations cached for 4 hours

### Offline Mode
- Critical data pre-cached locally
- Background sync when online
- Intelligent data prioritization
- Automatic cleanup of old cache

### Scalability
- Horizontal scaling with Docker
- Load balancing with Nginx
- Database optimization
- API rate limiting

## Security Features

### Data Protection
- Input validation and sanitization
- File upload restrictions
- SQL injection prevention
- XSS protection

### API Security
- Rate limiting
- CORS configuration
- HTTPS enforcement
- Request size limits

## Contributing

### Development Setup
```bash
# Fork the repository
git fork <repository-url>

# Create feature branch
git checkout -b feature/new-feature

# Make changes and test
python test_system.py

# Submit pull request
```

### Code Standards
- Follow PEP 8 for Python code
- Add docstrings for all functions
- Include unit tests for new features
- Update documentation

## Troubleshooting

### Common Issues

**API Key Errors**
```bash
# Check environment variables
echo $OPENWEATHER_API_KEY
# Update .env file with valid keys
```

**Database Issues**
```bash
# Reset database
rm agricultural_data.db
python -c "from agri_ai_system import AgriAISystem; AgriAISystem()"
```

**Docker Deployment Issues**
```bash
# Check logs
docker-compose logs agricultural-ai

# Restart services
docker-compose down
docker-compose up -d
```

**Memory Issues**
```bash
# Monitor memory usage
docker stats

# Adjust worker count in docker-compose.yml
# Implement pagination for large datasets
```

### Performance Monitoring
```bash
# Monitor API response times
curl -w "@curl-format.txt" -o /dev/null -s "http://localhost:5000/api/health"

# Check database performance
sqlite3 agricultural_data.db ".schema"
sqlite3 agricultural_data.db "EXPLAIN QUERY PLAN SELECT * FROM soil_data LIMIT 1;"
```

## Roadmap

### Version 2.0 Features
- [ ] Advanced ML models (XGBoost, Neural Networks)
- [ ] Satellite imagery analysis
- [ ] IoT device integration
- [ ] Blockchain-based supply chain tracking
- [ ] Advanced market analytics
- [ ] Community features and farmer networks

### Version 2.1 Features
- [ ] Drone integration for field monitoring
- [ ] Precision agriculture recommendations
- [ ] Climate change adaptation strategies
- [ ] Automated irrigation system integration
- [ ] Mobile app offline AI processing

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

### Documentation
- API Documentation: `/docs`
- Mobile Integration Guide: `/docs/mobile`
- Deployment Guide: `/docs/deployment`

### Contact
- Technical Issues: Create GitHub issue
- Feature Requests: Use GitHub discussions
- General Support: Email support@agri-ai.com

### Community
- Join our Discord: [Agricultural AI Community](https://discord.gg/agri-ai)
- Follow updates: [@AgriAI](https://twitter.com/agri_ai)
- LinkedIn: [Agricultural AI](https://linkedin.com/company/agri-ai)

---

## Acknowledgments

- Weather data provided by OpenWeatherMap API
- Soil data from ISRIC SoilGrids
- Machine learning powered by scikit-learn and TensorFlow
- Translation services by Google Translate API
- Community feedback from farmers across India

## Citation

If you use this system in research, please cite:
```
@software{agricultural_ai_2024,
  title={Agricultural AI Decision Support System},
  author={Agricultural AI Team},
  year={2024},
  url={https://github.com/agri-ai/decision-support-system}
}
```