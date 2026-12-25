"""Offline startup checks. Run python -m unittest test_startup in backend/."""
import os
import secrets
import subprocess
import sys
import unittest


class StartupTests(unittest.TestCase):
    def check_config(self, ready):
        env = dict(os.environ, SUPABASE_URL="", SUPABASE_KEY="", AES_SECRET_KEY="")
        if ready:
            env.update(SUPABASE_URL="https://example.supabase.co", SUPABASE_KEY="example",
                       AES_SECRET_KEY=secrets.token_hex(32))
        subprocess.run([sys.executable, "-c", """
import sys
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
if sys.argv[1] == 'True':
    assert client.get('/health').json() == {'status': 'ok'}
    assert '/solve' in app.openapi()['paths']
else:
    assert client.get('/health').status_code == 503
    assert client.post('/solve', json={}).status_code == 503
""", str(ready)], env=env, check=True, timeout=60)

    def test_missing_settings(self):
        self.check_config(False)

    def test_configured(self):
        self.check_config(True)
