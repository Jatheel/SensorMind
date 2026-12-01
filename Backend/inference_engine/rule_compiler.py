"""Compile the same canonical facts/rules into actual CLIPS constructs."""
import json
from .knowledge_loader import load_knowledge

TEMPLATES = (
    '(deftemplate kb-fact (slot key (type STRING)) (slot value (type STRING)))',
    '(deftemplate rule-fired (slot id (type STRING)))',
)


def specificity(condition):
    """Minimum number of facts needed for one proof; documented tie-breaker."""
    if 'attribute' in condition:
        return 1
    if 'all' in condition:
        return sum(specificity(c) for c in condition['all'])
    return min(specificity(c) for c in condition['any'])


def salience_map(rules):
    # Encode the total ordering in CLIPS salience, within CLIPS's permitted range.
    ordered = sorted(rules, key=lambda r: (r['priority'], specificity(r['when']), -int(r['id'][1:])))
    if len(ordered) > 10000:
        raise ValueError('Too many rules for this salience mapping')
    return {r['id']: i for i,r in enumerate(ordered,1)}


def pattern(key,value):
    return f'(kb-fact (key {json.dumps(key)}) (value {json.dumps(value)}))'


def compile_condition(condition):
    if 'attribute' in condition:
        return pattern(condition['attribute'], condition['value'])
    key = 'all' if 'all' in condition else 'any'
    op = 'and' if key == 'all' else 'or'
    children = ' '.join(compile_condition(c) for c in condition[key])
    return f'({op} {children})'


def compile_rule(rule, salience):
    rid = json.dumps(rule['id'])
    conclusions = '\n    '.join(f'(assert {pattern(f["attribute"],f["value"])})' for f in rule['then'])
    return f'''(defrule {rule['id']}
    (declare (salience {salience}))
    {compile_condition(rule['when'])}
    (not (rule-fired (id {rid})))
    =>
    {conclusions}
    (assert (rule-fired (id {rid}))))'''


def compile_knowledge(knowledge):
    salience = salience_map(knowledge.rules)
    return [*TEMPLATES, *(compile_rule(r,salience[r['id']]) for r in knowledge.rules)]


def matches(condition, facts):
    """Pure condition check, also used to explain the pre-firing evidence."""
    if 'attribute' in condition:
        return (condition['attribute'],condition['value']) in facts
    if 'all' in condition:
        return all(matches(c,facts) for c in condition['all'])
    return any(matches(c,facts) for c in condition['any'])


def matched_evidence(condition, facts):
    if not matches(condition,facts):
        return set()
    if 'attribute' in condition:
        return {(condition['attribute'],condition['value'])}
    children = condition.get('all',condition.get('any',[]))
    return set().union(*(matched_evidence(c,facts) for c in children))


if __name__ == '__main__':
    print('\n\n'.join(compile_knowledge(load_knowledge())))
