"""Offline coverage audit for five explicitly declared assurance domains."""
import json
from pathlib import Path

DOMAINS = ('network', 'physical', 'machine', 'personnel', 'supply_chain')

def audit(record):
    domains = record.get('domains', {})
    return [name for name in DOMAINS if not str(domains.get(name, '')).strip()]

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
    data = json.loads((here / 'fixtures.json').read_text(encoding='utf-8'))
    print(json.dumps(evaluate(data), indent=2))
