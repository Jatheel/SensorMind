"""Phase 5 console demonstrations."""
import argparse,json
from phase4_demo import SCENARIOS
from inference_engine.phase5_engine import Consultation, explain, CHECKS, PREFERENCES
from inference_engine.certainty_factor import propagate, assess_evidence


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scenario',choices=[*SCENARIOS,'certainty','ranking','interactive'])
    p.add_argument('--json',action='store_true')
    args=p.parse_args()
    if args.scenario=='certainty':
        a=propagate([.9,1],.85)
        print(json.dumps({'propagated':a,'combined':assess_evidence([{'group':'A','cf':a},{'group':'B','cf':.5}])},indent=2));return
    if args.scenario=='interactive':
        session=Consultation({'navigation_type':'exploration'})
        while True:
            result=session.run(goal=('candidate_configuration','lidar_odometry'))
            q=result['next_question']
            if not q: break
            print(q['text'], q['options']);print('Why:',q['why'])
            value=input('Answer (or quit): ').strip()
            if value=='quit':break
            try:session.answer(q['attribute'],value)
            except ValueError as e:print(e)
        print(json.dumps(result['evaluation'],indent=2));return
    scenario='line' if args.scenario=='ranking' else args.scenario
    answers,mode,assessment=SCENARIOS[scenario]
    session=Consultation(answers,mode,assessment)
    goal=('candidate_configuration','line_proximity' if scenario=='line' else 'lidar_odometry')
    evidence=None
    if args.scenario=='ranking':
        # Synthetic reports ONLY: demonstrate the ranking mechanism, not an engineering approval.
        evidence={'line_proximity':{'checks':{k:{'status':'passes','note':'Synthetic classroom test only'} for k in CHECKS},'ratings':dict.fromkeys(PREFERENCES,.8)}}
        for cid in ('line_basic','basic_proximity'):
            evidence[cid]={'checks':{'requirements':{'status':'fails','note':'Synthetic case requires both line and proximity sensing'}}}
    result=session.run(evidence=evidence,goal=goal)
    if args.json:print(json.dumps(result,indent=2));return
    print('Goal:',goal,'=>',result['proof']['status'])
    print('Missing goal evidence:',result['proof']['missing'])
    print('Questions:',[q['attribute'] for q in result['questions']])
    print('Next question:',result['next_question']['text'] if result['next_question'] else 'None')
    print('Installed blockers:',result['forward']['evaluation_blockers'])
    for c in result['evaluation']['candidates']:print(c['id'],c['status'],c['preference_score'],c['assurance'])
    print('Primary:',result['evaluation']['primary'])
    print('Status:',result['evaluation']['status'])
    print(result['evaluation']['note'])

if __name__=='__main__':main()
