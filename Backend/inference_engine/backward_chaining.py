"""Goal-directed proof over the same ground production rules used by CLIPS."""
from .knowledge_loader import load_knowledge


def prove(goal, answers, mode='design', assessment=None, knowledge=None):
    kb = knowledge or load_knowledge()
    facts = kb.static_facts | kb.initial_facts(answers, mode, assessment)
    index = {}
    for rule in kb.rules:
        for f in rule['then']:
            index.setdefault((f['attribute'], f['value']), []).append(rule)
    valid = set(kb.static_facts)
    for group in ('inputs','assessment'):
        valid.update((k,v) for k,s in kb.schema[group].items() if s['type']=='enum' for v in s['values'])
    for group in ('system','derived'):
        valid.update((k,v) for k,vs in kb.schema[group].items() for v in vs)
    goal = tuple(goal)
    if goal not in valid:
        raise ValueError('Unknown goal')

    def combine(kind, children):
        statuses = [c['status'] for c in children]
        if kind == 'all':
            status = 'false' if 'false' in statuses else 'true' if all(s=='true' for s in statuses) else 'unknown'
        else:
            status = 'true' if 'true' in statuses else 'false' if all(s=='false' for s in statuses) else 'unknown'
        missing = sorted({q for c in children if c['status']=='unknown' for q in c.get('missing',[])}) if status=='unknown' else []
        return {'kind':kind,'status':status,'children':children,'missing':missing}

    def condition(node, path):
        if 'attribute' in node:
            return visit((node['attribute'],node['value']),path)
        kind = 'all' if 'all' in node else 'any'
        return combine(kind,[condition(c,path) for c in node[kind]])

    def visit(pair,path):
        key,value = pair
        out = {'goal':list(pair),'missing':[]}
        if pair in facts:
            return dict(out,status='true',kind='fact')
        if pair in path:
            return dict(out,status='unknown',kind='cycle')
        if pair in index:
            branches = []
            for rule in index[pair]:
                branch = condition(rule['when'],path | {pair})
                branches.append(dict(branch,rule_id=rule['id'],explanation=rule['explanation']))
            result = combine('any',branches)
            # Failed derivation is not a proof of the negation of a derived proposition.
            if result['status']=='false':
                result['status']='unknown'
            return {**out,**result}
        known = {v for k,v in facts if k==key}
        if key in kb.schema['inputs'] or key in kb.schema['assessment']:
            if 'unknown' in known or not known:
                return dict(out,status='unknown',kind='missing',missing=[key] if key in kb.questions else [])
            return dict(out,status='false',kind='contradicted')
        if key in ('existing_sensor','existing_only') and ('existing_configuration_known','no') in facts:
            return dict(out,status='unknown',kind='missing',missing=['existing_sensors'])
        return dict(out,status='false',kind='absent_ground_fact')
    return visit(goal,set())
