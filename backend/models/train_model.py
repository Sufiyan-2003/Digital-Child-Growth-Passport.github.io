import pandas as pd
import numpy as np
import json
import joblib
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

def prepare_features(data):
    """Prepare features for model training"""
    features = []
    targets = []
    child_ids = []
    
    for child_id, child in data['children'].items():
        # Extract features
        feature_vector = []
        
        # Developmental delays
        dev_risk = child.get('developmental_risk', {})
        feature_vector.extend([
            dev_risk.get('GM_delay', 0),
            dev_risk.get('FM_delay', 0),
            dev_risk.get('LC_delay', 0),
            dev_risk.get('COG_delay', 0),
            dev_risk.get('SE_delay', 0),
            dev_risk.get('num_delays', 0)
        ])
        
        # Nutrition
        nutrition = child.get('nutrition', {})
        feature_vector.extend([
            nutrition.get('underweight', 0),
            nutrition.get('stunting', 0),
            nutrition.get('wasting', 0),
            nutrition.get('anemia', 0),
            nutrition.get('nutrition_score', 0)
        ])
        
        # Neuro behavioral (encode categories)
        neuro = child.get('neuro_behavioral', {})
        autism_map = {'Low': 0, 'Moderate': 1, 'High': 2}
        adhd_map = {'Low': 0, 'Moderate': 1, 'High': 2}
        behavior_map = {'Low': 0, 'Moderate': 1, 'High': 2}
        
        feature_vector.extend([
            autism_map.get(neuro.get('autism_risk', 'Low'), 0),
            adhd_map.get(neuro.get('adhd_risk', 'Low'), 0),
            behavior_map.get(neuro.get('behavior_risk', 'Low'), 0)
        ])
        
        # Environment
        env = child.get('environment', {})
        feature_vector.extend([
            env.get('parent_child_interaction_score', 0),
            env.get('parent_mental_health_score', 0),
            env.get('home_stimulation_score', 0),
            1 if env.get('play_materials') == 'Yes' else 0,
            {'Low': 0, 'Medium': 1, 'High': 2}.get(env.get('caregiver_engagement', 'Low'), 0),
            1 if env.get('language_exposure') == 'Adequate' else 0,
            1 if env.get('safe_water') == 'Yes' else 0,
            1 if env.get('toilet_facility') == 'Yes' else 0
        ])
        
        # Developmental assessment
        dev_assess = child.get('developmental_assessment', {})
        feature_vector.extend([
            dev_assess.get('GM_DQ', 0),
            dev_assess.get('FM_DQ', 0),
            dev_assess.get('LC_DQ', 0),
            dev_assess.get('COG_DQ', 0),
            dev_assess.get('SE_DQ', 0),
            dev_assess.get('Composite_DQ', 0)
        ])
        
        # Target: high risk (1) or not (0)
        risk_category = child.get('baseline_risk', {}).get('baseline_category', 'Low')
        target = 1 if risk_category in ['High', 'Critical'] else 0
        
        features.append(feature_vector)
        targets.append(target)
        child_ids.append(child_id)
    
    return np.array(features), np.array(targets), child_ids

def train_model(X, y):
    """Train the model"""
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Train Random Forest
    rf_model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        class_weight='balanced'
    )
    rf_model.fit(X_train, y_train)
    
    # Train Gradient Boosting
    gb_model = GradientBoostingClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42
    )
    gb_model.fit(X_train, y_train)
    
    # Evaluate
    rf_pred = rf_model.predict(X_test)
    gb_pred = gb_model.predict(X_test)
    
    rf_accuracy = accuracy_score(y_test, rf_pred)
    gb_accuracy = accuracy_score(y_test, gb_pred)
    
    # Use best model
    if rf_accuracy >= gb_accuracy:
        best_model = rf_model
        best_accuracy = rf_accuracy
        model_name = 'RandomForest'
    else:
        best_model = gb_model
        best_accuracy = gb_accuracy
        model_name = 'GradientBoosting'
    
    # Calculate metrics
    precision = precision_score(y_test, best_model.predict(X_test), average='weighted')
    recall = recall_score(y_test, best_model.predict(X_test), average='weighted')
    f1 = f1_score(y_test, best_model.predict(X_test), average='weighted')
    
    # Feature importance
    feature_names = [
        'GM_delay', 'FM_delay', 'LC_delay', 'COG_delay', 'SE_delay', 'num_delays',
        'underweight', 'stunting', 'wasting', 'anemia', 'nutrition_score',
        'autism_risk', 'adhd_risk', 'behavior_risk',
        'parent_interaction', 'parent_mental', 'home_stimulation', 'play_materials',
        'caregiver_engagement', 'language_exposure', 'safe_water', 'toilet',
        'GM_DQ', 'FM_DQ', 'LC_DQ', 'COG_DQ', 'SE_DQ', 'Composite_DQ'
    ]
    
    feature_importance = dict(zip(feature_names, best_model.feature_importances_))
    
    return {
        'model': best_model,
        'model_name': model_name,
        'accuracy': best_accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'feature_importance': feature_importance,
        'train_size': len(X_train),
        'test_size': len(X_test)
    }

def train_and_save_model():
    """Train model and save to file"""
    # Load data
    with open('data/processed/ecd_data.json', 'r') as f:
        data = json.load(f)
    
    # Prepare features
    X, y, child_ids = prepare_features(data)
    
    # Train model
    results = train_model(X, y)
    
    # Save model
    joblib.dump(results['model'], 'saved_model/ecd_model.pkl')
    
    # Save metadata
    metadata = {
        'model_name': results['model_name'],
        'accuracy': results['accuracy'],
        'precision': results['precision'],
        'recall': results['recall'],
        'f1_score': results['f1_score'],
        'feature_importance': results['feature_importance'],
        'trained_on': len(child_ids),
        'feature_count': X.shape[1]
    }
    
    with open('saved_model/metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    return metadata

if __name__ == '__main__':
    print("Training model...")
    results = train_and_save_model()
    print(f"Model trained with accuracy: {results['accuracy']:.2%}")
    print(f"Top 5 features:")
    top_features = sorted(results['feature_importance'].items(), key=lambda x: x[1], reverse=True)[:5]
    for feature, importance in top_features:
        print(f"  {feature}: {importance:.3f}")