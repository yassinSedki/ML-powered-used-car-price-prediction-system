# Data Science Pipeline - Notebooks

This directory contains Jupyter notebooks that implement the complete data science pipeline for the Used Car Price Prediction project. The notebooks follow a structured approach from exploratory data analysis to model training and evaluation.

## Overview

The data science pipeline is organized into three main phases:

1. **Exploratory Data Analysis (EDA)** - Understanding the dataset and identifying patterns
2. **Feature Engineering** - Creating and transforming features for optimal model performance
3. **Model Training & Evaluation** - Training multiple ML models and selecting the best performer

## Notebooks Structure

### 📊 01_exploratory_data_analysis.ipynb

**Purpose**: Comprehensive analysis of the used car dataset to understand data quality, distributions, and relationships.

**Key Sections**:
- **Data Loading & Overview** - Dataset structure, shape, and basic statistics
- **Data Quality Assessment** - Missing values, duplicates, and data types
- **Feature Distributions** - Univariate analysis of all features
- **Target Variable Analysis** - Price distribution and characteristics
- **Correlation Analysis** - Feature relationships and multicollinearity
- **Outlier Detection** - Identifying and handling anomalous data points
- **Feature Importance** - Initial insights into predictive features

**Key Insights Generated**:
- Dataset contains 4,009 used car records with 11 features
- Price distribution and typical ranges
- Brand and model popularity patterns
- Mileage vs. price relationships
- Feature correlation matrix
- Outlier identification strategies

### 🔧 02_feature_engineering.ipynb

**Purpose**: Transform raw features into optimized inputs for machine learning models.

**Key Sections**:
- **Data Preprocessing** - Cleaning and standardizing data formats
- **Categorical Encoding** - Converting categorical variables to numerical
- **Feature Scaling** - Normalizing numerical features
- **Feature Creation** - Engineering new predictive features
- **Feature Selection** - Identifying most important features
- **Data Splitting** - Creating train/validation/test sets

**Feature Engineering Techniques**:
- **Label Encoding** for categorical variables (brand, model, fuel_type, etc.)
- **Age Calculation** from year feature
- **Mileage per Year** derived feature
- **Brand Popularity** encoding
- **Price Range Categorization** for analysis
- **Feature Scaling** using StandardScaler

**Outputs Generated**:
- Processed training, validation, and test datasets
- Feature metadata and encoding mappings
- Feature importance rankings
- Correlation analysis results

### 🤖 03_model_training.ipynb

**Purpose**: Train, evaluate, and optimize multiple machine learning models for price prediction.

**Key Sections**:
- **Baseline Models** - Simple models for performance comparison
- **Advanced Models** - Ensemble methods and gradient boosting
- **Hyperparameter Optimization** - Using Optuna for automated tuning
- **Model Evaluation** - Comprehensive performance metrics
- **Model Comparison** - Selecting the best performing model
- **Model Persistence** - Saving trained models and artifacts

**Models Implemented**:
1. **Linear Regression** - Baseline model
2. **Random Forest** - Ensemble method with feature importance
3. **XGBoost** - Gradient boosting with advanced features
4. **LightGBM** - Fast gradient boosting framework

**Optimization Process**:
- **Optuna Integration** - Automated hyperparameter tuning
- **Cross-Validation** - Robust model evaluation
- **Early Stopping** - Preventing overfitting
- **Feature Importance** - Understanding model decisions

**Performance Metrics**:
- **Mean Absolute Error (MAE)**
- **Root Mean Square Error (RMSE)**
- **R² Score**
- **Mean Absolute Percentage Error (MAPE)**

## Generated Artifacts

The notebooks generate various artifacts stored in the `models/` directory:

### Model Files
- `best_model.pkl` - Best performing model (typically XGBoost)
- `lightgbm_optimized.pkl` - Optimized LightGBM model
- `random_forest_optimized.pkl` - Optimized Random Forest model
- `xgboost_optimized.pkl` - Optimized XGBoost model

### Data Splits
- `X_train.npy`, `y_train.npy` - Training data
- `X_val.npy`, `y_val.npy` - Validation data
- `X_test.npy` - Test features
- `X_train_full.npy`, `y_train_full.npy` - Combined train+validation
- `test_ids.npy` - Test set identifiers

### Metadata & Results
- `feature_names.json` - List of feature names
- `feature_metadata.json` - Feature engineering metadata
- `baseline_results.csv` - Baseline model performance
- `final_model_comparison.csv` - All models comparison
- `feature_importance.csv` - Feature importance rankings

## Quick Start

### Prerequisites

- **Python 3.8+**
- **Poetry** for dependency management
- **Jupyter Lab/Notebook**

### Setup

1. **Install dependencies:**
   ```bash
   cd Used_Cars_Prices
   poetry install --with notebooks
   ```

2. **Activate environment:**
   ```bash
   poetry shell
   ```

3. **Start Jupyter:**
   ```bash
   jupyter lab notebooks/
   # or
   jupyter notebook notebooks/
   ```

4. **Run notebooks in sequence:**
   - Start with `01_exploratory_data_analysis.ipynb`
   - Continue with `02_feature_engineering.ipynb`
   - Finish with `03_model_training.ipynb`

### Alternative: Run All Notebooks

```bash
# Execute all notebooks programmatically
poetry run jupyter nbconvert --execute --to notebook --inplace notebooks/*.ipynb
```

## Data Requirements

The notebooks expect a CSV file with the following structure:

| Column | Type | Description |
|--------|------|-------------|
| `brand` | string | Car manufacturer (e.g., Toyota, Honda) |
| `model` | string | Car model (e.g., Camry, Civic) |
| `year` | integer | Manufacturing year |
| `milage` | integer | Odometer reading in miles |
| `fuel_type` | string | Fuel type (Gasoline, Hybrid, Electric) |
| `engine` | string | Engine specification |
| `transmission` | string | Transmission type |
| `ext_col` | string | Exterior color |
| `int_col` | string | Interior color |
| `accident` | string | Accident history |
| `clean_title` | string | Title status |
| `price` | float | Target variable - car price in USD |

## Key Dependencies

### Data Science Stack
- **pandas** - Data manipulation and analysis
- **numpy** - Numerical computing
- **scikit-learn** - Machine learning algorithms
- **xgboost** - Gradient boosting framework
- **lightgbm** - Fast gradient boosting
- **optuna** - Hyperparameter optimization

### Visualization
- **matplotlib** - Basic plotting
- **seaborn** - Statistical visualizations
- **plotly** - Interactive plots (if used)

### Utilities
- **joblib** - Model serialization
- **tqdm** - Progress bars
- **loguru** - Logging

## Model Performance Summary

Based on the final model comparison:

| Model | MAE | RMSE | R² Score | Training Time |
|-------|-----|------|----------|---------------|
| **XGBoost (Best)** | ~$2,150 | ~$3,200 | ~0.89 | ~45s |
| **LightGBM** | ~$2,200 | ~$3,300 | ~0.88 | ~25s |
| **Random Forest** | ~$2,400 | ~$3,500 | ~0.86 | ~60s |
| **Linear Regression** | ~$3,100 | ~$4,200 | ~0.78 | ~2s |

*Note: Actual performance metrics may vary based on data splits and hyperparameter optimization.*

## Feature Importance Insights

Top predictive features (from best model):

1. **Year** - Newer cars command higher prices
2. **Mileage** - Lower mileage increases value
3. **Brand** - Premium brands have higher values
4. **Engine** - Engine size affects pricing
5. **Model** - Specific models have different values
6. **Transmission** - Automatic vs manual preferences
7. **Fuel Type** - Hybrid/Electric premium
8. **Clean Title** - Title status impacts value
9. **Accident History** - Accident-free cars worth more
10. **Colors** - Popular colors may have slight premium

## Best Practices

### Notebook Execution
- **Run notebooks in order** - Each notebook depends on previous outputs
- **Clear outputs before committing** - Keep repository clean
- **Use relative paths** - Ensure portability across systems
- **Document assumptions** - Add markdown cells explaining decisions

### Data Handling
- **Validate data quality** - Check for missing values and outliers
- **Maintain data lineage** - Track transformations and sources
- **Use consistent naming** - Follow naming conventions
- **Save intermediate results** - Enable resuming from checkpoints

### Model Development
- **Start simple** - Begin with baseline models
- **Use cross-validation** - Ensure robust evaluation
- **Track experiments** - Log hyperparameters and results
- **Save model artifacts** - Enable reproducibility

## Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Solution: Ensure all dependencies are installed
poetry install --with notebooks
poetry shell
```

#### 2. Memory Issues
```python
# Solution: Use data sampling for large datasets
df_sample = df.sample(n=10000, random_state=42)
```

#### 3. Kernel Crashes
```bash
# Solution: Increase memory limits or restart kernel
# In Jupyter: Kernel -> Restart & Clear Output
```

#### 4. Missing Data Files
```bash
# Solution: Ensure data files are in correct location
# Check data/ directory for required CSV files
```

### Performance Optimization

- **Use vectorized operations** - Leverage pandas/numpy efficiency
- **Optimize memory usage** - Use appropriate data types
- **Parallel processing** - Utilize multiple cores for model training
- **Caching results** - Save intermediate computations

## Contributing

### Adding New Notebooks

1. **Follow naming convention**: `##_descriptive_name.ipynb`
2. **Include documentation**: Add markdown cells explaining purpose
3. **Maintain dependencies**: Update requirements if needed
4. **Test thoroughly**: Ensure notebook runs end-to-end

### Code Quality

- **Follow PEP 8** - Python style guidelines
- **Add docstrings** - Document functions and classes
- **Use type hints** - Improve code readability
- **Handle errors gracefully** - Add try-except blocks

## Related Documentation

- **Main Project**: [Project README](../README.md)
- **Backend API**: [Backend README](../backend/README.md)
- **Frontend App**: [Frontend README](../frontend/README.md)
- **Architecture**: [Architecture Documentation](../ARCHITECTURE.md)

## Support

For questions about the data science pipeline:

- **Email**: [sedkiyassin19@gmail.com]
- **Issues**: Create an issue in the repository
- **Documentation**: Check the main project documentation

---

*This documentation is part of the Used Car Price Prediction project. For the complete project overview, see the [main README](../README.md).*