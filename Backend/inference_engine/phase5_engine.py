"""Hybrid consultation, conservative candidate assessment and trace explanations."""
from copy import deepcopy
from .knowledge_loader import load_knowledge
from .phase4_engine import run_consultation
from .backward_chaining import prove
from .certainty_factor import assess_evidence, proof_assurance

# Explicit Phase 5 engineering policies, not additional CLIPS production rules.
QUESTION_PRIORITY={'existing_sensors':100,'mapping':95,'obstacle_detection':90,'localization_accuracy':85,'transparent_obstacles':80,'floor_condition':75,'lighting':70,'line_contrast':70,'processing_capacity':65,'budget':60}
CHECKS=('requirements','budget','processing','power','mounting','hardware','environment','safety')
PREFERENCES=('affordability','performance','power_efficiency','simplicity')


def evaluate_candidates(forward, evidence=None, weights=None):
    evidence={} if evidence is None else evidence
    weights={k:1 for k in PREFERENCES} if weights is None else weights
    if set(weights)!=set(PREFERENCES) or any(type(v) not in (int,float) or not 0<=v<=100 for v in weights.values()) or not sum(weights.values()):
        raise ValueError('Provide four nonnegative preference weights with positive total')
    ids={c['id'] for c in forward['candidate_configurations']}
    if set(evidence)-ids:
        raise ValueError('Evidence must refer to a generated candidate')
    results=[]
    for c in forward['candidate_configurations']:
        record=evidence.get(c['id'],{})
        if set(record)-{'checks','ratings','certainty'}:
            raise ValueError('Unknown candidate evidence field')
        checks=record.get('checks',{})
        if set(checks)-set(CHECKS):
            raise ValueError('Unknown check')
        states={}; notes={}
        for key in CHECKS:
            item=checks.get(key,{'status':'unknown','note':''})
            state=item['status']; note=item.get('note','')
            if state not in ('passes','fails','unknown') or not isinstance(note,str) or (state!='unknown' and not note.strip()):
                raise ValueError('Every pass/fail requires a supporting note')
            states[key]=state; notes[key]=note
        failed=[k for k,v in states.items() if v=='fails']
        missing=[k for k,v in states.items() if v=='unknown']
        status='blocked' if failed else 'provisional' if missing or forward['requirement_conflicts'] or forward['questions'] else 'feasible_under_reported_checks'
        ratings=record.get('ratings',{})
        if set(ratings)-set(PREFERENCES) or any(type(v) not in (int,float) or not 0<=v<=1 for v in ratings.values()):
            raise ValueError('Preference ratings must lie in [0,1]')
        score=None
        if status=='feasible_under_reported_checks' and all(k in ratings for k,v in weights.items() if v):
            score=sum(weights[k]*ratings.get(k,0) for k in weights)/sum(weights.values())
        results.append({**c,'status':status,'checks':states,'check_notes':notes,'failed_checks':failed,'missing_checks':missing,'preference_score':score,'assurance':assess_evidence(record.get('certainty',[]))})
    feasible=[c for c in results if c['status']=='feasible_under_reported_checks']
    ranked=sorted(feasible,key=lambda c:(-c['preference_score'],c['id'])) if feasible and all(c['preference_score'] is not None for c in feasible) else []
    return {'candidates':results,'ranked':ranked,'primary':ranked[0]['id'] if ranked else None,'alternatives':[c['id'] for c in ranked[1:]],'status':'ranked_reported_feasible' if ranked else 'feasible_unranked' if feasible else 'all_generated_candidates_blocked' if results and all(c['status']=='blocked' for c in results) else 'provisional','note':'Reported checks are not independently verified. Candidate catalogue is not exhaustive. No deployment approval.'}


class Consultation:
    def __init__(self, answers=None, mode='design', assessment=None, knowledge=None):
        self.kb=knowledge or load_knowledge()
        self.mode=mode
        self.answers=deepcopy(answers or {})
        self.assessment=deepcopy(assessment or {})
        self.asked=set(self.answers)
        self.assumptions={}
        self.kb.initial_facts(self.answers,mode,self.assessment)

    def answer(self,key,value):
        updated={**self.answers,key:deepcopy(value)}
        self.kb.initial_facts(updated,self.mode,self.assessment)
        self.answers=updated; self.asked.add(key); self.assumptions.pop(key,None)

    def assume(self,key,value,reason):
        # Only non-critical context, never a verified constraint or requirement.
        if key not in ('area_size',) or not isinstance(reason,str) or not reason.strip() or value=='unknown' or self.answers.get(key,'unknown')!='unknown':
            raise ValueError('Only unknown area_size can be provisionally assumed with a reason')
        self.kb.initial_facts({**self.answers,key:value},self.mode,self.assessment)
        self.assumptions[key]={'value':value,'reason':reason}

    def effective_answers(self):
        return {**self.answers,**{k:v['value'] for k,v in self.assumptions.items()}}

    def prove(self,key,value):
        return prove((key,value),self.effective_answers(),self.mode,self.assessment,self.kb)

    def run(self, evidence=None, weights=None, goal=None, rule_weights=None):
        forward=run_consultation(self.effective_answers(),self.mode,self.assessment,self.kb)
        proof=self.prove(*goal) if goal else None
        needed={q['attribute'] for q in forward['questions']}
        if proof: needed.update(proof['missing'])
        needed={k for k in needed if k in self.kb.questions and k not in self.asked and k not in self.assumptions}
        questions=[{'attribute':k,**self.kb.questions[k],'priority':QUESTION_PRIORITY.get(k,50)} for k in sorted(needed,key=lambda k:(-QUESTION_PRIORITY.get(k,50),k))]
        evaluation=evaluate_candidates(forward,evidence,weights)
        if self.assumptions:
            # Do not report a final ranked result based on assumed context.
            evaluation.update(primary=None,alternatives=[],ranked=[],status='provisional_assumptions')
        return {'forward':forward,'proof':proof,'proof_assurance':proof_assurance(proof,rule_weights) if proof else None,'questions':questions,'next_question':questions[0] if questions else None,'assumptions':deepcopy(self.assumptions),'evaluation':evaluation}

    def what_if(self, changes):
        # Discard installed assessments and candidate evidence on changed requirements.
        answers={**self.answers,**changes}
        answers.pop('hardware_compatibility',None)
        return Consultation(answers,self.mode,knowledge=self.kb).run()


def explain(result, kind, target=None):
    f=result['forward']
    if kind=='why':
        return {'question':next((q for q in result['questions'] if q['attribute']==target),None),'rules':[t for t in f['trace'] if ('question_needed',target) in map(tuple,t['new_facts'])]}
    if kind=='how':
        return {'trace':f['trace'],'proof':result['proof']}
    if kind=='why_not':
        return {'candidate':next((c for c in result['evaluation']['candidates'] if c['id']==target),None),'note':'If absent, candidate was not generated; use backward proof to investigate its rule premises.'}
    raise ValueError('Use why, how or why_not')
