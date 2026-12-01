"""MYCIN-style arithmetic. No fabricated engineering weights."""
import math


def checked(value):
    if type(value) not in (int,float) or not math.isfinite(value) or not -1 <= value <= 1:
        raise ValueError('CF must be finite and within [-1, 1]')
    return float(value)


def propagate(premises, rule_cf, operator='and'):
    values = [checked(v) for v in premises]
    weight = checked(rule_cf)
    if not values or operator not in ('and','or'):
        raise ValueError('Nonempty premises and AND/OR required')
    support = min(values) if operator=='and' else max(values)
    return max(0.0,support)*weight


def combine(a,b):
    a,b = checked(a),checked(b)
    if a>=0 and b>=0:
        return a+b*(1-a)
    if a<=0 and b<=0:
        return a+b*(1+a)
    divisor = 1-min(abs(a),abs(b))
    if divisor==0:
        return None  # total contradiction
    return (a+b)/divisor


def assess_evidence(contributions):
    """Each item must identify its independent evidence group. Reject duplicates."""
    groups=set(); result=0.0; values=[]
    for item in contributions:
        group=item['group']
        if not isinstance(group,str) or not group.strip() or group in groups:
            raise ValueError('Distinct nonempty evidence groups required')
        groups.add(group)
        values.append(checked(item['cf']))
    if not values:
        return {'status':'unassessed','cf':None}
    if 1.0 in values and -1.0 in values:
        return {'status':'contradiction','cf':None}
    for value in values:
        result=combine(result,value)
    return {'status':'illustrative','cf':result,'note':'User-supplied independent evidence; not a calibrated probability.'}


def proof_assurance(proof, rule_weights=None):
    """Propagate explicit weights through a successful backward proof.

    Known facts have unit logical support, not measured sensor reliability.
    Alternative proofs use strongest available support to avoid double counting.
    Missing weights produce unassessed paths; negative weights are handled
    separately by assess_evidence rather than as positive proof support.
    """
    weights={} if rule_weights is None else rule_weights
    for value in weights.values():
        if checked(value)<0:raise ValueError('Proof support weights must be nonnegative')
    def visit(node):
        if node['status']!='true':return None
        if node['kind']=='fact':value=1.0
        else:
            children=[visit(c) for c in node.get('children',[])]
            if node['kind']=='all':value=min(children) if children and all(c is not None for c in children) else None
            else:value=max((c for c in children if c is not None),default=None)
        if 'rule_id' in node:
            weight=weights.get(node['rule_id'])
            return None if value is None or weight is None else value*weight
        return value
    value=visit(proof)
    return {'cf':value,'status':'illustrative' if value is not None else 'unassessed','note':'Explicit hypothetical rule weights; strongest supported path, not calibrated assurance.'}
