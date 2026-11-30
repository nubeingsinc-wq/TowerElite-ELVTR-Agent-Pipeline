# Three-agent Tower Elite Python pipeline — historical deterministic example

This directory contains a historical Python 3.10+ standard-library coordinator with distinct Lead Architect, Systems Engineer and QA Validator roles. The default --demo command uses **deterministic stand-ins, not live inference**. The optional Ollama adapter is gated behind explicit Node 1 Linux sandbox approval and has **not been verified as a live run** by this submission.

From this directory run:

```bash
python -B crew/crew.py --demo
python -B -m unittest discover -s tests -v
```

The coordinator loads a historical weapon rules subset, plans artifacts, generates DataTable-shaped CSV and test-case JSON, validates these values, and writes run evidence. It does not import anything into Unreal. The rule values are historical reference data and should not overwrite a later creator-approved game build.
