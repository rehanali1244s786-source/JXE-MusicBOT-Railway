import asyncio
import secrets
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from cryptography.fernet import Fernet
import server


class Dashboard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.loop = asyncio.new_event_loop()
        worker = threading.Thread(target=self.loop.run_forever)
        worker.start()
        self.addCleanup(self.loop.close)
        self.addCleanup(worker.join)
        self.addCleanup(self.loop.call_soon_threadsafe, self.loop.stop)
        login = patch.object(server.main.BotInstance, 'login_and_connect', AsyncMock())
        login.start()
        self.addCleanup(login.stop)
        self.key = Fernet.generate_key()
        self.admin = secrets.token_urlsafe(32)
        self.headers = {'Authorization': 'Bearer ' + self.admin}
        self.payload = {'uid': '1234567890', 'password': 'private-example-42'}
        self.restart()

    def run_async(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(5)

    def restart(self):
        self.accounts = server.Accounts(Path(self.tmp.name), self.key)
        self.run_async(self.accounts.load())
        self.client = server.create_app(self.accounts, self.loop, self.admin).test_client()

    def test_access(self):
        for method in ('GET','POST','DELETE'):
            self.assertEqual(self.client.open('/api/accounts', method=method, json=self.payload).status_code, 401)
        self.assertEqual(self.client.get('/health').status_code, 200)
        self.assertEqual(self.client.get('/status').status_code, 404)
        self.assertEqual(self.client.post('/api/accounts', headers=self.headers, json={'uid':'abc','password':'x'}).status_code, 400)

    def test_lifecycle(self):
        path = '/api/accounts'
        result = self.client.post(path, json=self.payload, headers=self.headers)
        self.assertEqual(result.status_code, 200)
        self.assertNotIn(b'private-example-42', result.data)
        self.assertNotIn(b'private-example-42', self.accounts.file.read_bytes())
        self.assertEqual(self.client.post(path, json=self.payload, headers=self.headers).status_code, 409)
        self.run_async(self.accounts.bots[self.payload['uid']].close())
        self.restart()
        self.assertEqual(self.accounts.bots[self.payload['uid']].password, self.payload['password'])
        self.assertEqual(self.client.delete(path, headers=self.headers, json={'uid':self.payload['uid']}).json['accounts'], [])
        self.restart()
        self.assertEqual(self.client.get(path, headers=self.headers).json['accounts'], [])
