# Five-Domain Threat Model Coverage Audit

An offline prototype that flags missing entries in a structured threat-model draft. It checks five security domains inspired by the public [SL5 security architecture](https://standard.sl5.org/security-architecture): network, physical, machine, personnel, and supply chain.

The goal is to make omissions visible for human review. **A non-empty field is not evidence that a domain has been adequately assessed or that a system is secure.**

## What it does

The project compares two simple approaches on a set of synthetic records:

1. **Structured checker**: flags each domain field that is absent or contains only whitespace.
2. **Keyword baseline**: flags a domain when its exact keyword is missing from a narrative. The baseline does not recognize synonyms or determine whether a mention is substantive.

The checker uses field presence only. It does not verify the accuracy, evidence, completeness, or effectiveness of any security control. Its five fields are not a complete implementation of the SL5 Standard.

## Requirements and quick start

Python 3 is required; no third-party packages or network connection are needed after download.

```bash
git clone https://github.com/tupac901/threat-model-coverage-audit.git
cd threat-model-coverage-audit
python coverage_check.py
```

The script loads `fixtures.json` from the same directory and prints a JSON report to standard output. The output includes aggregate true-positive, false-positive and false-negative counts, precision and recall, and expected and predicted missing domains for each case. `results.json` contains an example run.

## Input format

Each fixture contains an identifier, a narrative, a map of domain fields, and the expected missing domains. For example:

```json
{
  "id": "example",
  "narrative": "network physical machine personnel supply chain",
  "domains": {
    "network": "Network boundaries described",
    "physical": "Physical access described",
    "machine": "Machine access described",
    "personnel": "Personnel roles described"
  },
  "expected_missing": ["supply_chain"]
}
```

Here the structured checker flags `supply_chain` because that field is missing, even though the phrase appears in the narrative. `expected_missing` is used for scoring the fixture; it is not a security assessment.

## Pilot results and limitations

The included fixture set contains 10 synthetic records and 50 domain positions. Its labels mark 10 positions as missing:

| Method | True positives | False positives | False negatives |
| --- | ---: | ---: | ---: |
| Exact-keyword baseline | 0 | 6 | 10 |
| Structured field checker | 10 | 0 | 0 |

**These results do not establish performance on real threat models.** The examples were constructed alongside the checker, and the labels use the same field-presence rule that the structured checker implements. Several cases deliberately expose weaknesses of the literal keyword baseline. There is no independent test set, expert validation, live-system evaluation, or semantic assessment. A non-empty but irrelevant or unsupported entry will pass the structured check.

## Repository contents

```text
├── coverage_check.py  # Checker, baseline and scoring
├── fixtures.json      # Ten synthetic test records
└── results.json       # Example per-case and aggregate output
```

## References

- [SL5 Security Architecture Overview](https://standard.sl5.org/security-architecture)
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/)
- [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final)

This prototype is intended for research and review support, not security certification or an assurance of complete threat coverage.
