# Five-domain coverage audit: pilot

Run `python coverage_check.py` with Python 3. This local, offline prototype checks whether five fields in a structured record are non-empty, and compares that with a naive exact-keyword search in a narrative. The fixtures are explicitly synthetic: they test surface-level mechanics and do not establish model quality, control effectiveness, real-world security, or expert-validated coverage. The labels and inputs were authored together, so the test is circular and not a held-out benchmark.

Domains are motivated by the five security streams in SL5's public architecture, not a claim that these five fields constitute the full standard. The checker does not interpret the semantic adequacy or truth of text. Do not use the tool as a security certification.

This code and fixture set were created for the December 2026 sprint with OpenAI Codex assistance; public third-party reference materials are cited in the accompanying report. Do not publish externally before the event's infohazard review.
