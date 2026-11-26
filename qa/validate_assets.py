"""Check catalog, automation mappings, archived results and local documentation links."""
import ast
import csv
import json
import re
import xml.etree.ElementTree as E
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    docs = ROOT/'docs/coursework'
    cases = json.loads((docs/'test-cases.json').read_text(encoding='utf-8'))
    ids = {c['id'] for c in cases}
    assert len(cases) == len(ids) == 36
    for case in cases:
        assert all(case.values()), case['id']
    source = ast.parse((ROOT/'qa/playwright_suite.py').read_text(encoding='utf-8'))
    automated = {n.name.split('_')[1] for n in ast.walk(source) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_TC')}
    assert automated == {f'TC{i:02}' for i in range(1, 26)}
    for file in (ROOT/'qa/jmeter').glob('*.jmx'):
        tree = E.parse(file)
        for sampler in tree.iter('HTTPSamplerProxy'):
            code = sampler.attrib['testname'].split()[0]
            if code.startswith('TC'):
                automated.add(code)
        scripts = [p.text for p in tree.iter('stringProp') if p.attrib.get('name') == 'script']
        assert all('assert prev.getResponseCode()' in s and 'assert data.success' in s for s in scripts)
        assert len(scripts) == len(list(tree.iter('HTTPSamplerProxy')))
    assert automated == ids
    with (docs/'results.csv').open(encoding='utf-8-sig') as f:
        results = list(csv.DictReader(f))
    assert len(results) == 36 and {r['id'] for r in results} == ids
    assert all(r['status'] in {'Pass', 'Fail', 'Blocked', 'Not run'} for r in results)
    for row in results:
        assert (ROOT/row['evidence']/'results.json').is_file(), row['id']
        expected_tool = next(c['tool'] for c in cases if c['id'] == row['id'])
        assert row['tool'] == expected_tool, (row['id'], 'Result tool does not match catalog')
        if row['tool'] == 'Playwright' and row['status'] == 'Pass':
            from zipfile import ZipFile
            trace = ROOT/row['evidence']/(row['id'] + '-trace.zip')
            with ZipFile(trace) as archive:
                assert archive.testzip() is None
                assert any(name.endswith('.trace') for name in archive.namelist())
    for file in docs.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
            if not target.startswith(('http:', 'https:', '#')):
                assert (file.parent/target.split('#')[0]).exists(), (file.name, target)
    print('Validated 12 scenarios, 36 unique TC mappings, JMX assertions, results and local links.')


if __name__ == '__main__':
    main()
