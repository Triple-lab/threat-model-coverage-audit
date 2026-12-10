# Five-Domain Threat Model Coverage Audit

An offline prototype that flags missing entries in a structured threat-model draft. It checks five security domains inspired by the public [SL5 security architecture](https://standard.sl5.org/security-architecture): network, physical, machine, personnel, and supply chain.

The goal is to make omissions visible for human review. **A non-empty field is not evidence that a domain has been adequately assessed or that a system is secure.**

## What it does

The project compares two simple approaches on a set of synthetic records:

1. **Structured checker**: flags each domain field that is absent or contains only whitespace.
2. **Keyword baseline**: flags a domain when its exact keyword is missing from a narrative. The baseline does not recognize synonyms or determine whether a mention is substantive.

The checker uses field presence only. It does not verify the accuracy, evidence, completeness, or effectiveness of any security control. Its five fields are not a complete implementation of the SL5 Standard.

## Workflow

```mermaid
flowchart LR
    A[Synthetic fixture records] --> B[Structured field checker]
    A --> C[Exact-keyword baseline]
    B --> D[Predicted missing domains]
    C --> D
    D --> E[Compare with fixture labels]
    E --> F[Aggregate counts and per-case JSON]
```

Both approaches operate on the same synthetic records, but they inspect different representations: the structured checker reads `domains`, while the baseline searches `narrative`.

## Requirements and quick start

Python 3 is required; no third-party packages or network connection are needed after download.

```bash
git clone https://github.com/tupac901/threat-model-coverage-audit.git
cd threat-model-coverage-audit
python coverage_check.py
```

The script loads `fixtures.json` from the same directory and prints a JSON report to standard output. The output includes aggregate true-positive, false-positive and false-negative counts, precision and recall, and expected and predicted missing domains for each case. `results.json` contains an example run.

Run your own labeled cases and save the output to a separate file:

```bash
python coverage_check.py --input examples/custom-cases.json --output custom-results.json
```

The input must be a JSON array of cases. The CLI checks for unique non-empty IDs, a string narrative, valid domain names with string values, and valid unique labels. An invalid input exits with an error; the output cannot overwrite the input file. An existing output file may be overwritten.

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

To try a new case, add an object to the array in `fixtures.json` and run the script again. Use the exact domain keys `network`, `physical`, `machine`, `personnel`, and `supply_chain`. Values should be strings: the checker treats absent fields and strings containing only whitespace as missing. Give each case an `id`, `narrative`, `domains`, and `expected_missing` array.

For each method, the JSON output provides `true_positive`, `false_positive`, `false_negative`, `precision`, `recall`, and a `cases` list. The per-case entries show both `expected_missing` and `predicted_missing`. Precision is TP / (TP + FP), and recall is TP / (TP + FN); either value is `null` when its denominator is zero.

## Pilot results and limitations

The included fixture set contains 10 synthetic records and 50 domain positions. Its labels mark 10 positions as missing:

| Method | True positives | False positives | False negatives |
| --- | ---: | ---: | ---: |
| Exact-keyword baseline | 0 | 6 | 10 |
| Structured field checker | 10 | 0 | 0 |

**These results do not establish performance on real threat models.** The examples were constructed alongside the checker, and the labels use the same field-presence rule that the structured checker implements. Several cases deliberately expose weaknesses of the literal keyword baseline. There is no independent test set, expert validation, live-system evaluation, or semantic assessment. A non-empty but irrelevant or unsupported entry will pass the structured check.

## Example interpretation

In fixture `S2`, the narrative contains the phrase “supply chain,” but the corresponding structured field is absent. The structured checker flags that omission; the keyword baseline does not. In `S5`, all five fields are present while the narrative uses alternative words, so the literal baseline flags all five domains. These examples illustrate how representation and exact wording affect this deliberately simple comparison; neither tells us whether a real security analysis is sufficient.

## Future evaluation

A stronger evaluation would use a separately collected set of public threat models, an independently defined labeling rubric, blinded expert review, and multiple paraphrases. It could measure agreement between reviewers, omission detection, unsupported claims, and the impact on review time. Those steps have not yet been performed in this pilot.

## Repository contents

```text
├── coverage_check.py  # Checker, baseline and scoring
├── fixtures.json              # Ten synthetic test records
├── results.json               # Original pilot output
├── examples/custom-cases.json # Small custom-input example
└── tests/test_coverage.py     # Validation and scoring tests
```

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests cover missing values, invalid input, and aggregate scoring. GitHub Actions runs them on Python 3.10 and 3.12. These tests check the implementation, not the quality of the underlying security analysis.

## References

- [SL5 Security Architecture Overview](https://standard.sl5.org/security-architecture)
- [Threat Modeling Manifesto](https://www.threatmodelingmanifesto.org/)
- [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final)

This prototype is intended for research and review support, not security certification or an assurance of complete threat coverage.
