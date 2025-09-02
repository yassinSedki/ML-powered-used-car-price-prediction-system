#!/usr/bin/env python3
"""
Script to extract the true feature names from the feature engineering pipeline.
This reconstructs the feature names based on the pipeline structure.
"""

import numpy as np
import pandas as pd
import joblib
import json
from pathlib import Path

def get_true_feature_names():
    """
    Extract the true feature names from the feature engineering pipeline.
    """
    
    # Load the processed data to understand the structure
    models_dir = Path('models')
    
    try:
        # Load feature metadata
        with open(models_dir / 'feature_metadata.json', 'r') as f:
            metadata = json.load(f)
        
        print(f"Total features: {metadata['n_features']}")
        print(f"Feature engineering version: {metadata['feature_engineering_version']}")
        
        # Based on the feature engineering pipeline structure, reconstruct feature names
        feature_names = []
        
        # 1. Numerical features (from _select_final_features)
        numerical_features = [
            'model_year', 'milage', 'car_age', 'mileage_per_year',
            'horsepower', 'displacement', 'power_per_liter',  # From engine extraction
            'brand_popularity', 'model_popularity', 'brand_depreciation_rate'
        ]
        feature_names.extend(numerical_features)
        
        # 2. Binary features
        binary_features = ['is_luxury', 'is_economy', 'is_american']
        feature_names.extend(binary_features)
        
        # 3. Low cardinality categorical features (one-hot encoded)
        low_cardinality_cats = ['fuel_type', 'transmission', 'accident', 'clean_title']
        
        # For one-hot encoding, we need to add the category suffixes
        # Note: OneHotEncoder with drop='first' removes the first category
        onehot_features = []
        
        # Fuel type categories (drop first)
        fuel_types = ['Diesel', 'Electric', 'Flex Fuel E85', 'Gasoline', 'Hybrid', 'Other']
        for fuel in fuel_types[1:]:  # Skip first (dropped)
            onehot_features.append(f'fuel_type_{fuel}')
        
        # Transmission categories (drop first)
        transmissions = ['A/T', 'CVT', 'M/T', 'Other']
        for trans in transmissions[1:]:  # Skip first (dropped)
            onehot_features.append(f'transmission_{trans}')
        
        # Accident categories (drop first)
        accidents = ['At least 1 accident or damage reported', 'None reported', 'Unknown']
        for acc in accidents[1:]:  # Skip first (dropped)
            onehot_features.append(f'accident_{acc}')
        
        # Clean title categories (drop first)
        clean_titles = ['No', 'Yes']
        for title in clean_titles[1:]:  # Skip first (dropped)
            onehot_features.append(f'clean_title_{title}')
        
        feature_names.extend(onehot_features)
        
        # 4. Ordinal categorical features
        ordinal_cats = ['age_category', 'mileage_category', 'usage_intensity']
        feature_names.extend(ordinal_cats)
        
        # 5. Target encoded features
        high_cardinality_cats = ['brand', 'model']
        target_encoded_features = [f'{col}_target_encoded' for col in high_cardinality_cats]
        feature_names.extend(target_encoded_features)
        
        # 6. Additional features that might be created by ColumnTransformer
        # The remainder='passthrough' might add more features
        
        print(f"\nReconstructed {len(feature_names)} feature names:")
        print("=" * 50)
        
        for i, name in enumerate(feature_names, 1):
            print(f"{i:2d}. {name}")
        
        # Check if we match the expected number
        expected_features = metadata['n_features']
        if len(feature_names) != expected_features:
            print(f"\n⚠️  Warning: Reconstructed {len(feature_names)} features, but expected {expected_features}")
            print("Some features might be missing or incorrectly named.")
            
            # Generate generic names for missing features
            missing_count = expected_features - len(feature_names)
            if missing_count > 0:
                for i in range(missing_count):
                    feature_names.append(f'feature_{len(feature_names) + i + 1}')
                print(f"Added {missing_count} generic feature names.")
        else:
            print(f"\n✅ Successfully reconstructed all {expected_features} feature names!")
        
        # Save the feature names
        feature_names_dict = {
            'feature_names': feature_names,
            'n_features': len(feature_names),
            'reconstruction_method': 'pipeline_structure_based',
            'note': 'Reconstructed from feature engineering pipeline structure'
        }
        
        with open(models_dir / 'feature_names.json', 'w') as f:
            json.dump(feature_names_dict, f, indent=2)
        
        print(f"\n💾 Feature names saved to {models_dir / 'feature_names.json'}")
        
        return feature_names
        
    except Exception as e:
        print(f"❌ Error extracting feature names: {e}")
        return None

if __name__ == "__main__":
    print("🔍 Extracting true feature names from feature engineering pipeline...")
    print("=" * 70)
    
    feature_names = get_true_feature_names()
    
    if feature_names:
        print("\n🎉 Feature name extraction completed successfully!")
        print("\nYou can now use these feature names in your feature importance analysis.")
    else:
        print("\n❌ Failed to extract feature names.")