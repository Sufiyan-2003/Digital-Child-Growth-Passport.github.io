def calculate_risk_score(child):
    """Calculate comprehensive risk score for a child"""
    score = 0
    
    # Developmental delays (5 points each)
    dev_risk = child.get('developmental_risk', {})
    num_delays = dev_risk.get('num_delays', 0)
    score += num_delays * 5
    
    # Nutrition risk
    nutrition = child.get('nutrition', {})
    nutrition_risk = nutrition.get('nutrition_risk', 'Low')
    if nutrition_risk == 'High':
        score += 15
    elif nutrition_risk == 'Medium':
        score += 8
    
    # Autism risk
    neuro = child.get('neuro_behavioral', {})
    autism_risk = neuro.get('autism_risk', 'Low')
    if autism_risk == 'High':
        score += 15
    elif autism_risk == 'Moderate':
        score += 8
    
    # ADHD risk
    adhd_risk = neuro.get('adhd_risk', 'Low')
    if adhd_risk == 'High':
        score += 8
    elif adhd_risk == 'Moderate':
        score += 4
    
    # Behavioral risk
    behavior_risk = neuro.get('behavior_risk', 'Low')
    if behavior_risk == 'High':
        score += 7
    
    # Environment factors
    env = child.get('environment', {})
    if env.get('play_materials') == 'No':
        score += 3
    if env.get('caregiver_engagement') == 'Low':
        score += 5
    if env.get('language_exposure') == 'Inadequate':
        score += 3
    if env.get('safe_water') == 'No':
        score += 5
    if env.get('toilet_facility') == 'No':
        score += 5
    
    return min(score, 100)  # Cap at 100

def get_risk_category(score):
    """Convert numeric score to risk category"""
    if score < 15:
        return 'Low'
    elif score < 30:
        return 'Medium'
    elif score < 50:
        return 'High'
    else:
        return 'Critical'

def calculate_improvement_probability(child):
    """Calculate probability of improvement"""
    factors = []
    
    # Current status
    if child.get('intervention', {}).get('improvement_status') == 'Improved':
        return 0.85
    elif child.get('intervention', {}).get('improvement_status') == 'Worsened':
        return 0.25
    
    # Based on risk factors
    num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
    if num_delays <= 1:
        factors.append(0.8)
    elif num_delays <= 3:
        factors.append(0.6)
    else:
        factors.append(0.4)
    
    # Based on intervention
    if child.get('intervention', {}).get('intervention_plan_generated') == 'Yes':
        factors.append(0.7)
    else:
        factors.append(0.5)
    
    # Based on follow-up
    if child.get('intervention', {}).get('followup_conducted') == 'Yes':
        factors.append(0.75)
    else:
        factors.append(0.45)
    
    # Average the factors
    return round(sum(factors) / len(factors), 2)

def get_priority_level(child):
    """Determine priority level for intervention"""
    score = calculate_risk_score(child)
    
    if score >= 50:
        return 'Immediate'
    elif score >= 30:
        return 'Urgent'
    elif score >= 15:
        return 'Soon'
    else:
        return 'Routine'

def generate_recommendations(child):
    """Generate personalized recommendations"""
    recommendations = []
    
    num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
    if num_delays >= 3:
        recommendations.append("🔴 **Critical**: Immediate referral to DEIC for comprehensive assessment")
    elif num_delays >= 1:
        recommendations.append("🟡 **High Priority**: Schedule developmental therapy sessions at nearest PHC")
    
    nutrition = child.get('nutrition', {})
    if nutrition.get('underweight'):
        recommendations.append("🍎 **Nutrition**: Enroll in supplementary nutrition program")
    if nutrition.get('stunting'):
        recommendations.append("📏 **Growth**: Regular height monitoring and growth chart tracking")
    if nutrition.get('anemia'):
        recommendations.append("💊 **Health**: Iron supplementation and dietary counseling")
    
    env = child.get('environment', {})
    if env.get('play_materials') == 'No':
        recommendations.append("🧸 **Stimulation**: Provide low-cost play materials from AWC")
    if env.get('caregiver_engagement') == 'Low':
        recommendations.append("👪 **Parenting**: Enroll in parent-child interaction program")
    if env.get('safe_water') == 'No':
        recommendations.append("💧 **WASH**: Ensure access to safe drinking water")
    
    neuro = child.get('neuro_behavioral', {})
    if neuro.get('autism_risk') == 'High':
        recommendations.append("🧩 **Neurodevelopmental**: Specialized autism intervention program")
    
    if not recommendations:
        recommendations.append("✅ **On Track**: Continue routine monitoring at AWC level")
    
    return recommendations