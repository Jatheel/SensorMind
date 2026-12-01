import pytest
from inference_engine.backward_chaining import prove
from inference_engine.certainty_factor import propagate, combine, assess_evidence
from inference_engine.phase5_engine import Consultation, evaluate_candidates, CHECKS, PREFERENCES
from phase4_demo import SCENARIOS


def test_backward_warehouse():
    assert prove(('candidate_configuration','lidar_odometry'),SCENARIOS['warehouse'][0])['status']=='true'


def test_backward_unknown():
    p=prove(('candidate_configuration','lidar_odometry'),{'navigation_type':'exploration'})
    assert p['status']=='unknown' and 'mapping' in p['missing']


def test_false_input():
    assert prove(('lighting','low'),{'lighting':'normal'})['status']=='false'


def test_unknown_not_false():
    assert prove(('lighting','low'),{})['status']=='unknown'


def test_invalid_goal():
    with pytest.raises(ValueError):prove(('nonsense','x'),{})


def test_cf_propagation():
    assert propagate([.9,1],.85)==pytest.approx(.765)
    assert propagate([.9,.2],.8,'or')==pytest.approx(.72)
    assert propagate([-.5,1],.8)==0


@pytest.mark.parametrize('a,b,expected',[(.7,.5,.85),(-.7,-.5,-.85),(.7,-.5,.4),(1,-1,None)])
def test_cf_combine(a,b,expected):
    assert combine(a,b)==pytest.approx(expected) if expected is not None else combine(a,b) is None


def test_cf_duplicate():
    with pytest.raises(ValueError):assess_evidence([{'group':'x','cf':.5},{'group':'x','cf':.4}])


def test_cf_unassessed():
    assert assess_evidence([])['cf'] is None


def test_cf_invalid():
    with pytest.raises(ValueError):propagate([float('nan')],.5)


def sample():
    return {'candidate_configurations':[{'id':'a','sensors':['imu']},{'id':'b','sensors':['wheel_encoder']}],'requirement_conflicts':[],'questions':[]}


def report(rating):
    return {'checks':{k:{'status':'passes','note':'Synthetic test report'} for k in CHECKS},'ratings':dict.fromkeys(PREFERENCES,rating)}


def test_no_evidence():
    e=evaluate_candidates(sample());assert e['primary'] is None and all(c['status']=='provisional' for c in e['candidates'])


def test_ranking():
    e=evaluate_candidates(sample(),{'a':report(.8),'b':report(.9)})
    assert e['primary']=='b' and e['alternatives']==['a']


def test_blocker_overrides_score():
    a=report(1);a['checks']['budget']={'status':'fails','note':'Synthetic budget fail'}
    e=evaluate_candidates(sample(),{'a':a,'b':report(.5)})
    assert e['primary']=='b' and e['candidates'][0]['status']=='blocked'


def test_unrated_not_ranked():
    a=report(.8);a.pop('ratings')
    assert evaluate_candidates(sample(),{'a':a,'b':report(.9)})['primary'] is None


def test_conflict_prevents_ranking():
    f=sample();f['requirement_conflicts']=['conflict']
    assert evaluate_candidates(f,{'a':report(.8),'b':report(.9)})['primary'] is None


def test_unknown_question_prevents_ranking():
    f=sample();f['questions']=[{'attribute':'budget'}]
    assert evaluate_candidates(f,{'a':report(.8)})['primary'] is None


def test_invalid_assessment():
    with pytest.raises(ValueError):evaluate_candidates(sample(),{'a':{'checks':{'budget':{'status':'passes'}}}})


def test_assumption():
    s=Consultation();s.assume('area_size','small','Temporary context');assert s.effective_answers()['area_size']=='small'
    s.answer('area_size','large');assert not s.assumptions
    with pytest.raises(ValueError):s.assume('budget','low','No evidence')


def test_answer_invalid_atomic():
    s=Consultation();
    with pytest.raises(ValueError):s.answer('lighting','wrong')
    assert not s.answers


def test_native_hybrid():
    pytest.importorskip('clips')
    s=Consultation(SCENARIOS['warehouse'][0]);r=s.run(goal=('candidate_configuration','lidar_odometry'))
    assert r['proof']['status']=='true' and r['evaluation']['primary'] is None
    assert r['next_question']['attribute']=='localization_accuracy'


def test_native_unknown_not_repeated():
    pytest.importorskip('clips')
    s=Consultation({'navigation_type':'exploration'});r=s.run();q=r['next_question']['attribute'];s.answer(q,'unknown')
    assert q not in [q['attribute'] for q in s.run()['questions']]


def test_native_what_if():
    pytest.importorskip('clips')
    s=Consultation({'navigation_type':'exploration','mapping':'2d'});r=s.what_if({'mapping':'none'})
    assert r['forward']['requirement_conflicts'] and s.answers['mapping']=='2d'


def test_proof_assurance():
    from inference_engine.certainty_factor import proof_assurance
    p=prove(('risk','passive_vision'),{'lighting':'low'})
    assert proof_assurance(p)['cf'] is None
    assert proof_assurance(p,{'R009':.85})['cf']==pytest.approx(.85)


def test_cf_total_contradiction():
    assert assess_evidence([{'group':'a','cf':1},{'group':'b','cf':-1}])['status']=='contradiction'
