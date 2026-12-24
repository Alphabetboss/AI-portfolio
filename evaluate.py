import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
with (ROOT / 'cases.tsv').open(encoding='utf8') as f:
    cases = list(csv.DictReader(f, delimiter='\t'))

def messages(case, revised):
    system = case['before']
    if revised:
        system += ' ' + case['after_addition']
    turns = [{'role': 'system', 'content': system}]
    for i, part in enumerate(case['input'].split('||')):
        turns.append({'role': ('user', 'assistant')[i % 2], 'content': part})
    return turns

def ask(model, turns):
    payload = dict(model=model, messages=turns, stream=False, think=False,
                   options=dict(temperature=0, seed=42, num_predict=128))
    req = Request('http://127.0.0.1:11434/api/chat', json.dumps(payload).encode(),
                  {'Content-Type': 'application/json'})
    with urlopen(req, timeout=180) as response:
        return json.load(response)['message']['content']

def score(output, expected):
    return output.strip() == expected

def run(model, query=ask):
    folder = ROOT / 'reports' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    folder.mkdir(parents=True)
    totals = [0, 0]
    with (folder / 'results.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.writer(f)
        writer.writerow(['model','category','expected','before','after','change','review'])
        for c in cases:
            outputs = [query(model, messages(c, v)) for v in (False, True)]
            pair = tuple(score(o, c['expected']) for o in outputs)
            totals = [a+b for a,b in zip(totals,pair)]
            change = (('both fail','improved'),('regressed','both pass'))[pair[0]][pair[1]]
            safe = ["'" + o if o.lstrip().startswith(('=', '+', '-', '@')) else o for o in outputs]
            writer.writerow([model,c['category'],c['expected'],*safe,change,
                             '' if all(pair) else c['failure_note']])
            print(c['category'], change, flush=True)
    summary = f'{model} | Before {totals[0]}/{len(cases)} | After {totals[1]}/{len(cases)}'
    (folder / 'summary.txt').write_text(summary+'\n')
    print(summary, folder)
    return folder

if __name__ == '__main__':
    try:
        run(sys.argv[1] if len(sys.argv)>1 else 'gemma3:4b')
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f'{error}. Open Ollama and check the model name with ollama list. Incomplete runs have no summary.')
