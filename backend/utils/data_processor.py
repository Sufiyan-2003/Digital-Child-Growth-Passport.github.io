import pandas as pd
import json
import os
from datetime import datetime

def process_excel_to_json(excel_path, output_path):
    """Convert Excel sheets to structured JSON"""
    print(f"Processing {excel_path}...")
    
    # Read all sheets
    xls = pd.ExcelFile(excel_path)
    
    # Load each sheet
    registration = pd.read_excel(xls, 'Registration')
    dev_risk = pd.read_excel(xls, 'Developmental_Risk')
    neuro = pd.read_excel(xls, 'Neuro_Behavioral')
    nutrition = pd.read_excel(xls, 'Nutrition')
    environment = pd.read_excel(xls, 'Environment_Caregiving')
    dev_assessment = pd.read_excel(xls, 'Developmental_Assessment')
    risk_class = pd.read_excel(xls, 'Risk_Classification')
    behavior = pd.read_excel(xls, 'Behaviour_Indicators')
    baseline_risk = pd.read_excel(xls, 'Baseline_Risk_Output')
    referral = pd.read_excel(xls, 'Referral_Action')
    intervention = pd.read_excel(xls, 'Intervention_FollowUp')
    outcomes = pd.read_excel(xls, 'Outcomes_Impact')
    
    # Create structured data
    children = {}
    districts = set()
    mandals = set()
    awc_codes = set()
    
    # Process each child
    for _, row in registration.iterrows():
        child_id = row['child_id']
        
        # Add to sets
        districts.add(row['district'])
        mandals.add(row['mandal'])
        awc_codes.add(str(row['awc_code']))
        
        # Find matching records in other sheets
        dev_risk_row = dev_risk[dev_risk['child_id'] == child_id]
        neuro_row = neuro[neuro['child_id'] == child_id]
        nutrition_row = nutrition[nutrition['child_id'] == child_id]
        env_row = environment[environment['child_id'] == child_id]
        dev_assessment_row = dev_assessment[dev_assessment['child_id'] == child_id]
        risk_class_row = risk_class[risk_class['child_id'] == child_id]
        behavior_row = behavior[behavior['child_id'] == child_id]
        baseline_row = baseline_risk[baseline_risk['child_id'] == child_id]
        referral_row = referral[referral['child_id'] == child_id]
        intervention_row = intervention[intervention['child_id'] == child_id]
        outcomes_row = outcomes[outcomes['child_id'] == child_id]
        
        # Build child object
        child = {
            'registration': {
                'child_id': child_id,
                'dob': str(row['dob']) if pd.notna(row['dob']) else None,
                'age_months': int(row['age_months']) if pd.notna(row['age_months']) else 0,
                'gender': row['gender'],
                'awc_code': str(row['awc_code']),
                'mandal': row['mandal'],
                'district': row['district'],
                'assessment_cycle': row['assessment_cycle']
            }
        }
        
        # Add developmental risk if exists
        if not dev_risk_row.empty:
            dr = dev_risk_row.iloc[0]
            child['developmental_risk'] = {
                'GM_delay': int(dr['GM_delay']) if pd.notna(dr['GM_delay']) else 0,
                'FM_delay': int(dr['FM_delay']) if pd.notna(dr['FM_delay']) else 0,
                'LC_delay': int(dr['LC_delay']) if pd.notna(dr['LC_delay']) else 0,
                'COG_delay': int(dr['COG_delay']) if pd.notna(dr['COG_delay']) else 0,
                'SE_delay': int(dr['SE_delay']) if pd.notna(dr['SE_delay']) else 0,
                'num_delays': int(dr['num_delays']) if pd.notna(dr['num_delays']) else 0
            }
        
        # Add neuro behavioral if exists
        if not neuro_row.empty:
            nr = neuro_row.iloc[0]
            child['neuro_behavioral'] = {
                'autism_risk': nr['autism_risk'],
                'adhd_risk': nr['adhd_risk'],
                'behavior_risk': nr['behavior_risk']
            }
        
        # Add nutrition if exists
        if not nutrition_row.empty:
            nr = nutrition_row.iloc[0]
            child['nutrition'] = {
                'underweight': int(nr['underweight']) if pd.notna(nr['underweight']) else 0,
                'stunting': int(nr['stunting']) if pd.notna(nr['stunting']) else 0,
                'wasting': int(nr['wasting']) if pd.notna(nr['wasting']) else 0,
                'anemia': int(nr['anemia']) if pd.notna(nr['anemia']) else 0,
                'nutrition_score': int(nr['nutrition_score']) if pd.notna(nr['nutrition_score']) else 0,
                'nutrition_risk': nr['nutrition_risk']
            }
        
        # Add environment if exists
        if not env_row.empty:
            er = env_row.iloc[0]
            child['environment'] = {
                'parent_child_interaction_score': int(er['parent_child_interaction_score']) if pd.notna(er['parent_child_interaction_score']) else 0,
                'parent_mental_health_score': int(er['parent_mental_health_score']) if pd.notna(er['parent_mental_health_score']) else 0,
                'home_stimulation_score': int(er['home_stimulation_score']) if pd.notna(er['home_stimulation_score']) else 0,
                'play_materials': er['play_materials'],
                'caregiver_engagement': er['caregiver_engagement'],
                'language_exposure': er['language_exposure'],
                'safe_water': er['safe_water'],
                'toilet_facility': er['toilet_facility']
            }
        
        # Add developmental assessment if exists
        if not dev_assessment_row.empty:
            da = dev_assessment_row.iloc[0]
            child['developmental_assessment'] = {
                'mode_delivery': da['mode_delivery'],
                'mode_conception': da['mode_conception'],
                'birth_status': da['birth_status'],
                'consanguinity': da['consanguinity'],
                'GM_DQ': float(da['GM_DQ']) if pd.notna(da['GM_DQ']) else 0,
                'FM_DQ': float(da['FM_DQ']) if pd.notna(da['FM_DQ']) else 0,
                'LC_DQ': float(da['LC_DQ']) if pd.notna(da['LC_DQ']) else 0,
                'COG_DQ': float(da['COG_DQ']) if pd.notna(da['COG_DQ']) else 0,
                'SE_DQ': float(da['SE_DQ']) if pd.notna(da['SE_DQ']) else 0,
                'Composite_DQ': float(da['Composite_DQ']) if pd.notna(da['Composite_DQ']) else 0
            }
        
        # Add risk classification if exists
        if not risk_class_row.empty:
            rc = risk_class_row.iloc[0]
            child['risk_classification'] = {
                'developmental_status': rc['developmental_status'],
                'autism_risk': rc['autism_risk'],
                'attention_regulation_risk': rc['attention_regulation_risk'],
                'nutrition_linked_risk': rc['nutrition_linked_risk'] if pd.notna(rc['nutrition_linked_risk']) else ''
            }
        
        # Add behavior indicators if exists
        if not behavior_row.empty:
            br = behavior_row.iloc[0]
            child['behavior'] = {
                'behaviour_concerns': br['behaviour_concerns'] if pd.notna(br['behaviour_concerns']) else '',
                'behaviour_score': int(br['behaviour_score']) if pd.notna(br['behaviour_score']) else 0,
                'behaviour_risk_level': br['behaviour_risk_level']
            }
        
        # Add baseline risk if exists
        if not baseline_row.empty:
            br = baseline_row.iloc[0]
            child['baseline_risk'] = {
                'baseline_score': int(br['baseline_score']) if pd.notna(br['baseline_score']) else 0,
                'baseline_category': br['baseline_category']
            }
        
        # Add referral if exists
        if not referral_row.empty:
            rr = referral_row.iloc[0]
            child['referral'] = {
                'referral_triggered': rr['referral_triggered'],
                'referral_type': rr['referral_type'] if pd.notna(rr['referral_type']) else '',
                'referral_reason': rr['referral_reason'] if pd.notna(rr['referral_reason']) else '',
                'referral_status': rr['referral_status'] if pd.notna(rr['referral_status']) else ''
            }
        
        # Add intervention if exists
        if not intervention_row.empty:
            ir = intervention_row.iloc[0]
            child['intervention'] = {
                'intervention_plan_generated': ir['intervention_plan_generated'],
                'home_activities_assigned': int(ir['home_activities_assigned']) if pd.notna(ir['home_activities_assigned']) else 0,
                'followup_conducted': ir['followup_conducted'],
                'improvement_status': ir['improvement_status']
            }
        
        # Add outcomes if exists
        if not outcomes_row.empty:
            oc = outcomes_row.iloc[0]
            child['outcome'] = {
                'reduction_in_delay_months': int(oc['reduction_in_delay_months']) if pd.notna(oc['reduction_in_delay_months']) else 0,
                'domain_improvement': oc['domain_improvement'],
                'autism_risk_change': oc['autism_risk_change'],
                'exit_high_risk': oc['exit_high_risk']
            }
        
        children[child_id] = child
    
    # Create final data structure
    ecd_data = {
        'generated_at': datetime.now().isoformat(),
        'total_children': len(children),
        'districts': list(districts),
        'mandals': list(mandals),
        'awc_codes': list(awc_codes),
        'children': children
    }
    
    # Save to JSON
    with open(output_path, 'w') as f:
        json.dump(ecd_data, f, indent=2)
    
    print(f"✅ Processed {len(children)} children")
    print(f"✅ Saved to {output_path}")
    print(f"✅ Districts: {len(districts)}, Mandals: {len(mandals)}, AWC Codes: {len(awc_codes)}")
    
    return ecd_data

if __name__ == '__main__':
    excel_path = os.path.join("data", "raw", "ECD Data sets.xlsx")
    output_path = os.path.join("data", "processed", "ecd_data.json")

    if os.path.exists(excel_path):
        process_excel_to_json(excel_path, output_path)
    else:
        print(f"❌ File not found: {excel_path}")
