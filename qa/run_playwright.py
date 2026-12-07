import argparse
import csv
import hashlib
import html
import json
import platform
import subprocess
import tempfile
import threading
import time
import unittest
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
from waitress import create_server
from app import create_app
from app.models import db
from qa.playwright_suite import ShopUI

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', help='Example TC12; omit to run all cases')
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out = ROOT / 'qa/results' / ('playwright-' + stamp)
    out.mkdir(parents=True)
    names = unittest.defaultTestLoader.getTestCaseNames(ShopUI)
    if args.case:
        names = [x for x in names if x.split('_')[1] == args.case]
        if not names:
            parser.error('Unknown TC code')
    records = []

    class Results(unittest.TextTestResult):
        def startTest(self, test):
            self.started = time.perf_counter()
            super().startTest(test)

        def record(self, test, status, detail=''):
            screenshot = test._testMethodName.split('_')[1] + '.png'
            records.append({'id': test._testMethodName.split('_')[1], 'status': status,
                            'seconds': round(time.perf_counter() - self.started, 3),
                            'actual': '; '.join(test.observations), 'detail': detail,
                            'evidence': screenshot if (out/screenshot).exists() else 'console.log'})

        def addSuccess(self, test):
            super().addSuccess(test)
            self.record(test, 'Pass')

        def addFailure(self, test, err):
            super().addFailure(test, err)
            self.record(test, 'Fail', self._exc_info_to_string(err, test))

        def addError(self, test, err):
            super().addError(test, err)
            self.record(test, 'Blocked' if not test.page else 'Fail', self._exc_info_to_string(err, test))

    with tempfile.TemporaryDirectory(prefix='playwright-shop-') as tmp:
        app = create_app({'TESTING': True, 'APP_ENV': 'test', 'SECRET_KEY': 'qa-session',
                          'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + (Path(tmp) / 'ui.db').as_posix()})
        server = create_server(app, host='127.0.0.1', port=0, threads=16)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        ShopUI.base_url = 'http://127.0.0.1:' + str(server.effective_port)
        ShopUI.qa_app = app
        ShopUI.evidence_dir = out
        start = time.perf_counter()
        try:
            with (out / 'console.log').open('w', encoding='utf-8') as log:
                result = unittest.TextTestRunner(stream=log, verbosity=2, resultclass=Results).run(unittest.TestSuite(ShopUI(n) for n in names))
        finally:
            server.task_dispatcher.shutdown()
            server.close()
            thread.join(timeout=5)
            with app.app_context():
                db.session.remove()
                db.engine.dispose()
        duration = round(time.perf_counter() - start, 3)
    env = {'started_utc': stamp, 'duration_seconds': duration, 'platform': platform.platform(),
           'python': platform.python_version(), 'playwright': version('playwright'),
           'flask': version('Flask'), 'waitress': version('waitress'),
           'chromium': getattr(ShopUI, 'browser_version', 'unavailable'),
           'commit': subprocess.check_output(['git', '-c', f'safe.directory={ROOT.as_posix()}', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
           'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in [ROOT / 'qa/playwright_suite.py', ROOT / 'qa/run_playwright.py', *sorted((ROOT/'app').glob('*.py')), *sorted((ROOT/'frontend').rglob('*.js'))]},
           'database': 'temporary isolated database reset before each TC'}
    (out / 'environment.json').write_text(json.dumps(env, indent=2, ensure_ascii=False), encoding='utf-8')
    (out / 'results.json').write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding='utf-8')
    with (out / 'results.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'status', 'seconds', 'actual', 'detail', 'evidence'])
        writer.writeheader()
        writer.writerows(records)
    rows = ''.join(f'<tr><td>{r["id"]}</td><td>{r["status"]}</td><td>{r["seconds"]}</td><td>{html.escape(r["actual"])}</td><td><a href="{r["evidence"]}">Screenshot/log</a> <a href="{r["id"]}-trace.zip">Trace</a> <a href="{r["id"]}-checks.json">Đối chiếu JSON</a><pre>{html.escape(r["detail"])}</pre></td></tr>' for r in records)
    (out / 'report.html').write_text('<!doctype html><meta charset="utf-8"><title>Playwright results</title><style>body{font:16px Arial;margin:32px}td,th{border:1px solid #ddd;padding:10px}table{border-collapse:collapse}pre{white-space:pre-wrap;max-width:600px}</style><h1>Playwright PC Parts Shop</h1><p>' + stamp + f' — {duration}s</p><table><tr><th>TC</th><th>Status</th><th>Seconds</th><th>Observed assertions</th><th>Evidence</th></tr>' + rows + '</table>', encoding='utf-8')
    print((out / 'console.log').read_text(encoding='utf-8'))
    print('Evidence:', out)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
