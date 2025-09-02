# Used Car Price Prediction

A comprehensive machine learning web application for predicting used car prices using advanced ML techniques and modern web technologies.

## 🚗 Features

- **Accurate Price Prediction**: Advanced ML models (XGBoost, LightGBM, Random Forest) with hyperparameter optimization
- **Interactive Web Interface**: Modern React TypeScript frontend with responsive design
- **Production-Ready API**: FastAPI backend with comprehensive health monitoring and model management
- **Advanced ML Pipeline**: Complete data science workflow from EDA to model deployment
- **Poetry Dependency Management**: Modern Python dependency management with Poetry
- **Docker Deployment**: Containerized application with multi-service orchestration

## 📊 Dataset Overview

The dataset contains **314,223 used car records** with comprehensive feature engineering:

### Original Features
- **Brand**: Car manufacturer (Toyota, Honda, BMW, etc.)
- **Model**: Specific car model
- **Year**: Manufacturing year
- **Mileage**: Total distance traveled
- **Fuel Type**: Gasoline, Diesel, Hybrid, Electric
- **Engine**: Engine specifications and power
- **Transmission**: Manual or Automatic
- **Exterior Color**: Car's exterior color
- **Interior Color**: Interior color scheme
- **Accident History**: Previous accident records
- **Clean Title**: Title status verification
- **Price**: Target variable (what we predict)

### Engineered Features
- **Engine Features**: Extracted horsepower and displacement from engine descriptions
- **Domain Features**: Power-to-weight ratios, brand popularity, depreciation rates
- **Categorical Encoding**: Target encoding for high-cardinality features, one-hot encoding for low-cardinality
- **Advanced Preprocessing**: KNN imputation, outlier handling, robust scaling

## 🏗️ Architecture

```
Used Car Price Prediction/
├── backend/                 # FastAPI backend service
│   ├── app/
│   │   ├── api/            # API routes and endpoints
│   │   │   ├── routes/     # Health, prediction routes
│   │   │   └── v1/         # API versioning
│   │   ├── core/           # Core configurations and auth
│   │   ├── models/         # Pydantic models
│   │   └── services/       # ML model services
│   ├── models/             # Trained ML models and artifacts
│   └── Dockerfile          # Backend containerization
├── frontend/               # React TypeScript frontend
│   ├── src/
│   │   ├── components/     # Reusable React components
│   │   ├── pages/          # Application pages
│   │   ├── services/       # API integration services
│   │   └── styles/         # Styled components
│   ├── package.json        # Node.js dependencies
│   └── Dockerfile          # Frontend containerization
├── notebooks/              # Jupyter notebooks for ML pipeline
│   ├── 01_exploratory_data_analysis.ipynb
│   ├── 02_feature_engineering.ipynb
│   └── 03_model_training.ipynb
├── models/                 # ML model artifacts and metadata
│   ├── *.pkl              # Trained models (XGBoost, LightGBM, Random Forest)
│   ├── *.npy              # Processed datasets
│   └── json/              # Feature metadata and configurations
├── dataset/                # Raw and processed data
├── pyproject.toml          # Poetry configuration
└── docker-compose.yml      # Multi-service deployment
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Poetry (for Python dependency management)
- Docker (optional, for containerized deployment)

### Poetry Setup (Recommended)

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Used_Cars_Prices
   ```

2. **Install Poetry** (if not already installed):
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   # or on Windows:
   (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | python -
   ```

3. **Install all dependencies**:
   ```bash
   poetry install
   ```

4. **Activate the virtual environment**:
   ```bash
   poetry shell
   ```

### Data Science Environment Setup

1. **Install notebook dependencies**:
   ```bash
   poetry install --with notebooks
   ```

2. **Launch Jupyter notebooks**:
   ```bash
   poetry run jupyter notebook notebooks/
   ```

   **Available Notebooks**:
   - `01_exploratory_data_analysis.ipynb`: Comprehensive EDA and data insights
   - `02_feature_engineering.ipynb`: Advanced feature engineering pipeline
   - `03_model_training.ipynb`: Model training with hyperparameter optimization

### Backend Setup

1. **Install API dependencies**:
   ```bash
   poetry install --with api
   ```

2. **Set up environment variables**:
   ```bash
   cp backend/.env.example backend/.env
   # Edit .env with your configurations
   ```

3. **Run the API server**:
   ```bash
   cd backend
   poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   **API Endpoints**:
   - API Documentation: `http://localhost:8000/docs`
   - Health Check: `http://localhost:8000/health`
   - Prediction: `http://localhost:8000/api/v1/predict`
   - Model Info: `http://localhost:8000/api/v1/model/info`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Start development server**:
   ```bash
   npm start
   # or
   yarn start
   ```

   The application will be available at `http://localhost:3000`

### Docker Deployment

1. **Build and run with Docker Compose**:
   ```bash
   docker-compose up --build
   ```

   This will start:
   - Backend API on `http://localhost:8000`
   - Frontend on `http://localhost:3000`

2. **Run in detached mode**:
   ```bash
   docker-compose up -d
   ```

3. **View logs**:
   ```bash
   docker-compose logs -f
   ```

4. **Stop services**:
   ```bash
   docker-compose down
   ```

### Alternative Setup (Legacy)

If you prefer using traditional requirements.txt:

```bash
# Backend
cd backend
pip install -r requirements.txt

# For notebooks
pip install -r requirements.txt jupyter matplotlib seaborn
```

## 📁 Project Structure

```
Used_Cars_Prices/
├── backend/                     # FastAPI backend service
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── api/
│   │   │   ├── __init__.py      # API router configuration
│   │   │   ├── routes/
│   │   │   │   ├── health.py    # Health check endpoints
│   │   │   │   └── predictions.py # Car price prediction endpoints
│   │   │   └── v1/
│   │   │       └── model_management.py # Model management endpoints
│   │   ├── core/
│   │   │   ├── config.py        # Application configuration
│   │   │   ├── auth.py          # API authentication
│   │   │   ├── exceptions.py    # Custom exception classes
│   │   │   └── error_handlers.py # Global error handling
│   │   ├── models/
│   │   │   ├── prediction.py    # Prediction request/response models
│   │   │   └── response.py      # API response models
│   │   └── services/
│   │       └── model_service.py # ML model loading and inference
│   ├── models/                  # Trained ML models directory
│   ├── requirements.txt         # Legacy Python dependencies
│   ├── test-requirements.txt    # Testing dependencies
│   ├── Dockerfile              # Backend container configuration
│   └── README.md               # Backend-specific documentation
├── frontend/                    # React TypeScript frontend
│   ├── public/                  # Static assets
│   ├── src/
│   │   ├── components/
│   │   │   ├── Header.tsx       # Navigation header
│   │   │   ├── Footer.tsx       # Application footer
│   │   │   └── PredictionForm.tsx # Car prediction form
│   │   ├── pages/
│   │   │   ├── HomePage.tsx     # Landing page
│   │   │   ├── PredictionPage.tsx # Prediction interface
│   │   │   ├── AboutPage.tsx    # About page
│   │   │   └── NotFoundPage.tsx # 404 error page
│   │   ├── services/
│   │   │   └── apiService.ts    # API integration service
│   │   ├── styles/              # Styled components
│   │   ├── App.tsx             # Main application component
│   │   └── index.tsx           # Application entry point
│   ├── package.json            # Node.js dependencies
│   ├── Dockerfile              # Frontend container configuration
│   └── README.md               # Frontend-specific documentation
├── notebooks/                   # Jupyter notebooks for ML pipeline
│   ├── 01_exploratory_data_analysis.ipynb # Comprehensive EDA
│   ├── 02_feature_engineering.ipynb       # Advanced feature engineering
│   └── 03_model_training.ipynb            # Model training & optimization
├── models/                      # ML model artifacts and metadata
│   ├── *.pkl                   # Trained models (XGBoost, LightGBM, etc.)
│   ├── *.npy                   # Processed datasets
│   ├── csv/                    # Model evaluation results
│   └── json/                   # Feature metadata and configurations
├── dataset/                     # Raw and processed datasets
│   ├── train.csv               # Training data
│   ├── test.csv                # Test data
│   └── sample_submission.csv   # Submission format
├── pyproject.toml              # Poetry configuration and dependencies
├── poetry.lock                 # Locked dependency versions
├── docker-compose.yml          # Multi-service deployment
├── DEPLOYMENT.md               # Deployment instructions
├── ARCHITECTURE.md             # System architecture documentation
└── README.md                   # Main project documentation
```

## 🧪 Development Workflow

### Data Science Workflow

1. **Exploratory Data Analysis**: 
   ```bash
   poetry run jupyter notebook notebooks/01_exploratory_data_analysis.ipynb
   ```
   - Comprehensive data exploration and visualization
   - Missing value analysis and outlier detection
   - Feature correlation and distribution analysis

2. **Feature Engineering**: 
   ```bash
   poetry run jupyter notebook notebooks/02_feature_engineering.ipynb
   ```
   - Advanced feature extraction from engine descriptions
   - Target encoding for high-cardinality categorical features
   - Domain-specific automotive feature creation
   - Robust preprocessing pipeline with KNN imputation

3. **Model Training**: 
   ```bash
   poetry run jupyter notebook notebooks/03_model_training.ipynb
   ```
   - Baseline model comparison (13 different algorithms)
   - Hyperparameter optimization using Optuna
   - Model evaluation with comprehensive metrics
   - Feature importance analysis

4. **Model Deployment**: Best models are automatically saved to `models/` directory

### Backend Development

1. **Install development dependencies**:
   ```bash
   poetry install --with dev
   ```

2. **Code formatting and linting**:
   ```bash
   poetry run black backend/
   poetry run flake8 backend/
   poetry run mypy backend/
   ```

3. **Run tests**:
   ```bash
   poetry run pytest backend/tests/ --cov=backend
   ```

4. **API Development**: 
   - Add new endpoints in `backend/app/api/routes/`
   - Update model services in `backend/app/services/`
   - Automatic API documentation at `/docs`

### Frontend Development

1. **Component Development**: Create reusable components in `frontend/src/components/`
2. **Page Development**: Add new pages in `frontend/src/pages/`
3. **API Integration**: Update `frontend/src/services/apiService.ts`
4. **Styling**: Use styled-components for consistent theming

### Testing

**Backend Testing**:
```bash
poetry run pytest backend/tests/ -v
```

**Frontend Testing**:
```bash
cd frontend
npm test
```

## 🧪 Testing

### Backend Testing

```bash
# Run all tests with coverage
poetry run pytest backend/tests/ --cov=backend --cov-report=html

# Run specific test categories
poetry run pytest backend/tests/test_api.py -v
poetry run pytest backend/tests/test_models.py -v
```

### Frontend Testing

```bash
cd frontend
npm test
npm run test:coverage
```

### API Testing

**Health Check**:
```bash
curl http://localhost:8000/health
```

**Model Information**:
```bash
curl http://localhost:8000/api/v1/model/info
```

**Single Car Prediction**:
```bash
curl -X POST "http://localhost:8000/api/v1/predict" \
     -H "Content-Type: application/json" \
     -d '{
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
     }'
```

**Batch Prediction**:
```bash
curl -X POST "http://localhost:8000/api/v1/predict/batch" \
     -H "Content-Type: application/json" \
     -d '{
       "cars": [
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
       ]
     }'
```

## 📊 Model Performance

### Best Performing Models

| Model | RMSE | R² | MAPE | Within 10% | Training Time |
|-------|------|----|----- |------------|---------------|
| **LightGBM** | $71,961 | 0.149 | 53.0% | 18.6% | 0.73s |
| **XGBoost** | $73,876 | 0.103 | 53.6% | 19.0% | 1.97s |
| **Random Forest** | $74,942 | 0.077 | 57.0% | 19.1% | 28.74s |

### Model Features

- **Algorithms**: Ensemble methods with hyperparameter optimization
- **Features**: 87 engineered features including:
  - Engine horsepower and displacement extraction
  - Brand popularity and depreciation rates
  - Power-to-weight ratios and domain-specific features
  - Target-encoded high-cardinality categorical features
- **Training Data**: 188,533 samples
- **Validation Strategy**: Stratified train-validation split
- **Hyperparameter Tuning**: Optuna-based Bayesian optimization
- **Feature Engineering**: Advanced preprocessing pipeline with KNN imputation

### Model Artifacts

Trained models and artifacts are stored in the `models/` directory:
- `lightgbm_optimized.pkl`: Best performing LightGBM model
- `xgboost_optimized.pkl`: Optimized XGBoost model
- `random_forest_optimized.pkl`: Tuned Random Forest model
- `feature_metadata.json`: Feature engineering metadata
- `baseline_results.csv`: Comprehensive model comparison results

## 🔍 API Documentation

### Prediction Endpoint

**POST** `/predict`

Predicts car price based on input features.

**Request Body:**
```json
{
  "brand": "string",
  "model": "string",
  "model_year": 2018,
  "mileage": 13750,
  "fuel_type": "Gasoline",
  "engine": "string",
  "transmission": "string",
  "ext_col": "string",
  "int_col": "string",
  "accident": "None reported",
  "clean_title": "Yes"
}
```

**Response:**
```json
{
  "predicted_price": 55000.50,
  "confidence_interval": {
    "lower": 52000.00,
    "upper": 58000.00
  },
  "model_version": "1.0.0",
  "prediction_id": "uuid-string"
}
```

### Other Endpoints

- **GET** `/health` - Health check
- **GET** `/model/info` - Model information
- **GET** `/docs` - Interactive API documentation

## 🔧 Technology Stack

### Backend
- **Framework**: FastAPI with async support
- **ML Libraries**: scikit-learn, XGBoost, LightGBM, pandas, numpy
- **Optimization**: Optuna for hyperparameter tuning
- **API Documentation**: Swagger/OpenAPI automatic generation
- **Validation**: Pydantic v2 with type safety
- **Monitoring**: Comprehensive health checks and system monitoring
- **Authentication**: API key-based authentication
- **Logging**: Loguru for structured logging

### Frontend
- **Framework**: React 18 with TypeScript
- **Styling**: Styled Components with modern design
- **Routing**: React Router v6
- **Forms**: React Hook Form with validation
- **HTTP Client**: Axios with interceptors
- **Notifications**: React Toastify
- **Icons**: Font Awesome
- **Build Tool**: Create React App with TypeScript

### Data Science & ML
- **Analysis**: Jupyter notebooks with comprehensive EDA
- **Visualization**: matplotlib, seaborn, plotly for interactive plots
- **ML Algorithms**: 
  - Ensemble methods (Random Forest, Extra Trees)
  - Gradient boosting (XGBoost, LightGBM)
  - Linear models (Ridge, Lasso, ElasticNet)
  - Support Vector Machines, K-Nearest Neighbors
- **Feature Engineering**: Custom sklearn transformers and pipelines
- **Optimization**: Optuna for Bayesian hyperparameter optimization
- **Preprocessing**: Advanced imputation, encoding, and scaling techniques

### Development & Deployment
- **Dependency Management**: Poetry for Python, npm/yarn for Node.js
- **Code Quality**: Black, flake8, mypy, pre-commit hooks
- **Testing**: pytest with coverage, Jest for frontend
- **Containerization**: Docker with multi-stage builds
- **Orchestration**: Docker Compose for development
- **Web Server**: Uvicorn with ASGI for high performance
- **Environment**: Python 3.11+, Node.js 18+

### Data Pipeline
- **Data Processing**: pandas with optimized operations
- **Feature Storage**: Joblib for model persistence, numpy for arrays
- **Metadata Management**: JSON-based feature and model metadata
- **Pipeline Versioning**: Structured model artifacts and versioning

## 🤝 Contributing

1. **Fork the repository**
2. **Set up development environment**:
   ```bash
   poetry install --with dev,test
   poetry run pre-commit install
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/amazing-feature
   ```
4. **Make your changes and ensure tests pass**:
   ```bash
   poetry run pytest
   poetry run black .
   poetry run flake8
   ```
5. **Commit your changes**:
   ```bash
   git commit -m 'Add amazing feature'
   ```
6. **Push to the branch**:
   ```bash
   git push origin feature/amazing-feature
   ```
7. **Open a Pull Request**

### Development Guidelines

- Follow PEP 8 style guidelines
- Write comprehensive tests for new features
- Update documentation for API changes
- Use type hints for better code clarity
- Follow conventional commit messages

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support, email [sedkiyassin19@gmail.com] or create an issue in the repository.

## 🚀 Future Enhancements

- [ ] **Advanced Model Techniques**:
  - [ ] Deep learning models (Neural Networks)
  - [ ] Advanced ensemble methods (Stacking, Blending)
  - [ ] Time-series analysis for depreciation modeling
  
- [ ] **Production Features**:
  - [ ] Real-time model monitoring and drift detection
  - [ ] A/B testing framework for model comparison
  - [ ] Automated model retraining pipeline
  - [ ] Model explainability dashboard (SHAP, LIME)
  
- [ ] **Application Enhancements**:
  - [ ] Mobile application (React Native)
  - [ ] Advanced analytics dashboard
  - [ ] Integration with external car APIs (KBB, Edmunds)
  - [ ] Image-based car feature extraction
  - [ ] Market trend analysis and predictions
  
- [ ] **Infrastructure**:
  - [ ] Kubernetes deployment
  - [ ] CI/CD pipeline with GitHub Actions
  - [ ] Database integration for historical data
  - [ ] Caching layer for improved performance
  - [ ] Load balancing and auto-scaling

---

**Happy Predicting! 🚗💰**