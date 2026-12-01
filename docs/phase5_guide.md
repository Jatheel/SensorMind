# SensorMind — Phase 5

## Installation (Windows CMD)
Extract this additive archive into the existing SensorMind root. It contains only new files. Use the previously verified Phase 4 installation; no new dependencies.

```cmd
cd /d C:\Users\speed\Desktop\SensorMind\Backend
.venv\Scripts\activate.bat
python -m pytest tests/test_phase5.py -v
python phase5_demo.py warehouse
python phase5_demo.py unknown
python phase5_demo.py interactive
python phase5_demo.py certainty
python phase5_demo.py ranking
python phase5_demo.py evaluation
python -m pytest -v
```

Expected: 27 new tests (24 pure Python + 3 native CLIPS tests). Full suite: 62 tests if the original 35 remain. Locally on the packaging environment: 51 passed, 3 skipped for the combined Phase 4 pure knowledge tests and Phase 5 suite; CLIPS unavailable, so the native tests must be verified on Windows. A skipped CLIPS test is not a pass.

## Modules and theory
- backward_chaining.py: recursively proves ground propositions using the same canonical JSON rules. AND/OR branches, known contradictions, missing input, cycle detection, and proof tree. Failed derivation of an inferred fact remains unknown, not negation. A true candidate hypothesis proves derivability only, not feasibility.
- certainty_factor.py: signed MYCIN-style combination, AND/OR propagation, contradiction handling, independent evidence groups. Optional proof_assurance traverses successful proof paths with explicit nonnegative illustrative rule weights and uses the strongest weighted alternative rather than counting correlated paths repeatedly. No default domain weights or calibrated probabilities.
- phase5_engine.py: native CLIPS forward run plus optional backward proof, question selection via fixed relevance priorities over dynamically derived question candidates, skip questions already answered (including explicit unknown), narrow provisional assumption policy (area_size only), and recomputation from fresh facts.
- Candidate evaluation: separate reported evidence per generated candidate. Eight checks require explanatory notes for pass/fail; unknown prevents verified ranking. All outstanding forward question candidates or requirement conflicts conservatively prevent feasibility. Assumptions prevent ranking. Preference scores are weighted averages of explicitly supplied ratings. No inferred real-world price or safety certification. Installed blockers do not transfer to new candidate configurations. Candidate catalogue is not exhaustive; all generated candidates blocked does not establish global infeasibility.
- WHY explains a question using actual question definition and available forward trace; HOW returns trace and proof; WHY NOT reports candidate evaluation or directs the user to proof for an absent candidate; WHAT IF starts a fresh consultation, clearing prior assessments. No API or UI integration yet.

## Assessment example
See the `ranking` scenario in phase5_demo.py. All pass/fail notes and ratings there are synthetic educational inputs. The engine does not verify the notes against physical measurements. The Phase 4 JSON file still describes R065–R070 as deferred; Phase 5 implements their intended decision policies in Python, not as new CLIPS rules. The original 70-rule count is unchanged.

## Git
After tests pass, from project root:
```cmd
git add Backend/inference_engine/backward_chaining.py Backend/inference_engine/certainty_factor.py Backend/inference_engine/phase5_engine.py Backend/phase5_demo.py Backend/tests/test_phase5.py docs/phase5_guide.md
git commit -m "feat: implement hybrid inference and candidate evaluation"
git push origin main
git status
```
