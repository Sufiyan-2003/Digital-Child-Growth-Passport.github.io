import json
import pandas as pd
from datetime import datetime

# Load data once
with open('data/processed/ecd_data.json', 'r') as f:
    ECD_DATA = json.load(f)

def aggregate_state():
    """State-level aggregation"""
    children = ECD_DATA['children']
    total_children = len(children)
    
    # Count high-risk children
    high_risk = sum(1 for c in children.values() 
                   if c.get('baseline_risk', {}).get('baseline_category') in ['High', 'Critical'])
    
    # District-wise data
    district_data = {}
    for child_id, child in children.items():
        district = child['registration']['district']
        if district not in district_data:
            district_data[district] = {'total': 0, 'high_risk': 0, 'improved': 0}
        district_data[district]['total'] += 1
        if child.get('baseline_risk', {}).get('baseline_category') in ['High', 'Critical']:
            district_data[district]['high_risk'] += 1
        if child.get('outcome', {}).get('exit_high_risk') == 'Yes':
            district_data[district]['improved'] += 1
    
    # Follow-up compliance
    followup_completed = sum(1 for c in children.values()
                            if c.get('intervention', {}).get('followup_conducted') == 'Yes')
    followup_compliance = (followup_completed / total_children * 100) if total_children > 0 else 0
    
    # Exit from high-risk
    exited_high_risk = sum(1 for c in children.values()
                          if c.get('outcome', {}).get('exit_high_risk') == 'Yes')
    exit_rate = (exited_high_risk / high_risk * 100) if high_risk > 0 else 0
    
    # Intervention effectiveness
    improved = sum(1 for c in children.values()
                  if c.get('intervention', {}).get('improvement_status') == 'Improved')
    intervention_success = (improved / total_children * 100) if total_children > 0 else 0
    
    # Delay severity breakdown
    delay_severity = {'0': 0, '1': 0, '2': 0, '3': 0, '4': 0, '5+': 0}
    for child in children.values():
        num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
        if num_delays >= 5:
            delay_severity['5+'] += 1
        else:
            delay_severity[str(num_delays)] += 1
    
    # Referral status
    referral_status = {'Pending': 0, 'Completed': 0, 'Under Treatment': 0}
    for child in children.values():
        status = child.get('referral', {}).get('referral_status', '')
        if status in referral_status:
            referral_status[status] += 1
    
    # Domain improvement
    domain_improvement = {
        'GM': sum(1 for c in children.values() if c.get('outcome', {}).get('domain_improvement') == 'Yes'),
        'FM': sum(1 for c in children.values() if c.get('outcome', {}).get('domain_improvement') == 'Yes'),
        'LC': sum(1 for c in children.values() if c.get('outcome', {}).get('domain_improvement') == 'Yes'),
        'COG': sum(1 for c in children.values() if c.get('outcome', {}).get('domain_improvement') == 'Yes'),
        'SE': sum(1 for c in children.values() if c.get('outcome', {}).get('domain_improvement') == 'Yes')
    }
    
    return {
        'total_children': total_children,
        'high_risk_children': high_risk,
        'high_risk_percentage': (high_risk / total_children * 100) if total_children > 0 else 0,
        'districts': len(ECD_DATA['districts']),
        'mandals': len(ECD_DATA['mandals']),
        'awc_centers': len(ECD_DATA['awc_codes']),
        'district_data': district_data,
        'followup_compliance': round(followup_compliance, 1),
        'exit_rate': round(exit_rate, 1),
        'intervention_success': round(intervention_success, 1),
        'delay_severity': delay_severity,
        'referral_status': referral_status,
        'domain_improvement': domain_improvement
    }

def aggregate_district(district_name):
    """District-level aggregation"""
    children = {cid: c for cid, c in ECD_DATA['children'].items() 
                if c['registration']['district'] == district_name}
    
    total_children = len(children)
    
    # Mandal-wise data
    mandal_data = {}
    for child_id, child in children.items():
        mandal = child['registration']['mandal']
        if mandal not in mandal_data:
            mandal_data[mandal] = {'total': 0, 'high_risk': 0, 'awc_count': set()}
        mandal_data[mandal]['total'] += 1
        mandal_data[mandal]['awc_count'].add(child['registration']['awc_code'])
        if child.get('baseline_risk', {}).get('baseline_category') in ['High', 'Critical']:
            mandal_data[mandal]['high_risk'] += 1
    
    # Convert sets to counts
    for mandal in mandal_data:
        mandal_data[mandal]['awc_count'] = len(mandal_data[mandal]['awc_count'])
    
    # Delay severity
    delay_severity = {'0': 0, '1': 0, '2': 0, '3': 0, '4': 0, '5+': 0}
    for child in children.values():
        num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
        if num_delays >= 5:
            delay_severity['5+'] += 1
        else:
            delay_severity[str(num_delays)] += 1
    
    # Referral status
    referral_status = {'Pending': 0, 'Completed': 0, 'Under Treatment': 0}
    for child in children.values():
        status = child.get('referral', {}).get('referral_status', '')
        if status in referral_status:
            referral_status[status] += 1
    
    # Follow-up compliance
    followup_completed = sum(1 for c in children.values()
                            if c.get('intervention', {}).get('followup_conducted') == 'Yes')
    followup_compliance = (followup_completed / total_children * 100) if total_children > 0 else 0
    
    # Top high-risk children
    high_risk_children = []
    for child_id, child in children.items():
        if child.get('baseline_risk', {}).get('baseline_category') in ['High', 'Critical']:
            high_risk_children.append({
                'child_id': child_id,
                'awc_code': child['registration']['awc_code'],
                'mandal': child['registration']['mandal'],
                'age': child['registration']['age_months'],
                'gender': child['registration']['gender'],
                'num_delays': child.get('developmental_risk', {}).get('num_delays', 0),
                'risk_category': child.get('baseline_risk', {}).get('baseline_category', 'Unknown')
            })
    
    return {
        'district': district_name,
        'total_children': total_children,
        'mandals': len(mandal_data),
        'awc_centers': sum(m['awc_count'] for m in mandal_data.values()),
        'mandal_data': mandal_data,
        'delay_severity': delay_severity,
        'referral_status': referral_status,
        'followup_compliance': round(followup_compliance, 1),
        'high_risk_children': sorted(high_risk_children, 
                                    key=lambda x: x['num_delays'], reverse=True)[:20]
    }

def aggregate_mandal(mandal_name):
    """Mandal-level aggregation"""
    children = {cid: c for cid, c in ECD_DATA['children'].items() 
                if c['registration']['mandal'] == mandal_name}
    
    total_children = len(children)
    
    # AWC-wise data
    awc_data = {}
    for child_id, child in children.items():
        awc = child['registration']['awc_code']
        if awc not in awc_data:
            awc_data[awc] = {'total': 0, 'high_risk': 0, 'improved': 0}
        awc_data[awc]['total'] += 1
        if child.get('baseline_risk', {}).get('baseline_category') in ['High', 'Critical']:
            awc_data[awc]['high_risk'] += 1
        if child.get('intervention', {}).get('improvement_status') == 'Improved':
            awc_data[awc]['improved'] += 1
    
    # Calculate AWC performance scores
    for awc in awc_data:
        if awc_data[awc]['total'] > 0:
            improvement_rate = (awc_data[awc]['improved'] / awc_data[awc]['total'] * 100)
            awc_data[awc]['performance_score'] = round(100 - (awc_data[awc]['high_risk'] / awc_data[awc]['total'] * 50) + improvement_rate * 0.5, 1)
    
    # Delay severity
    delay_severity = {'0': 0, '1': 0, '2': 0, '3': 0, '4': 0, '5+': 0}
    for child in children.values():
        num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
        if num_delays >= 5:
            delay_severity['5+'] += 1
        else:
            delay_severity[str(num_delays)] += 1
    
    # Follow-up compliance
    followup_completed = sum(1 for c in children.values()
                            if c.get('intervention', {}).get('followup_conducted') == 'Yes')
    followup_compliance = (followup_completed / total_children * 100) if total_children > 0 else 0
    
    # Children missing follow-up
    missing_followup = sum(1 for c in children.values()
                          if c.get('intervention', {}).get('followup_conducted') == 'No' 
                          and c.get('intervention', {}).get('intervention_plan_generated') == 'Yes')
    
    # Top high-risk children
    high_risk_children = []
    for child_id, child in children.items():
        if child.get('baseline_risk', {}).get('baseline_category') in ['High', 'Critical']:
            high_risk_children.append({
                'child_id': child_id,
                'awc_code': child['registration']['awc_code'],
                'age': child['registration']['age_months'],
                'gender': child['registration']['gender'],
                'num_delays': child.get('developmental_risk', {}).get('num_delays', 0),
                'risk_score': child.get('baseline_risk', {}).get('baseline_score', 0)
            })
    
    return {
        'mandal': mandal_name,
        'total_children': total_children,
        'awc_count': len(awc_data),
        'awc_data': awc_data,
        'delay_severity': delay_severity,
        'followup_compliance': round(followup_compliance, 1),
        'missing_followup': missing_followup,
        'high_risk_children': sorted(high_risk_children, 
                                    key=lambda x: x['risk_score'], reverse=True)[:15]
    }

def aggregate_awc(awc_code):
    """AWC-level aggregation"""
    children = {cid: c for cid, c in ECD_DATA['children'].items() 
                if c['registration']['awc_code'] == awc_code}
    
    total_children = len(children)
    
    # Children list with details
    children_list = []
    for child_id, child in children.items():
        children_list.append({
            'child_id': child_id,
            'age': child['registration']['age_months'],
            'gender': child['registration']['gender'],
            'risk_category': child.get('baseline_risk', {}).get('baseline_category', 'Low'),
            'num_delays': child.get('developmental_risk', {}).get('num_delays', 0),
            'referral_status': child.get('referral', {}).get('referral_status', 'None'),
            'improvement': child.get('intervention', {}).get('improvement_status', 'Unknown'),
            'followup_done': child.get('intervention', {}).get('followup_conducted', 'No')
        })
    
    # Delay severity
    delay_severity = {'0': 0, '1': 0, '2': 0, '3': 0, '4': 0, '5+': 0}
    for child in children.values():
        num_delays = child.get('developmental_risk', {}).get('num_delays', 0)
        if num_delays >= 5:
            delay_severity['5+'] += 1
        else:
            delay_severity[str(num_delays)] += 1
    
    # Referral pending
    referral_pending = sum(1 for c in children.values()
                          if c.get('referral', {}).get('referral_status') == 'Pending')
    
    # Follow-up compliance
    followup_completed = sum(1 for c in children.values()
                            if c.get('intervention', {}).get('followup_conducted') == 'Yes')
    followup_compliance = (followup_completed / total_children * 100) if total_children > 0 else 0
    
    # Intervention effectiveness
    improved = sum(1 for c in children.values()
                  if c.get('intervention', {}).get('improvement_status') == 'Improved')
    intervention_success = (improved / total_children * 100) if total_children > 0 else 0
    
    return {
        'awc_code': awc_code,
        'total_children': total_children,
        'children': children_list,
        'delay_severity': delay_severity,
        'referral_pending': referral_pending,
        'followup_compliance': round(followup_compliance, 1),
        'intervention_success': round(intervention_success, 1)
    }

def get_child_details(child_id):
    """Get detailed information for a specific child"""
    if child_id not in ECD_DATA['children']:
        return {'error': 'Child not found'}
    
    child = ECD_DATA['children'][child_id]
    
    # Calculate domain scores for radar chart
    domain_scores = child.get('developmental_assessment', {})
    domain_dq = {
        'GM': domain_scores.get('GM_DQ', 0),
        'FM': domain_scores.get('FM_DQ', 0),
        'LC': domain_scores.get('LC_DQ', 0),
        'COG': domain_scores.get('COG_DQ', 0),
        'SE': domain_scores.get('SE_DQ', 0)
    }
    
    # Timeline data
    timeline = []
    if child.get('intervention', {}).get('followup_conducted') == 'Yes':
        timeline.append({
            'date': 'Baseline',
            'status': 'Initial Assessment',
            'risk': child.get('baseline_risk', {}).get('baseline_category', 'Unknown')
        })
        timeline.append({
            'date': 'Follow-up',
            'status': child.get('intervention', {}).get('improvement_status', 'Unknown'),
            'risk': child.get('outcome', {}).get('autism_risk_change', 'Unknown')
        })
    
    return {
        'child_info': child['registration'],
        'risk_category': child.get('baseline_risk', {}).get('baseline_category', 'Low'),
        'risk_score': child.get('baseline_risk', {}).get('baseline_score', 0),
        'domain_dq': domain_dq,
        'num_delays': child.get('developmental_risk', {}).get('num_delays', 0),
        'delay_details': {
            'GM': child.get('developmental_risk', {}).get('GM_delay', 0),
            'FM': child.get('developmental_risk', {}).get('FM_delay', 0),
            'LC': child.get('developmental_risk', {}).get('LC_delay', 0),
            'COG': child.get('developmental_risk', {}).get('COG_delay', 0),
            'SE': child.get('developmental_risk', {}).get('SE_delay', 0)
        },
        'nutrition_risk': child.get('nutrition', {}).get('nutrition_risk', 'Low'),
        'nutrition_details': {
            'underweight': child.get('nutrition', {}).get('underweight', 0),
            'stunting': child.get('nutrition', {}).get('stunting', 0),
            'wasting': child.get('nutrition', {}).get('wasting', 0),
            'anemia': child.get('nutrition', {}).get('anemia', 0)
        },
        'neuro_behavioral': child.get('neuro_behavioral', {}),
        'environment': child.get('environment', {}),
        'referral': child.get('referral', {}),
        'intervention': child.get('intervention', {}),
        'outcome': child.get('outcome', {}),
        'timeline': timeline
    }

def export_to_csv(level, identifier):
    """Export data to CSV format"""
    if level == 'state':
        data = aggregate_state()
        # Convert to list of dicts for CSV
        rows = []
        for district, stats in data['district_data'].items():
            rows.append({
                'District': district,
                'Total Children': stats['total'],
                'High Risk': stats['high_risk'],
                'Improved': stats.get('improved', 0),
                'Risk %': round(stats['high_risk'] / stats['total'] * 100, 1) if stats['total'] > 0 else 0
            })
        return rows
    
    elif level == 'district':
        data = aggregate_district(identifier)
        return data.get('high_risk_children', [])
    
    elif level == 'awc':
        data = aggregate_awc(identifier)
        return data.get('children', [])
    
    return []