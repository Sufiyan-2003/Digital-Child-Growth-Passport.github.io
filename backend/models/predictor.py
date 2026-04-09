import json
import numpy as np
import joblib
import os

class RiskPredictor:
    def __init__(self, model_path='saved_model/ecd_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.data = None
        
        # Load model if exists
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
        
        # Load data
        if os.path.exists('data/processed/ecd_data.json'):
            with open('data/processed/ecd_data.json', 'r') as f:
                self.data = json.load(f)
    
    def extract_features(self, child):
        """Extract features from child data"""
        features = []
        
        # Developmental delays
        dev_risk = child.get('developmental_risk', {})
        features.extend([
            dev_risk.get('GM_delay', 0),
            dev_risk.get('FM_delay', 0),
            dev_risk.get('LC_delay', 0),
            dev_risk.get('COG_delay', 0),
            dev_risk.get('SE_delay', 0),
            dev_risk.get('num_delays', 0)
        ])
        
        # Nutrition
        nutrition = child.get('nutrition', {})
        features.extend([
            nutrition.get('underweight', 0),
            nutrition.get('stunting', 0),
            nutrition.get('wasting', 0),
            nutrition.get('anemia', 0),
            nutrition.get('nutrition_score', 0)
        ])
        
        # Neuro behavioral
        neuro = child.get('neuro_behavioral', {})
        autism_map = {'Low': 0, 'Moderate': 1, 'High': 2}
        adhd_map = {'Low': 0, 'Moderate': 1, 'High': 2}
        behavior_map = {'Low': 0, 'Moderate': 1, 'High': 2}
        
        features.extend([
            autism_map.get(neuro.get('autism_risk', 'Low'), 0),
            adhd_map.get(neuro.get('adhd_risk', 'Low'), 0),
            behavior_map.get(neuro.get('behavior_risk', 'Low'), 0)
        ])
        
        # Environment
        env = child.get('environment', {})
        features.extend([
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
        features.extend([
            dev_assess.get('GM_DQ', 0),
            dev_assess.get('FM_DQ', 0),
            dev_assess.get('LC_DQ', 0),
            dev_assess.get('COG_DQ', 0),
            dev_assess.get('SE_DQ', 0),
            dev_assess.get('Composite_DQ', 0)
        ])
        
        return np.array(features).reshape(1, -1)
    
    def predict_child(self, child_id):
        """Predict risk for a single child"""
        if not self.data or child_id not in self.data['children']:
            return {'error': 'Child not found'}
        
        child = self.data['children'][child_id]
        
        # If model exists, use it
        if self.model:
            features = self.extract_features(child)
            proba = self.model.predict_proba(features)[0]
            risk_score = float(proba[1] * 100)
            prediction = int(self.model.predict(features)[0])
        else:
            # Fallback to rule-based
            num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
            nutrition_risk = child.get('nutrition', {}).get('nutrition_risk', 'Low')
            
            risk_score = num_delays * 15
            if nutrition_risk == 'High':
                risk_score += 20
            elif nutrition_risk == 'Medium':
                risk_score += 10
            
            risk_score = min(risk_score, 100)
            prediction = 1 if risk_score > 50 else 0
        
        # Determine category
        if risk_score < 25:
            risk_category = 'Low'
            priority = 'Routine'
        elif risk_score < 50:
            risk_category = 'Medium'
            priority = 'Monitor'
        elif risk_score < 75:
            risk_category = 'High'
            priority = 'Urgent'
        else:
            risk_category = 'Critical'
            priority = 'Immediate'
        
        # Improvement probability
        if child.get('intervention', {}).get('improvement_status') == 'Improved':
            improvement_prob = 0.85
        elif child.get('intervention', {}).get('improvement_status') == 'Worsened':
            improvement_prob = 0.25
        else:
            improvement_prob = 0.60
        
        return {
            'child_id': child_id,
            'risk_score': risk_score,
            'risk_category': risk_category,
            'priority': priority,
            'improvement_probability': improvement_prob,
            'next_visit_priority': priority,
            'model_used': 'ML' if self.model else 'Rule-Based'
        }
    
    def predict_awc(self, awc_code):
        """Predict risk for all children in an AWC"""
        if not self.data:
            return {'error': 'Data not loaded'}
        
        predictions = []
        for child_id, child in self.data['children'].items():
            if child['registration']['awc_code'] == awc_code:
                pred = self.predict_child(child_id)
                if 'error' not in pred:
                    predictions.append(pred)
        
        # Sort by risk score
        predictions.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return {
            'awc_code': awc_code,
            'total_children': len(predictions),
            'high_risk_count': sum(1 for p in predictions if p['risk_score'] > 50),
            'predictions': predictions[:50]
        }
    
    def predict_mandal(self, mandal_name):
        """Predict risk for all children in a mandal"""
        if not self.data:
            return {'error': 'Data not loaded'}
        
        predictions = []
        for child_id, child in self.data['children'].items():
            if child['registration']['mandal'] == mandal_name:
                pred = self.predict_child(child_id)
                if 'error' not in pred:
                    predictions.append(pred)
        
        predictions.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return {
            'mandal': mandal_name,
            'total_children': len(predictions),
            'high_risk_count': sum(1 for p in predictions if p['risk_score'] > 50),
            'predictions': predictions[:100]
        }
    
    def predict_district(self, district_name):
        """Predict risk for all children in a district"""
        if not self.data:
            return {'error': 'Data not loaded'}
        
        predictions = []
        for child_id, child in self.data['children'].items():
            if child['registration']['district'] == district_name:
                pred = self.predict_child(child_id)
                if 'error' not in pred:
                    predictions.append(pred)
        
        predictions.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return {
            'district': district_name,
            'total_children': len(predictions),
            'high_risk_count': sum(1 for p in predictions if p['risk_score'] > 50),
            'predictions': predictions[:200]
        }
    
    def explain_prediction(self, child_id):
        """Explain prediction using SHAP values (simplified)"""
        if not self.data or child_id not in self.data['children']:
            return {'error': 'Child not found'}
        
        child = self.data['children'][child_id]
        
        # Simplified explanation
        factors = []
        
        num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
        if num_delays > 0:
            factors.append({
                'factor': 'Developmental Delays',
                'impact': num_delays * 15,
                'description': f'Child has {num_delays} developmental delays'
            })
        
        nutrition_risk = child.get('nutrition', {}).get('nutrition_risk', 'Low')
        if nutrition_risk == 'High':
            factors.append({
                'factor': 'Nutrition Status',
                'impact': 20,
                'description': 'Child has high nutrition risk'
            })
        elif nutrition_risk == 'Medium':
            factors.append({
                'factor': 'Nutrition Status',
                'impact': 10,
                'description': 'Child has medium nutrition risk'
            })
        
        autism_risk = child.get('neuro_behavioral', {}).get('autism_risk', 'Low')
        if autism_risk == 'High':
            factors.append({
                'factor': 'Autism Risk',
                'impact': 15,
                'description': 'High autism risk detected'
            })
        elif autism_risk == 'Moderate':
            factors.append({
                'factor': 'Autism Risk',
                'impact': 8,
                'description': 'Moderate autism risk detected'
            })
        
        return {
            'child_id': child_id,
            'top_factors': sorted(factors, key=lambda x: x['impact'], reverse=True)[:5],
            'recommendations': self._get_recommendations(child)
        }
    
    def _get_recommendations(self, child):
        """Generate recommendations based on child's profile"""
        recommendations = []
        
        num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
        if num_delays >= 3:
            recommendations.append('Immediate referral to DEIC for comprehensive assessment')
        elif num_delays >= 1:
            recommendations.append('Schedule developmental therapy sessions')
        
        nutrition_risk = child.get('nutrition', {}).get('nutrition_risk', 'Low')
        if nutrition_risk == 'High':
            recommendations.append('Nutrition supplementation and counseling required')
        elif nutrition_risk == 'Medium':
            recommendations.append('Monitor nutrition status monthly')
        
        autism_risk = child.get('neuro_behavioral', {}).get('autism_risk', 'Low')
        if autism_risk == 'High':
            recommendations.append('Specialized autism intervention program')
        
        if not recommendations:
            recommendations.append('Continue routine monitoring at AWC level')
        
        return recommendations