"""Run a local Phase 4 consultation. No API or frontend required."""
import argparse
import json
from inference_engine.knowledge_loader import load_knowledge
from inference_engine.phase4_engine import run_consultation

SCENARIOS = {
    'warehouse': ({'robot_type':'warehouse','navigation_type':'exploration','mapping':'2d','lighting':'low','floor_condition':'smooth','localization':'required','obstacle_detection':'required','transparent_obstacles':'present'}, 'design', None),
    'line': ({'robot_type':'line_follower','navigation_type':'fixed_path','line_contrast':'high','obstacle_detection':'required','operating_speed':'low','budget':'low'}, 'design', None),
    'evaluation': ({'existing_sensors':['wheel_encoder'],'localization':'required','floor_condition':'slippery','hardware_compatibility':'incompatible'}, 'evaluation', {'budget_fit':'fails'}),
    'unknown': ({'navigation_type':'exploration'}, 'design', None),
}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario', choices=[*SCENARIOS,'validate'], nargs='?',default='warehouse')
    p.add_argument('--json',action='store_true',help='Print complete machine-readable result')
    args=p.parse_args()
    kb=load_knowledge()
    if args.scenario=='validate':
        print(f'Knowledge valid: {len(kb.sensors)} sensors, {len(kb.schema["inputs"])} inputs, {len(kb.rules)} active rules, {len(kb.deferred)} deferred rules.')
        return
    result=run_consultation(*SCENARIOS[args.scenario],knowledge=kb)
    if args.json:
        print(json.dumps(result,indent=2))
        return
    print(f'SensorMind Phase 4 | {args.scenario}')
    for step,t in enumerate(result['trace'],1):
        print(f'\nStep {step}: agenda = '+', '.join(f'{a["rule_id"]}(priority={a["priority"]}, salience={a["salience"]})' for a in t['agenda']))
        print(f'  Fired {t["rule_id"]}: {t["explanation"]}')
        print('  New facts:',t['new_facts'])
    print('\nSensor candidates:',result['candidate_sensors'])
    print('Configuration candidates:',[c['id'] for c in result['candidate_configurations']])
    print('Warnings:',result['warnings'])
    print('Questions:',[q['attribute'] for q in result['questions']])
    print('Verification needed:',result['verification_needed'])
    print('Installed configuration blockers:',result['evaluation_blockers'])
    print('Requirement conflicts:',result['requirement_conflicts'])
    print('Status:',result['status'])
    print(result['scope_note'])

if __name__=='__main__':
    main()
