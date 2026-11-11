"""Run a disposable, loopback-only demo server. Never opens shop.db."""
import argparse
import tempfile
from pathlib import Path
from waitress import serve
from app import create_app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=5001)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='pc-shop-qa-') as directory:
        app = create_app({'APP_ENV': 'test', 'SECRET_KEY': 'coursework-isolated-server',
                          'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + (Path(directory) / 'qa.db').as_posix()})
        print(f'QA server http://127.0.0.1:{args.port}; temporary DB: {directory}', flush=True)
        serve(app, host='127.0.0.1', port=args.port, threads=16)


if __name__ == '__main__':
    main()
