#!/usr/bin/env python3
import os
import sys
from pathlib import Path
from typing import Mapping


def server_options(env: Mapping[str, str]) -> dict:
    host = env.get('OPENSLAM_BACKEND_HOST', '127.0.0.1').strip()
    if not host:
        raise ValueError('OPENSLAM_BACKEND_HOST must not be empty')
    try:
        port = int(env.get('OPENSLAM_BACKEND_PORT', '8007'))
    except ValueError as exc:
        raise ValueError('OPENSLAM_BACKEND_PORT must be an integer') from exc
    if not 1 <= port <= 65535:
        raise ValueError('OPENSLAM_BACKEND_PORT must be between 1 and 65535')
    level = env.get('OPENSLAM_LOG_LEVEL', 'INFO').lower()
    if level not in {'critical', 'error', 'warning', 'info', 'debug', 'trace'}:
        raise ValueError('OPENSLAM_LOG_LEVEL is invalid')
    return {'host': host, 'port': port, 'reload': False, 'log_level': level}


def main() -> None:
    options = server_options(os.environ)
    project_root = Path(__file__).resolve().parent
    sys.path.insert(0, str(project_root))
    os.chdir(project_root)
    import uvicorn

    uvicorn.run('backend.api.main:app', **options)


if __name__ == '__main__':
    main()
