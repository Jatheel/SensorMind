# SensorMind — Phase 4 implementation guide

## Installation into the existing project (Windows CMD)

This package is additive. Do not replace the original repository, virtual environment, frontend, `Backend/main.py`, `Backend/clips_demo.py`, or `Backend/requirements.txt`. If any included Phase 4 paths already exist, review the differences instead of overwriting your changes.

1. In CMD, go to the existing repository root:

   ```cmd
   cd /d C:\Users\speed\Desktop\SensorMind
   git status
   ```

2. Extract the downloaded ZIP contents directly into the root (not into an extra SensorMind directory). For example, if the ZIP is in Downloads:

   ```cmd
   tar -xf "%USERPROFILE%\Downloads\SensorMind_Phase4.zip" -C "%USERPROFILE%\Desktop\SensorMind"
   ```

   You can also extract through File Explorer and copy its `Backend` and `docs` folders into your existing root. Preserve existing files. Open the repository in VS Code.

3. Activate the virtual environment and confirm CLIPS is available:

   ```cmd
   cd Backend
   .venv\Scripts\activate.bat
   python --version
   where python
   python -c "import clips; print('CLIPS import OK')"
   ```

   Use your existing dependencies. If clipspy is missing, use `python -m pip install clipspy==1.0.6` in this environment. If installation fails on Python 3.13, investigate the wheel/platform error before changing Python. This package needs no new third-party dependencies beyond clipspy and pytest.

4. Validate the canonical knowledge base and run the pure-Python knowledge tests:

   ```cmd
   python phase4_demo.py validate
   python -m pytest tests/test_phase4_knowledge.py -v
   ```

   Expected: 8 sensor categories, 29 input attributes, 70 active production rules, 6 deferred rule entries, and 27 passing knowledge tests. These tests include a separate test-only reference evaluator; they are not a substitute for CLIPS testing.

5. Commit the knowledge representation and validation stage:

   ```cmd
   cd ..
   git add Backend/knowledge_base Backend/inference_engine/__init__.py Backend/inference_engine/knowledge_loader.py
   git commit -m "feat: define SensorMind sensor knowledge and production rules"
   git push origin main
   ```

6. Return to `Backend` and run the real CLIPS integration checks:

   ```cmd
   cd Backend
   python -m pytest tests/test_phase4_clips.py -v
   python phase4_demo.py warehouse
   python phase4_demo.py line
   python phase4_demo.py evaluation
   python phase4_demo.py unknown
   ```

   Seven new integration tests are expected to pass on a compatible runtime. One checks all 70 rule definitions against an independent test-only oracle across synthetic scenarios. The existing Phase 3 test is not replaced. The build environment used to prepare this ZIP did not have clipspy available; the integration tests are supplied but have not been executed here. Do not mark this step complete until you have run it locally.

7. Inspect generated CLIPS constructs (optional):

   ```cmd
   python -m inference_engine.rule_compiler > "%TEMP%\sensormind_rules.clp"
   code "%TEMP%\sensormind_rules.clp"
   ```

   The generated file is an inspection aid. JSON is the single source of truth; do not edit generated CLIPS independently.

8. Run the entire suite and commit the compiler, prototype engine, tests and documentation only after tests succeed:

   ```cmd
   python -m pytest -v
   cd ..
   git add Backend/inference_engine/rule_compiler.py Backend/inference_engine/phase4_engine.py Backend/phase4_demo.py Backend/tests/test_phase4_knowledge.py Backend/tests/test_phase4_clips.py docs/phase4_guide.md docs/phase4_rule_catalogue.md
   git commit -m "feat: compile knowledge into CLIPS and test forward reasoning"
   git push origin main
   git status
   ```

## File map

- `Backend/knowledge_base/sensors.json`: static sensor capabilities and limitations, 8 categories.
- `Backend/knowledge_base/facts_schema.json`: allowed input, system, assessment and derived facts. 29 user attributes plus six optional evaluation-only assessment fields.
- `Backend/knowledge_base/questions.json`: 29 questions and their options/explanations.
- `Backend/knowledge_base/configurations.json`: ten preliminary configuration patterns. These are not pre-certified complete systems.
- `Backend/knowledge_base/sources.json`: research references and a clearly identified local policy source.
- `Backend/knowledge_base/rules/*.json`: 70 active rules, R001–R064 and R071–R076, across eight modules.
- `Backend/knowledge_base/deferred_rules.json`: R065–R070, reserved for candidate-specific feasibility, ranking, alternatives, infeasibility and final recommendations in Phase 5. These are descriptions, not compiled rules.
- `Backend/inference_engine/knowledge_loader.py`: validates source IDs, rule IDs, fact vocabularies, question options, conclusions, and inputs; constructs initial/static facts.
- `Backend/inference_engine/rule_compiler.py`: maps AND/OR condition trees to CLIPS syntax and creates deterministic salience values.
- `Backend/inference_engine/phase4_engine.py`: runs actual CLIPS one activation at a time, records agenda snapshots, matched evidence, new facts and actual rule-fired markers.
- `Backend/phase4_demo.py`: command-line demo; no server required.
- `Backend/tests/test_phase4_knowledge.py`: pure-Python validation and independent reference-logic tests.
- `Backend/tests/test_phase4_clips.py`: actual CLIPS integration tests.

## Example use in Python

From `Backend`, with the virtual environment activated:

```python
from inference_engine.phase4_engine import run_consultation

result = run_consultation({
    "robot_type": "warehouse",
    "navigation_type": "exploration",
    "mapping": "2d",
    "lighting": "low",
    "transparent_obstacles": "present",
})
print(result["candidate_sensors"])
print(result["candidate_configurations"])
print(result["questions"])
```

Use evaluation mode to evaluate only the installed configuration, and provide verified fit assessments if available:

```python
result = run_consultation(
    {"existing_sensors": ["wheel_encoder"],
     "localization": "required", "floor_condition": "slippery"},
    mode="evaluation",
    assessment={"budget_fit": "fails"},
)
```

Only use `fails` or `passes` when actual specifications and mandatory limits have been checked. Relative budget categories are not verified fit assessments. For a design consultation, omit `existing_sensors` and assessment fields. `unknown` is not false. An empty installed list means known to have no installed sensors; an omitted or unknown list means the installed sensors are unknown. The prototype reconstructs working memory for every run; it does not carry facts across sessions.

## Theory-to-code connection

- Static knowledge is loaded from sensor capability and limitation data. Dynamic knowledge comes from current user answers and optional evaluation evidence. Derived facts are separate.
- A production system represents expert knowledge using explicit conditions and conclusions, not a fixed questionnaire or ML model.
- The loader turns symbolic knowledge into a controlled fact vocabulary. The compiler translates the same canonical rule definitions to CLIPS; the rules will also be accessible for goal-directed reasoning later.
- Forward chaining: CLIPS matches conditions against working memory, fires an activation, asserts new facts, then recalculates the agenda. R001 -> R003 -> R024/R026 -> R041 -> R042 is one multi-stage path when mapping and other premises are available.
- Conflict set: all current eligible CLIPS activations. Multiple OR branches can generate multiple activations for the same ground rule. An explicit `rule-fired` marker allows each ground rule to fire once per consultation, and cancels duplicate branches after firing.
- Conflict resolution: higher conceptual priority first, then greater minimum premise count, then lower numerical rule ID. A monotonic mapping to unique CLIPS salience values implements this policy. Salience is not equal to the base priority and is not a certainty factor.
- Incomplete information: unknown is represented explicitly. Some rules derive `question_needed` facts rather than guessing. Phase 5 will choose the next question, remember skipped questions, and handle justified assumptions.
- Explanation: trace captures actual selected rule, matching pre-firing facts (all satisfied branches, not necessarily a unique CLIPS binding), new facts, source IDs, and explanation. The engine checks the actual rule-fired marker after each activation.
- Alternatives: multiple candidate patterns can be derived. None are labelled verified feasible; candidate-specific checks and final ranking are Phase 5 work.
- Uncertainty: the rule format has a `certainty_factor` field, set to JSON null for unelicited values. It is not currently used in inference. Do not invent confidence percentages. Phase 5 will introduce a documented certainty mechanism.
- Knowledge engineering: review rules individually against reliable sources and ideally a domain expert; source links indicate supporting context, not approval of every rule.

## Safety and scope

This is an educational category-level advisor for indoor wheeled robots, not a certified engineering design. The initial catalogue intentionally omits exact product prices, power, range, safety integrity and verified algorithm performance. Some attributes are reserved for richer Phase 5 assessment. Candidate configurations can be partial, overlap, or fail requirements. Evaluation blockers concern the installed configuration only. The status is always provisional unless an installed configuration has a known blocker, in which case it is blocked. A high-level draft rule does not establish real sensor performance. Specialized rotating sonar mapping is outside the fixed-proximity scope. No live sensor fusion or SLAM is performed.

## Verification record

On the packaging environment: canonical knowledge validation succeeded; all 27 pure-Python tests passed, including reference reachability of all 70 active rules. Native CLIPS execution was not verified because clipspy was unavailable. Python/CLIPS source and integration tests are supplied for execution on the user's existing environment. The rule set is a draft and has not been individually reviewed by a robotic perception engineer.
