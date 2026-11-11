"""Start isolated server, execute real JMeter CLI, retain JTL and HTML dashboard."""
import argparse
import csv
import hashlib
import json
import math
import os
import platform
import re
import shutil
import subprocess
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from waitress import create_server
from app import create_app
from app.models import db

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--plan', choices=['functional', 'catalog-load'], default='functional')
    parser.add_argument('--jmeter-home', type=Path, default=ROOT / '.tools/apache-jmeter-5.6.3')
    parser.add_argument('--users', type=int, default=10)
    parser.add_argument('--loops', type=int, default=10)
    parser.add_argument('--ramp', type=int, default=5)
    parser.add_argument('--p95-ms', type=int, default=2000, help='Coursework target, declared before running')
    args = parser.parse_args()
    if min(args.users, args.loops, args.ramp, args.p95_ms) < 1:
        parser.error('Workload parameters must be positive')
    java = shutil.which('java')
    jar = args.jmeter_home.resolve() / 'bin/ApacheJMeter.jar'
    if not java or not jar.exists():
        parser.error('Install Java and JMeter 5.6.3; use --jmeter-home PATH')
    out = ROOT / 'qa/results' / ('jmeter-' + args.plan + '-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True)
    plan = ROOT / 'qa/jmeter' / (args.plan + '.jmx')
    shutil.copy2(plan, out/'plan.jmx')
    manifest = {'platform': platform.platform(), 'python': platform.python_version(),
                'java': subprocess.run([java, '-version'], capture_output=True, text=True).stderr,
                'jmeter': '5.6.3', 'plan': args.plan, 'plan_sha256': hashlib.sha256(plan.read_bytes()).hexdigest(),
                'users': args.users if args.plan == 'catalog-load' else 1,
                'loops': args.loops if args.plan == 'catalog-load' else 1,
                'ramp_seconds': args.ramp if args.plan == 'catalog-load' else 1,
                'p95_target_ms': args.p95_ms, 'error_target_percent': 0,
                'database': 'new temporary SQLite database, isolated from shop.db',
                'source_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'app').glob('*.py'))}}
    (out / 'environment.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    with tempfile.TemporaryDirectory(prefix='jmeter-shop-') as tmp:
        app = create_app({'APP_ENV': 'test', 'SECRET_KEY': 'jmeter-only',
                          'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + (Path(tmp) / 'load.db').as_posix()})
        server = create_server(app, host='127.0.0.1', port=0, threads=16)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        # Relative ASCII paths avoid the Windows Java launcher corrupting Vietnamese paths.
        command = [java, '-Dfile.encoding=UTF-8', '-jar', os.path.relpath(jar, ROOT), '-n', '-t', str(plan.relative_to(ROOT)),
                   '-l', str((out/'samples.jtl').relative_to(ROOT)), '-j', str((out/'jmeter.log').relative_to(ROOT)), '-e', '-o', str((out/'dashboard').relative_to(ROOT)),
                   '-Jhost=127.0.0.1', f'-Jport={server.effective_port}', f'-Jusers={args.users}',
                   f'-Jloops={args.loops}', f'-Jramp={args.ramp}', '-Jjmeter.save.saveservice.assertion_results_failure_message=true']
        (out/'command.json').write_text(json.dumps(command, indent=2), encoding='utf-8')
        start = time.perf_counter()
        try:
            with (out/'console.log').open('w', encoding='utf-8') as f:
                try:
                    execution = subprocess.run(command, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, timeout=300)
                except subprocess.TimeoutExpired:
                    f.write('\nJMeter exceeded the 300-second runner limit. Run is Blocked.\n')
                    execution = subprocess.CompletedProcess(command, 124)
        finally:
            server.task_dispatcher.shutdown()
            server.close()
            thread.join(timeout=5)
            with app.app_context():
                db.session.remove()
                db.engine.dispose()
        duration = time.perf_counter() - start
    records = []
    samples = []
    if (out/'samples.jtl').exists():
        with (out/'samples.jtl').open(encoding='utf-8-sig') as f:
            samples = list(csv.DictReader(f))
    codes = [f'TC{i}' for i in range(26, 36)] if args.plan == 'functional' else ['TC36']
    setup_failed = any(x['label'].startswith('SETUP') and x['success'] != 'true' for x in samples)
    for code in codes:
        subset = [x for x in samples if re.match(code + r'\b', x['label'])]
        failed = [x for x in subset if x['success'] != 'true']
        times = sorted(int(x['elapsed']) for x in subset)
        p95 = times[math.ceil(.95*len(times))-1] if times else None
        status = 'Not run' if not subset else 'Fail' if failed else 'Pass'
        # Failed setup makes dependent functional results unusable, never count as Pass.
        if setup_failed or execution.returncode:
            status = 'Blocked'
        if code == 'TC36' and subset:
            if len(subset) != args.users*args.loops or p95 > args.p95_ms:
                status = 'Fail'
        if args.plan == 'functional' and subset:
            expected_count = {'TC31': 2, 'TC32': 2, 'TC33': 2, 'TC34': 4}.get(code, 1)
            if len(subset) != expected_count:
                status = 'Blocked'
        records.append({'id': code, 'status': status, 'samples': len(subset), 'failed_samples': len(failed),
                        'p95_ms': p95, 'actual': '; '.join(x['label'] + ': HTTP ' + x['responseCode'] + ', success=' + x['success'] + ', ' + x.get('failureMessage', '') for x in (failed or subset[:8])),
                        'reason': 'Setup or JMeter execution failed' if status == 'Blocked' else 'No matching samples' if status == 'Not run' else '',
                        'evidence': 'samples.jtl; dashboard/index.html'})
    summary = {'duration_seconds': round(duration, 3), 'total_samples_including_setup': len(samples),
               'failed_samples_including_setup': sum(x['success'] != 'true' for x in samples), 'test_cases': records}
    (out/'results.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print('Evidence:', out)
    return 0 if all(r['status'] == 'Pass' for r in records) else 1


if __name__ == '__main__':
    raise SystemExit(main())
