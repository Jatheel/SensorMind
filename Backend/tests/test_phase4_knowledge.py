"""Knowledge validation and independent reference-logic checks; no CLIPS needed."""
import json
import shutil
import pytest
from inference_engine.knowledge_loader import load_knowledge, KB_DIR
from inference_engine.rule_compiler import compile_knowledge, matches, matched_evidence, salience_map, specificity
from phase4_demo import SCENARIOS


@pytest.fixture(scope='module')
def kb():
    return load_knowledge()


def reference_run(kb, answers, mode='design', assessment=None):
    """Test oracle only. Production inference uses CLIPS, not this Python loop."""
    initial = kb.static_facts | kb.initial_facts(answers, mode, assessment)
    facts = set(initial)
    salience = salience_map(kb.rules)
    fired = []
    while True:
        applicable = [r for r in kb.rules if r['id'] not in fired and matches(r['when'],facts)]
        if not applicable:
            return facts-initial, fired
        rule = max(applicable,key=lambda r:salience[r['id']])
        fired.append(rule['id'])
        facts.update((f['attribute'],f['value']) for f in rule['then'])


def test_catalog_counts(kb):
    assert len(kb.sensors)==8
    assert len(kb.schema['inputs'])==len(kb.questions)==29
    assert len(kb.rules)==70
    assert len(kb.deferred)==6
    assert {r['id'] for r in kb.rules+kb.deferred}=={f'R{i:03d}' for i in range(1,77)}


def test_compile_every_rule(kb):
    constructs=compile_knowledge(kb)
    assert len(constructs)==72
    assert len(set(salience_map(kb.rules).values()))==70
    for rule,construct in zip(kb.rules,constructs[2:]):
        assert f'(defrule {rule["id"]}' in construct
        assert '(not (rule-fired' in construct
        assert '(assert (rule-fired' in construct
        # Our identifiers contain no parentheses inside string literals.
        assert construct.count('(')==construct.count(')')


def test_salience_order(kb):
    s=salience_map(kb.rules)
    ranked=sorted(kb.rules,key=lambda r:s[r['id']],reverse=True)
    actual=[(r['priority'],specificity(r['when']),-int(r['id'][1:])) for r in ranked]
    assert actual==sorted(actual,reverse=True)


@pytest.mark.parametrize('answers,mode,assessment',[
    ({'lighting':'wrong'},'design',None),
    ({'candidate_sensor':'lidar_2d'},'design',None),
    ({'existing_sensors':['invalid']},'evaluation',None),
    ({'existing_sensors':['imu','imu']},'evaluation',None),
    ({'existing_sensors':['imu']},'design',None),
    ({'hardware_compatibility':'verified'},'design',None),
    ({},'design',{'budget_fit':'fails'}),
    ({},'evaluation',{'budget_fit':'fails'}),
    ({},'design',{'bad_field':'fails'}),
])
def test_invalid_inputs(kb,answers,mode,assessment):
    with pytest.raises(ValueError):
        kb.initial_facts(answers,mode,assessment)


def test_unknown_not_absent(kb):
    facts=kb.initial_facts({})
    assert ('transparent_obstacles','unknown') in facts
    assert ('transparent_obstacles','absent') not in facts
    assert ('existing_configuration_known','no') in facts
    assert ('existing_configuration_known','yes') in kb.initial_facts({'existing_sensors':[]},'evaluation')


def test_draft_certainty_not_fabricated(kb):
    assert all(r['certainty_factor'] is None for r in kb.rules)
    assert all(r['validation_status']=='draft' for r in kb.rules)


def test_reject_invalid_rule(tmp_path):
    copy=tmp_path/'kb';shutil.copytree(KB_DIR,copy)
    p=copy/'rules'/'requirements.json'
    rules=json.loads(p.read_text(encoding='utf-8'))
    rules[0]['when']={'attribute':'made_up','value':'yes'}
    p.write_text(json.dumps(rules),encoding='utf-8')
    with pytest.raises(ValueError,match='Unknown condition'):
        load_knowledge(copy)


def test_reject_duplicate_id(tmp_path):
    copy=tmp_path/'kb';shutil.copytree(KB_DIR,copy)
    p=copy/'rules'/'requirements.json';rules=json.loads(p.read_text(encoding='utf-8'))
    rules.append(rules[0]);p.write_text(json.dumps(rules),encoding='utf-8')
    with pytest.raises(ValueError,match='Duplicate'):
        load_knowledge(copy)


def test_warehouse_inference(kb):
    facts,trace=reference_run(kb,*SCENARIOS['warehouse'])
    assert ('candidate_configuration','lidar_odometry') in facts
    assert ('candidate_configuration','lidar_ultrasonic') in facts
    assert ('warning','lidar_optical_returns') in facts
    assert ('fusion_method','ekf') in facts
    assert ('question_needed','budget') in facts
    assert trace.index('R009')<trace.index('R030')
    assert trace.index('R041')<trace.index('R042')
    assert len(trace)==len(set(trace))


def test_line_follower(kb):
    facts,_=reference_run(kb,*SCENARIOS['line'])
    assert ('candidate_configuration','line_proximity') in facts
    assert ('candidate_configuration','lidar_odometry') not in facts
    assert ('question_needed','line_contrast') not in facts
    assert ('question_needed','mapping') not in facts


def test_evaluation(kb):
    facts,_=reference_run(kb,*SCENARIOS['evaluation'])
    assert ('warning','encoder_only_slip') in facts
    assert ('evaluation_blocker','budget') in facts
    assert ('evaluation_blocker','hardware_interface') in facts
    assert ('evaluation_status','provisional') in facts


def test_unknown_questions(kb):
    facts,_=reference_run(kb,*SCENARIOS['unknown'])
    assert ('question_needed','mapping') in facts
    assert ('question_needed','lighting') in facts
    assert ('candidate_configuration','lidar_odometry') not in facts
    assert ('risk','optical_detection') not in facts


def test_conflicting_mapping(kb):
    facts,_=reference_run(kb,{'navigation_type':'exploration','mapping':'none'})
    assert ('requirement_conflict','exploration_mapping_none') in facts


def test_required_colour_remains_candidate_in_low_light(kb):
    facts,_=reference_run(kb,{'colour_recognition':'required','lighting':'low'})
    assert ('candidate_sensor','rgb_camera') in facts
    assert ('warning','passive_rgb_low_light') in facts
    assert ('verification_needed','illumination_or_active_vision') in facts


def test_known_absent_transparency(kb):
    facts,_=reference_run(kb,{'mapping':'2d','transparent_obstacles':'absent'})
    assert ('question_needed','transparent_obstacles') not in facts
    assert ('risk','optical_detection') not in facts


def test_missing_existing_sensors(kb):
    facts,_=reference_run(kb,{},'evaluation')
    assert ('question_needed','existing_sensors') in facts
    assert not any(k=='evaluation_blocker' for k,v in facts)


def test_fixed_ultrasonic_scope(kb):
    facts,_=reference_run(kb,{'mapping':'2d','existing_sensors':['ultrasonic']},'evaluation')
    assert ('evaluation_blocker','fixed_proximity_only_geometric_mapping') in facts
    # This does not disqualify a new LiDAR candidate.
    assert ('candidate_sensor','lidar_2d') in facts


def test_condition_evidence():
    cond={'all':[{'attribute':'a','value':'yes'},{'any':[{'attribute':'b','value':'yes'},{'attribute':'c','value':'yes'}]}]}
    assert matches(cond,{('a','yes'),('c','yes')})
    assert not matches(cond,{('a','yes')})
    assert matched_evidence(cond,{('a','yes'),('c','yes'),('irrelevant','yes')})=={('a','yes'),('c','yes')}


# Synthetic consultations for rule reachability, not validated engineering designs.
COVERAGE_CASES = [
    *SCENARIOS.values(),
    ({'navigation_type':'predefined_map','lighting':'bright','floor_condition':'uneven','human_interaction':'frequent','reliability':'high','area_size':'large','operating_speed':'high','dust':'high','mapping':'3d','reflective_surfaces':'present'},'design',None),
    ({'mapping':'2d','colour_recognition':'required','object_recognition':'required','lighting':'low','overhanging_obstacles':'present','obstacle_detection':'required','mounting_space':'limited','detection_coverage':'front'},'design',None),
    ({'existing_sensors':['imu'],'localization':'required'},'evaluation',{'processing_fit':'fails','power_fit':'fails','mounting_fit':'fails','coverage_fit':'fails'}),
    ({'existing_sensors':['ultrasonic'],'mapping':'3d'},'evaluation',None),
    ({'robot_type':'line_follower','line_contrast':'low'},'design',None),
    ({'robot_type':'line_follower'},'design',None),
    ({'navigation_type':'exploration','mapping':'none'},'design',None),
    ({},'evaluation',None),
]


def test_every_rule_reachable(kb):
    fired=set()
    for case in COVERAGE_CASES:
        fired.update(reference_run(kb,*case)[1])
    assert fired=={r['id'] for r in kb.rules}
