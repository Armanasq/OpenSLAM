import os
import subprocess
import sys
import unittest
from pathlib import Path

from run_backend import server_options

ROOT = Path(__file__).resolve().parents[1]


class ServerOptionsTests(unittest.TestCase):
    def test_default_is_loopback(self):
        self.assertEqual(server_options({}), {
            'host': '127.0.0.1', 'port': 8007, 'reload': False, 'log_level': 'info',
        })

    def test_explicit_settings(self):
        options = server_options({'OPENSLAM_BACKEND_HOST': 'localhost',
                                  'OPENSLAM_BACKEND_PORT': '9000', 'OPENSLAM_LOG_LEVEL': 'DEBUG'})
        self.assertEqual(options['port'], 9000)
        self.assertEqual(options['log_level'], 'debug')

    def test_invalid_configuration(self):
        for env in ({'OPENSLAM_BACKEND_PORT': 'invalid'}, {'OPENSLAM_BACKEND_PORT': '0'},
                    {'OPENSLAM_BACKEND_PORT': '65536'}, {'OPENSLAM_BACKEND_HOST': ' '},
                    {'OPENSLAM_LOG_LEVEL': 'everything'}):
            with self.subTest(env=env), self.assertRaises(ValueError):
                server_options(env)

    def test_import_has_no_runtime_side_effects(self):
        env = {**os.environ, 'PYTHONPATH': str(ROOT)}
        program = 'import os, sys; before=os.getcwd(); import run_backend; assert os.getcwd()==before; assert "uvicorn" not in sys.modules'
        subprocess.run([sys.executable, '-c', program], cwd=ROOT.parent, env=env, check=True, timeout=10)


if __name__ == '__main__':
    unittest.main()
