"""Integration tests: require clipspy and execute the real CLIPS engine."""
import pytest
from inference_engine.knowledge_loader import load_knowledge
from inference_engine.phase4_engine import run_consultation
from inference_engine.rule_compiler import compile_knowledge
from phase4_demo import SCENARIOS


def test_actual_clips_compilation():
    import clips
    kb=load_knowledge(); env=clips.Environment()
    for construct in compile_knowledge(kb):
        env.build(construct)
    assert len(list(env.rules()))==70


@pytest.mark.parametrize('scenario,expected',[
    ('warehouse',{('candidate_configuration','lidar_odometry'),('candidate_configuration','lidar_ultrasonic'),('fusion_method','ekf'),('warning','lidar_optical_returns')}),
    ('line',{('candidate_configuration','line_basic'),('candidate_configuration','line_proximity')}),
    ('evaluation',{('warning','encoder_only_slip'),('evaluation_blocker','budget'),('evaluation_blocker','hardware_interface')}),
    ('unknown',{('question_needed','mapping'),('question_needed','lighting')}),
])
def test_actual_consultation(scenario,expected):
    result=run_consultation(*SCENARIOS[scenario]); derived=set(map(tuple,result['derived_facts']))
    assert expected<=derived
    fired=[t['rule_id'] for t in result['trace']]
    assert len(fired)==len(set(fired))
    assert all(t['agenda'][0]['rule_id']==t['rule_id'] for t in result['trace'])
    assert all(t['agenda']==sorted(t['agenda'],key=lambda a:a['salience'],reverse=True) for t in result['trace'])
    assert all(t['matching_evidence'] for t in result['trace'])
    assert all(t['certainty_factor'] is None for t in result['trace'])
    if scenario=='warehouse':
        assert fired.index('R041')<fired.index('R042')
        assert result['status']=='provisional'
    if scenario=='evaluation':
        assert result['status']=='blocked_installed_configuration'
    if scenario=='unknown':
        assert 'lidar_odometry' not in [c['id'] for c in result['candidate_configurations']]


def test_consultations_are_isolated():
    first=run_consultation({'mapping':'2d','lighting':'low'})
    second=run_consultation({'robot_type':'line_follower','line_contrast':'high'})
    assert 'lidar_2d' in first['candidate_sensors']
    assert 'lidar_2d' not in second['candidate_sensors']
    assert 'R009' not in [t['rule_id'] for t in second['trace']]


def test_all_rules_against_reference_oracle():
    from test_phase4_knowledge import COVERAGE_CASES, reference_run
    kb=load_knowledge(); fired=set()
    for case in COVERAGE_CASES:
        expected,expected_trace=reference_run(kb,*case)
        result=run_consultation(*case,knowledge=kb)
        assert set(map(tuple,result['derived_facts']))==expected
        actual_trace=[t['rule_id'] for t in result['trace']]
        assert actual_trace==expected_trace
        fired.update(actual_trace)
    assert fired=={r['id'] for r in kb.rules}
