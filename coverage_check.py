"""Offline coverage audit for five explicitly declared assurance domains."""
import argparse
import json
from pathlib import Path

DOMAINS = ('network', 'physical', 'machine', 'personnel', 'supply_chain')

def audit(record):
    domains = record.get('domains', {})
    return [name for name in DOMAINS if not isinstance(domains.get(name), str) or not domains[name].strip()]

def validate_cases(cases):
    if not isinstance(cases, list):
        raise ValueError('input must be a JSON array')
    seen = set()
    for index, case in enumerate(cases):
        if not isinstance(case, dict):
            raise ValueError(f'case {index}: expected an object')
        identifier = case.get('id')
        if not isinstance(identifier, str) or not identifier.strip() or identifier in seen:
            raise ValueError(f'case {index}: id must be a unique non-empty string')
        seen.add(identifier)
        if not isinstance(case.get('narrative'), str):
            raise ValueError(f'case {identifier}: narrative must be a string')
        domains = case.get('domains')
        if not isinstance(domains, dict) or any(k not in DOMAINS or not isinstance(v, str) for k, v in domains.items()):
            raise ValueError(f'case {identifier}: domains must map known names to strings')
        labels = case.get('expected_missing')
        if not isinstance(labels, list) or any(not isinstance(x, str) or x not in DOMAINS for x in labels) or len(set(labels)) != len(labels):
            raise ValueError(f'case {identifier}: expected_missing must contain unique known names')

def baseline(record):
    text = record.get('narrative', '').lower()
    synonyms = {'network': ('network',), 'physical': ('physical',), 'machine': ('machine',), 'personnel': ('personnel',), 'supply_chain': ('supply chain',)}
    return [domain for domain in DOMAINS if not any(s in text for s in synonyms[domain])]

def evaluate(cases):
    out = {}
    for name, fn in [('keyword_baseline', baseline), ('structured_checker', audit)]:
        tp = fp = fn_count = 0
        details = []
        for case in cases:
            expected, predicted = set(case['expected_missing']), set(fn(case))
            tp += len(expected & predicted)
            fp += len(predicted - expected)
            fn_count += len(expected - predicted)
            details.append({'id': case['id'], 'expected_missing': sorted(expected), 'predicted_missing': sorted(predicted)})
        out[name] = {'true_positive': tp, 'false_positive': fp, 'false_negative': fn_count,
                     'precision': tp/(tp+fp) if tp+fp else None,
                     'recall': tp/(tp+fn_count) if tp+fn_count else None, 'cases': details}
    return out

if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description='Evaluate missing-domain checks on labeled JSON cases')
    parser.add_argument('--input', type=Path, default=here / 'fixtures.json', help='JSON array of labeled cases')
    parser.add_argument('--output', type=Path, help='write results to this file instead of stdout')
    args = parser.parse_args()
    if args.output and args.input.resolve() == args.output.resolve():
        parser.error('output must not overwrite input')
    try:
        data = json.loads(args.input.read_text(encoding='utf-8-sig'))
        validate_cases(data)
        output = json.dumps(evaluate(data), indent=2, ensure_ascii=False) + '\n'
        if args.output:
            args.output.write_text(output, encoding='utf-8')
        else:
            print(output, end='')
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(2, f'error: {exc}\n')
