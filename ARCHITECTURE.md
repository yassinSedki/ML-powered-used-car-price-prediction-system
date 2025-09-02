# Used Car Price Prediction Web Application - Architecture

## Overview
This project implements a complete machine learning web application for predicting used car prices. The system follows a modern microservices architecture with clear separation of concerns between data science, backend API, and frontend components.

## System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   ML Pipeline   │
│   (React)       │◄──►│   (FastAPI)     │◄──►│   (Jupyter)     │
│                 │    │                 │    │                 │
│ - Car Input Form│    │ - Prediction    │    │ - EDA           │
│ - Price Display │    │   Endpoints     │    │ - Feature Eng   │
│ - Validation    │    │ - Data Valid.   │    │ - Model Train   │
│ - Responsive UI │    │ - Error Handle  │    │ - Evaluation    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │   Trained Model │
                       │   (Pickle/Joblib)│
                       │                 │
                       │ - Model Weights │
                       │ - Preprocessors │
                       │ - Encoders      │
                       └─────────────────┘
```

## Project Structure

```
Used_Cars_Prices/
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── README.md                   # Main project documentation
├── ARCHITECTURE.md             # System architecture (this file)
├── DEPLOYMENT.md               # Deployment instructions
├── pyproject.toml              # Poetry configuration
├── poetry.lock                 # Locked dependencies
├── get_feature_names.py        # Feature extraction utility
├── docker-compose.yml          # Multi-service deployment
├── deploy.sh                   # Linux/macOS deployment script
├── deploy.ps1                  # Windows PowerShell deployment script
│
├── dataset/                    # Raw data files
│   ├── train.csv               # Training dataset (188K records)
│   ├── test.csv                # Test dataset (125K records)
│   └── sample_submission.csv   # Expected output format
│
├── notebooks/                  # Data science pipeline
│   ├── 01_exploratory_data_analysis.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_model_training.ipynb
│   └── README.md               # Notebook documentation
│
├── models/                     # ML model artifacts and metadata
│   ├── *.npy                   # Processed datasets (X_train, y_train, etc.)
│   ├── backups/                # Model version backups
│   ├── versions/               # Model version management
│   ├── csv/                    # Model evaluation results
│   │   ├── baseline_results.csv
│   │   ├── feature_importance.csv
│   │   └── final_model_comparison.csv
│   └── json/                   # Feature metadata and configurations
│       ├── feature_metadata.json
│       └── feature_names.json
│
├── plots/                      # Generated visualizations
│   └── feature_importance.png
│
├── backend/                    # FastAPI backend
│   ├── .env.example            # Backend environment template
│   ├── README.md               # Backend documentation
│   ├── Dockerfile              # Backend container configuration
│   ├── main.py                 # FastAPI application entry point
│   ├── requirements.txt        # Python dependencies
│   ├── test-requirements.txt   # Testing dependencies
│   ├── pytest.ini             # Pytest configuration
│   ├── app/
│   │   ├── __init__.py
│   │   ├── api/                # API routing layer
│   │   │   ├── __init__.py
│   │   │   ├── routes/         # API route handlers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── health.py   # Health check endpoints
│   │   │   │   └── predictions.py # Prediction endpoints
│   │   │   └── v1/             # API versioning
│   │   │       └── model_management.py # Model management endpoints
│   │   ├── core/               # Core application logic
│   │   │   ├── __init__.py
│   │   │   ├── config.py       # Pydantic settings
│   │   │   ├── auth.py         # Authentication logic
│   │   │   ├── exceptions.py   # Custom exceptions
│   │   │   ├── error_handlers.py # Error handling middleware
│   │   │   ├── logging.py      # Logging configuration
│   │   │   └── validation.py   # Input validation
│   │   ├── models/             # Pydantic data models
│   │   │   ├── __init__.py
│   │   │   ├── prediction.py   # Prediction request/response models
│   │   │   └── schemas.py      # Database schemas
│   │   └── services/           # Business logic services
│   │       ├── __init__.py
│   │       ├── model_service.py # ML model inference
│   │       └── model_manager.py # Model lifecycle management
│   └── tests/                  # Test suite
│       ├── __init__.py
│       ├── conftest.py         # Pytest configuration
│       ├── test_api.py         # API endpoint tests
│       ├── test_model_manager.py # Model management tests
│       └── test_model_service.py # Model service tests
│
├── frontend/                   # React TypeScript frontend
│   ├── .gitignore              # Frontend-specific git ignore
│   ├── README.md               # Frontend documentation
│   ├── Dockerfile              # Frontend container configuration
│   ├── nginx.conf              # Nginx configuration for production
│   ├── package.json            # Node.js dependencies
│   ├── package-lock.json       # Locked Node.js dependencies
│   ├── tsconfig.json           # TypeScript configuration
│   ├── public/
│   │   ├── index.html          # Main HTML template
│   │   └── manifest.json       # PWA configuration
│   └── src/
│       ├── App.tsx             # Main application component
│       ├── index.tsx           # Application entry point
│       ├── reportWebVitals.ts  # Performance monitoring
│       ├── components/         # Reusable UI components
│       │   ├── Header.tsx      # Navigation header
│       │   ├── Footer.tsx      # Application footer
│       │   └── index.ts        # Component exports
│       ├── pages/              # Page components
│       │   ├── HomePage.tsx    # Landing page
│       │   ├── PredictionPage.tsx # Main prediction interface
│       │   ├── AboutPage.tsx   # About/information page
│       │   ├── NotFoundPage.tsx # 404 error page
│       │   └── index.ts        # Page exports
│       ├── services/           # API and external services
│       │   └── api.ts          # Backend API integration
│       └── styles/             # Styling and theming
│           └── theme.ts        # Design system theme
```
```

## Data Flow

### 1. Training Phase
```
Raw Data (CSV) → EDA → Feature Engineering → Model Training → Model Evaluation → Saved Model
```

### 2. Prediction Phase
```
User Input → Frontend Validation → API Request → Data Preprocessing → Model Prediction → Response → UI Display
```

## Feature Analysis

Based on the dataset analysis, the following features are available:

### Input Features:
- **id**: Unique identifier
- **brand**: Car manufacturer (BMW, Mercedes-Benz, Audi, etc.)
- **model**: Specific car model
- **model_year**: Year of manufacture (2000-2023)
- **mileage**: Total miles driven
- **fuel_type**: Gasoline, Diesel, Hybrid, Electric, E85 Flex Fuel
- **engine**: Engine specifications (HP, displacement, type)
- **transmission**: Transmission type (A/T, M/T, CVT, etc.)
- **ext_col**: Exterior color
- **int_col**: Interior color
- **accident**: Accident history (None reported, At least 1 accident)
- **clean_title**: Title status (Yes/No)

### Target Variable:
- **price**: Car price in USD (range: $3,499 - $244,896)

## Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.8+)
- **ML Libraries**: scikit-learn, pandas, numpy, XGBoost, LightGBM
- **Model Serialization**: pickle/joblib
- **Validation**: Pydantic v2
- **Testing**: pytest with coverage
- **Configuration**: Pydantic Settings
- **Authentication**: API Key based
- **Logging**: Structured logging with custom handlers

### Frontend
- **Framework**: React 18 with TypeScript
- **Styling**: Styled-components with responsive design
- **Build Tool**: Create React App with TypeScript template
- **Performance**: Web Vitals monitoring
- **PWA**: Progressive Web App capabilities

### Development & Deployment
- **Dependency Management**: Poetry (Python), npm (Node.js)
- **Containerization**: Docker with multi-stage builds
- **Orchestration**: Docker Compose with profiles
- **Deployment Scripts**: Cross-platform (deploy.sh, deploy.ps1)
- **Web Server**: Nginx (production frontend)
- **Environment Management**: .env files with examples

### Data Science
- **Notebooks**: Jupyter with comprehensive EDA and modeling
- **Model Management**: Versioning and backup systems
- **Feature Engineering**: Advanced preprocessing pipelines
- **Evaluation**: Comprehensive model comparison and metrics

### Data Science
- **Environment**: Jupyter Notebooks
- **Libraries**: pandas, numpy, scikit-learn, matplotlib, seaborn
- **Model Types**: Random Forest, Gradient Boosting, Linear Regression

### Deployment
- **Containerization**: Docker
- **Orchestration**: Docker Compose
- **Web Server**: Uvicorn (FastAPI)

## API Endpoints

### Health Check

#### GET /health
Health check endpoint for monitoring service availability.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "1.0.0"
}
```

### Prediction API

#### POST /api/v1/predict
Predicts the price of a used car based on input features.

**Request Body:**
```json
{
  "brand": "Toyota",
  "model": "Camry",
  "year": 2020,
  "milage": 25000,
  "fuel_type": "Gasoline",
  "engine": "2.5L 4-Cylinder 203HP",
  "transmission": "Automatic",
  "ext_col": "White",
  "int_col": "Black",
  "accident": "None reported",
  "clean_title": "Yes"
}
```

**Response:**
```json
{
  "predicted_price": 28500.00,
  "confidence_interval": {
    "lower": 26000.00,
    "upper": 31000.00
  },
  "model_version": "v1.2.0",
  "prediction_id": "pred_123456789",
  "processing_time_ms": 45
}
```

### Model Management

#### GET /api/v1/model/info
Returns current model information and statistics.

**Response:**
```json
{
  "model_name": "car_price_predictor",
  "version": "v1.2.0",
  "training_date": "2024-01-10T00:00:00Z",
  "features_count": 15,
  "model_type": "XGBoost",
  "performance_metrics": {
    "mae": 2150.50,
    "rmse": 3200.75,
    "r2_score": 0.89
  }
}
```

### Documentation

#### GET /docs
Interactive API documentation (Swagger UI).

#### GET /redoc
Alternative API documentation (ReDoc).

## Security Considerations

1. **Input Validation**: Strict validation of all input parameters
2. **Rate Limiting**: Prevent API abuse
3. **CORS**: Proper CORS configuration for frontend-backend communication
4. **Error Handling**: Secure error messages without exposing internal details

## Performance Optimization

1. **Model Loading**: Load model once at startup
2. **Caching**: Cache preprocessed data and frequent predictions
3. **Async Processing**: Use FastAPI's async capabilities
4. **Frontend Optimization**: Code splitting and lazy loading

## Monitoring and Logging

1. **API Metrics**: Request/response times, error rates
2. **Model Performance**: Prediction accuracy tracking
3. **User Analytics**: Usage patterns and popular car configurations

## Deployment

### Local Development

1. **Prerequisites**:
   - Docker and Docker Compose
   - Python 3.8+ with Poetry
   - Node.js 16+ with npm

2. **Environment Setup**:
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Install backend dependencies
   cd backend && poetry install
   
   # Install frontend dependencies
   cd frontend && npm install
   ```

3. **Running Services**:
   ```bash
   # Using deployment scripts
   ./deploy.sh        # Linux/macOS
   .\deploy.ps1       # Windows PowerShell
   
   # Or manually with Docker Compose
   docker-compose up --build
   ```

### Production Deployment

1. **Docker Compose**: Multi-container deployment with Nginx reverse proxy
2. **Environment Variables**: Secure configuration management via `.env` files
3. **Health Checks**: Automated service monitoring and restart policies
4. **Logging**: Centralized logging with structured output
5. **Backup**: Automated model and configuration backup

### Deployment Scripts

- **deploy.sh**: Linux/macOS deployment with comprehensive validation
- **deploy.ps1**: Windows PowerShell deployment with status monitoring
- **Features**: Prerequisites checking, service health validation, automated testing

## Development Workflow

1. **Data Science**: Develop and validate models in Jupyter notebooks
2. **Backend Development**: Implement API with comprehensive testing
3. **Frontend Development**: Build responsive UI with real-time validation
4. **Integration Testing**: End-to-end testing of complete pipeline
5. **Deployment**: Containerized deployment with automated scripts

## Future Enhancements

1. **Model Versioning**: A/B testing of different models
2. **Real-time Data**: Integration with live car market data
3. **Advanced Features**: Image recognition for car condition assessment
4. **Mobile App**: React Native mobile application
5. **Analytics Dashboard**: Admin panel for monitoring and insights

This architecture ensures scalability, maintainability, and provides a solid foundation for a production-ready used car price prediction application.