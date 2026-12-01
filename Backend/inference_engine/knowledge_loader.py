"""Load and validate the canonical SensorMind knowledge files."""
import json
import re
from pathlib import Path
from dataclasses import dataclass

KB_DIR = Path(__file__).resolve().parents[1] / "knowledge_base"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def leaves(condition):
    if set(condition) == {"attribute", "value"}:
        yield condition["attribute"], condition["value"]
    elif set(condition) in ({"all"}, {"any"}):
        items = next(iter(condition.values()))
        if not isinstance(items, list) or not items:
            raise ValueError("Empty or invalid AND/OR group")
        for item in items:
            yield from leaves(item)
    else:
        raise ValueError(f"Invalid condition: {condition!r}")


@dataclass
class Knowledge:
    schema: dict
    sensors: dict
    questions: dict
    sources: dict
    configurations: dict
    rules: list
    deferred: list
    static_facts: set

    @property
    def rule_index(self):
        return {r['id']: r for r in self.rules}

    def initial_facts(self, answers, mode="design", assessment=None):
        if mode not in ('design', 'evaluation'):
            raise ValueError("mode must be design or evaluation")
        inputs = self.schema['inputs']
        assessment = {} if assessment is None else assessment
        if set(answers) - set(inputs):
            raise ValueError(f"Unknown input: {set(answers) - set(inputs)}")
        if set(assessment) - set(self.schema['assessment']):
            raise ValueError("Unknown assessment field")
        facts = {('mode', mode)}
        installed = answers.get('existing_sensors', 'unknown')
        if installed is None or installed == 'unknown':
            installed = None
            facts.add(('existing_configuration_known', 'no'))
        else:
            if not isinstance(installed, list) or any(not isinstance(s, str) or s not in self.sensors for s in installed):
                raise ValueError('existing_sensors must be a list of sensor IDs or unknown')
            if mode != 'evaluation':
                raise ValueError('Installed sensors belong to evaluation mode')
            if len(set(installed)) != len(installed):
                raise ValueError('Duplicate installed sensor ID')
            facts.add(('existing_configuration_known', 'yes'))
            facts.update(('existing_sensor', s) for s in installed)
            if len(installed) == 1:
                facts.add(('existing_only', installed[0]))
        for key, spec in inputs.items():
            if spec['type'] == 'sensor_list':
                continue
            value = answers.get(key, 'unknown')
            if not isinstance(value, str) or value not in spec['values']:
                raise ValueError(f'Invalid value for {key}: {value!r}')
            if key == 'hardware_compatibility' and value != 'unknown' and (mode != 'evaluation' or not installed):
                raise ValueError('Hardware compatibility requires a known installed configuration')
            facts.add((key, value))
        for key, spec in self.schema['assessment'].items():
            value = assessment.get(key, 'unknown')
            if not isinstance(value, str) or value not in spec['values']:
                raise ValueError(f'Invalid assessment for {key}: {value!r}')
            if value != 'unknown' and (mode != 'evaluation' or not installed):
                raise ValueError('Verified assessments require a known installed configuration')
            facts.add((key, value))
        return facts


def load_knowledge(directory=KB_DIR):
    directory = Path(directory)
    schema, sensors, questions, sources, configs = [read_json(directory / name) for name in ('facts_schema.json','sensors.json','questions.json','sources.json','configurations.json')]
    deferred = read_json(directory/'deferred_rules.json')
    rules = [r for p in sorted((directory/'rules').glob('*.json')) for r in read_json(p)]
    rules.sort(key=lambda r: r['id'])
    static = {('catalog_sensor', s) for s in sensors}
    for s, info in sensors.items():
        if not info['source_ids'] or set(info['source_ids']) - set(sources):
            raise ValueError(f'Unknown source for sensor {s}')
        static.update(('supports_'+c,s) for c in info['capabilities'])
        static.update(('limitation_'+c,s) for c in info['limitations'])
    for cid, config in configs.items():
        if not config['sensors'] or set(config['sensors']) - set(sensors):
            raise ValueError(f'Invalid configuration {cid}')
    if set(questions) != set(schema['inputs']):
        raise ValueError('Questions must match input dictionary')
    for key, spec in schema['inputs'].items():
        expected = spec['values'] + (['unknown'] if spec['type'] == 'sensor_list' else [])
        if questions[key]['options'] != expected:
            raise ValueError(f'Question options mismatch: {key}')
    if set(schema['inputs']['existing_sensors']['values']) != set(sensors):
        raise ValueError('Sensor list vocabulary mismatch')
    known = set(static)
    for group in ('inputs','assessment'):
        known.update((k,v) for k,s in schema[group].items() if s['type']=='enum' for v in s['values'])
    for group in ('system','derived'):
        known.update((k,v) for k,vs in schema[group].items() for v in vs)
    derived = {(k,v) for k,vs in schema['derived'].items() for v in vs}
    # Also reject overlap of attribute names, not just pairs.
    other_keys = set(schema['inputs']) | set(schema['assessment']) | set(schema['system']) | {k for k,v in static}
    if set(schema['derived']) & other_keys:
        raise ValueError('Derived attributes overlap inputs/static/system facts')
    ids = [r['id'] for r in rules + deferred]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r'R[0-9]{3}',i) for i in ids):
        raise ValueError('Duplicate or invalid rule ID')
    produced = set()
    for rule in rules:
        rid = rule['id']
        if type(rule['priority']) is not int or not 0 <= rule['priority'] <= 100:
            raise ValueError(f'Invalid priority: {rid}')
        cf = rule['certainty_factor']
        if cf is not None and (type(cf) not in (float,int) or not -1 <= cf <= 1):
            raise ValueError(f'Invalid certainty factor: {rid}')
        if not rule['source_ids'] or set(rule['source_ids']) - set(sources) or not rule['explanation'].strip():
            raise ValueError(f'Missing explanation or source: {rid}')
        if set(leaves(rule['when'])) - known:
            raise ValueError(f'Unknown condition fact: {rid}')
        if not rule['then']:
            raise ValueError(f'Missing conclusion: {rid}')
        for fact in rule['then']:
            if set(fact) != {'attribute','value'}:
                raise ValueError(f'Invalid conclusion: {rid}')
            pair = (fact['attribute'],fact['value'])
            if pair not in derived:
                raise ValueError(f'Conclusion not in derived vocabulary: {rid}')
            key,value = pair
            if key == 'candidate_sensor' and value not in sensors or key == 'candidate_configuration' and value not in configs or key == 'question_needed' and value not in questions:
                raise ValueError(f'Invalid referenced entity: {rid}')
            produced.add(pair)
    if produced != derived:
        raise ValueError('Derived vocabulary and rule conclusions differ')
    return Knowledge(schema,sensors,questions,sources,configs,rules,deferred,static)
