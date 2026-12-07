"""Archive explicitly selected runs and join results to the predefined case catalog."""
import argparse
import csv
import json
import shutil
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    for tool in ('playwright', 'functional', 'load'):
        parser.add_argument('--' + tool, required=True, type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    destination = ROOT / 'qa/evidence' / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    destination.mkdir(parents=True)
    results = {}
    notes = []
    for tool in ('playwright', 'functional', 'load'):
        source = getattr(args, tool).resolve()
        if not (source / 'results.json').is_file():
            parser.error(f'Missing completed results: {source}')
        shutil.copytree(source, destination / tool)
        raw = json.loads((source/'results.json').read_text(encoding='utf-8'))
        records = raw if isinstance(raw, list) else raw['test_cases']
        if len(records) != len({r['id'] for r in records}):
            parser.error(f'Duplicate TC records in {source}; investigate test cleanup errors')
        for record in records:
            if record['id'] in results:
                parser.error('Duplicate TC across selected runs')
            results[record['id']] = (record, tool)
        notes.append(f'- {tool}: `{source.name}` → `{destination.relative_to(ROOT).as_posix()}/{tool}`')
    if args.baseline:
        shutil.copytree(args.baseline.resolve(), destination/'baseline-functional')
    cases = json.loads((ROOT/'docs/coursework/test-cases.json').read_text(encoding='utf-8'))
    rows = []
    for case in cases:
        record, tool = results.get(case['id'], ({'status': 'Not run', 'actual': '', 'reason': 'Không có TC trong các run được chọn'}, ''))
        evidence = (destination.relative_to(ROOT).as_posix() + '/' + tool) if tool else ''
        rows.append({'id': case['id'], 'scenario': case['scenario'], 'requirements': case['requirements'],
                     'tool': case['tool'], 'status': record['status'], 'actual': record.get('actual', ''),
                     'reason': record.get('reason', '') or record.get('detail', ''), 'evidence': evidence,
                     'automation': case['automation']})
    counts = Counter(r['status'] for r in rows)
    assert sum(counts.values()) == len(cases)
    assert set(counts) <= {'Pass', 'Fail', 'Blocked', 'Not run'}
    docs = ROOT/'docs/coursework'
    with (docs/'results.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    denominator = counts['Pass'] + counts['Fail']
    rate = f"{counts['Pass']}/{denominator} = {counts['Pass']/denominator:.2%}" if denominator else 'Không có Pass/Fail để tính'
    text = '# Kết quả thực thi được chọn\n\n' + '\n'.join(notes) + '\n\n'
    text += 'Các run được chọn có thời điểm riêng trong tên thư mục/environment.json. Đọc SHA256 nguồn và phiên bản công cụ để xác định phiên bản đã kiểm thử; commit nền có thể chưa chứa thay đổi chưa commit. Không coi việc sao chép minh chứng là chạy lại công cụ.\n\n'
    text += f"Tổng {len(cases)} TC: Pass={counts['Pass']}, Fail={counts['Fail']}, Blocked={counts['Blocked']}, Not run={counts['Not run']}. Tỷ lệ đạt Pass/(Pass+Fail): {rate}.\n\n"
    text += 'Số TC khác số lần chạy và số HTTP samples. Playwright43TC (UI và API), JMeter API10TC gồm19samples (3setup), tải1TC gồm100samples ở cấu hình chính. Không cộng14backend test methods vào54TC. TC39 có3 bộ dữ liệu trạng thái nhưng chỉ tính1TC. Lần chạy trước sửa chỉ là lịch sử, không cộng trùng vào kết quả cuối.\n\n'
    text += '| TC | SC | Trạng thái | Actual | Minh chứng |\n|---|---|---|---|---|\n'
    for row in rows:
        actual = row['actual'].replace('|', '/').replace('\n', ' ')
        folder = '../../' + row['evidence']
        filename = row['id'] + '.png' if row['tool'] == 'Playwright' else 'samples.jtl'
        if not (ROOT / row['evidence'] / filename).exists():
            filename = 'console.log'
        links = f'[evidence]({folder}/{filename})'
        if row['tool'] == 'Playwright':
            links += f" · [trace]({folder}/{row['id']}-trace.zip)"
            if (ROOT / row['evidence'] / (row['id'] + '-checks.json')).exists():
                links += f" · [đối chiếu]({folder}/{row['id']}-checks.json)"
        text += f"| {row['id']} | {row['scenario']} | {row['status']} | {actual} | {links} |\n"
    text += '\nChi tiết traceback/lý do nằm trong results.csv và results.json từng run. JMeter `success=true` trong cột actual là sample đạt assertion, không phải JSON success của API. Với case âm, JSON success=false mới đúng. Xem jmeter.log của run functional cuối để đọc response JSON thực tế.\n\n'
    text += '## Đánh giá công cụ từ lần chạy\n\n'
    env = json.loads((destination/'playwright/environment.json').read_text(encoding='utf-8'))
    text += f"Playwright chạy {env['duration_seconds']} giây gồm tạo browser và setup/teardown. Chromium {env.get('chromium')}, Playwright {env['playwright']}. Ảnh/DOM và trace ghi lại thao tác UI; TCxx-checks.json lưu các đối chiếu và fixture được helper ghi nhận, không liệt kê đầy đủ mọi assertion trực tiếp. Locator và expect tự chờ kết quả mong đợi; mỗi TC dùng context riêng. Kết quả Selenium cũ chỉ được giữ làm lịch sử, không gán thành kết quả Playwright. Chưa đo độ ổn định dài hạn hay đa trình duyệt.\n\n"
    for tool in ('functional', 'load'):
        info = json.loads((destination/tool/'results.json').read_text(encoding='utf-8'))
        text += f"JMeter {tool}: {info['total_samples_including_setup']} samples, {info['failed_samples_including_setup']} sample lỗi, {info['duration_seconds']} giây cho toàn bộ runner gồm khởi động Java/tạo dashboard. "
        if tool == 'load':
            text += f"p95 response theo nearest-rank = {info['test_cases'][0]['p95_ms']}ms; ngưỡng đã chốt2000ms. "
        text += 'Chi tiết thời gian response/throughput nằm trong dashboard và JTL.\n\n'
    text += 'JMeter chạy HTTP nhanh, có báo cáo tải và assertions JSON; cần tự quản lý cookie, dữ liệu, trạng thái phụ thuộc. Không xác minh DOM/JavaScript như Playwright. Không có số liệu so sánh thủ công và tự động cùng phạm vi nên không kết luận tiết kiệm bao nhiêu phần trăm.\n\n'
    text += 'Giới hạn: dữ liệu seed nhỏ, localhost, Chrome headless một phiên bản, tải đọc ngắn. Các TC đạt không chứng minh toàn bộ hệ thống không còn lỗi.\n'
    (docs/'RESULTS.md').write_text(text, encoding='utf-8')
    (docs/'selected-runs.json').write_text(json.dumps({'archive': destination.relative_to(ROOT).as_posix(), 'counts': dict(counts), 'sources': {tool: str(getattr(args, tool)) for tool in ('playwright', 'functional', 'load')}}, ensure_ascii=False, indent=2), encoding='utf-8')
    print(destination)


if __name__ == '__main__':
    main()
