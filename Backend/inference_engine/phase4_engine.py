"""Real CLIPS forward chaining prototype with an observable agenda."""
from .knowledge_loader import load_knowledge
from .rule_compiler import compile_knowledge, matched_evidence, specificity


def read_facts(env):
    return {(str(f['key']), str(f['value'])) for f in env.facts() if f.template.name == 'kb-fact'}


def fired_ids(env):
    return {str(f['id']) for f in env.facts() if f.template.name == 'rule-fired'}


def run_consultation(answers, mode='design', assessment=None, knowledge=None):
    import clips  # Phase 4 requires the actual CLIPS runtime, not a Python fallback.
    kb = knowledge if knowledge is not None else load_knowledge()
    initial = kb.initial_facts(answers,mode,assessment)
    env = clips.Environment()
    env.fact_duplication = False
    for construct in compile_knowledge(kb):
        env.build(construct)
    env.reset()
    template = env.find_template('kb-fact')
    for key,value in sorted(kb.static_facts | initial):
        template.assert_fact(key=key,value=value)
    rules = kb.rule_index
    trace = []
    while True:
        # Copy activation metadata before firing; native activations may then become invalid.
        agenda = [{'rule_id': a.name,'salience': a.salience,'priority': rules[a.name]['priority'], 'specificity': specificity(rules[a.name]['when'])} for a in env.activations()]
        if not agenda:
            break
        selected = rules[agenda[0]['rule_id']]
        before = read_facts(env)
        fired_before = fired_ids(env)
        if env.run(1) != 1:
            raise RuntimeError('Expected exactly one rule activation to fire')
        after = read_facts(env)
        if fired_ids(env) - fired_before != {selected['id']}:
            raise RuntimeError('CLIPS trace marker disagrees with selected agenda activation')
        trace.append({'rule_id':selected['id'], 'agenda':agenda, 'matching_evidence':sorted(matched_evidence(selected['when'],before)), 'new_facts':sorted(after-before), 'explanation':selected['explanation'], 'source_ids':selected['source_ids'], 'certainty_factor':selected['certainty_factor']})
        if len(trace)>len(kb.rules):
            raise RuntimeError('One-fire-per-rule invariant violated')
    derived = read_facts(env) - kb.static_facts - initial
    def values(key):
        return sorted(v for k,v in derived if k==key)
    return {'mode':mode, 'initial_facts':sorted(initial),'derived_facts':sorted(derived), 'candidate_sensors':values('candidate_sensor'), 'candidate_configurations':[{'id':cid,**kb.configurations[cid]} for cid in values('candidate_configuration')], 'warnings':values('warning'), 'questions':[{'attribute':q,**kb.questions[q]} for q in values('question_needed')], 'verification_needed':values('verification_needed'),'requirement_conflicts':values('requirement_conflict'), 'evaluation_blockers':values('evaluation_blocker'), 'trace':trace, 'status':'blocked_installed_configuration' if values('evaluation_blocker') else 'provisional', 'scope_note':'Category-level advisory candidates only. No verified feasibility, calibrated assurance, final ranking or deployment approval. Blockers refer to installed configuration only.'}
