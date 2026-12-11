"""Read the Markdown queue, reject unsupported results and show the next question."""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
STAGES = ('core', 'server', 'hardware')


def gates(root):
    seen = set()
    for number, line in enumerate((root / 'gates.md').read_text().splitlines(), 1):
        if not line.startswith('|') or line.startswith(('| Gate |', '|---')):
            continue
        cells = [part.strip() for part in line.split('|')]
        if len(cells) != 6 or cells[-1]:
            sys.exit(f'gates.md:{number}: expected four columns')
        _, name, state, question, note, _ = cells
        if (not re.fullmatch(r'[a-z]+\.[a-z0-9-]+', name) or name in seen
                or name.split('.')[0] not in STAGES or not question):
            sys.exit(f'gates.md:{number}: bad or duplicate gate')
        seen.add(name)
        if state not in ('pass', 'fail', 'open', 'blocked') or (state == 'blocked' and not note):
            sys.exit(f'{name}: invalid state or missing blocker')
        if state in ('pass', 'fail'):
            link = re.search(r'\]\((results/[a-z0-9-]+\.md)\)', note)
            if not link or not (root / link[1]).is_file():
                sys.exit(f'{name}: link local results before claiming {state}')
            record = (root / link[1]).read_text()
            if not all(token in record for token in (name, '```sh\n', '```text\n')):
                sys.exit(f'{name}: include the gate, command and observation in {link[1]}')
        yield name, state, question, note


def main():
    rows = list(gates(ROOT))
    ready = True
    for stage in STAGES:
        states = [state for name, state, _, _ in rows if name.startswith(stage + '.')]
        if not states:
            sys.exit(f'missing stage: {stage}')
        passed = states.count('pass')
        ready = ready and passed == len(states)
        print(f'{stage}: {passed}/{len(states)} passed; milestone {"ready" if ready else "incomplete"}')
    for name, state, _, note in rows:
        if state == 'blocked':
            print(f'Blocked: {name}: {note}')
    for name, state, question, _ in rows:
        if state in ('open', 'fail'):
            print(f'Next: {name}: {question}')
            break


if __name__ == '__main__':
    main()
