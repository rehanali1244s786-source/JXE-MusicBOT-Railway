"""Single-process web service. Only the asyncio thread changes bot state."""
import asyncio
import hmac
import json
import os
import re
import threading
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from flask import Flask, jsonify, request
from waitress import serve

import main
import ReQAPI


class Accounts:
    def __init__(self, folder, key):
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.file = folder / 'accounts.enc'
        self.cipher = Fernet(key)
        self.bots = {}
        self.lock = asyncio.Lock()
        self.stopping = set()

    def save(self, entries):
        raw = json.dumps({uid: bot.password for uid, bot in entries.items()}).encode()
        temp = self.file.with_suffix('.tmp')
        with temp.open('wb') as stream:
            stream.write(self.cipher.encrypt(raw))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, self.file)

    def launch(self, bot):
        bot.startup = asyncio.create_task(bot.start())
        self.bots[bot.uid] = bot

    async def load(self):
        if self.file.exists():
            try:
                data = json.loads(self.cipher.decrypt(self.file.read_bytes()))
            except InvalidToken:
                raise SystemExit("Cannot read accounts. Restore the original DATA_KEY.") from None
            for uid, password in data.items():
                self.launch(main.BotInstance(uid, password))

    def snapshot(self):
        result = []
        for uid, bot in self.bots.items():
            if bot.is_online:
                state = 'Busy' if bot.busy else 'Online'
            elif bot._stop_reconnect:
                state = 'Rejected'
            elif not bot.startup.done():
                state = 'Connecting'
            else:
                state = 'Retrying'
            result.append(dict(uid=uid, state=state))
        return {'accounts': result}, 200

    async def handle(self, method, uid=None, password=None):
        async with self.lock:
            if method == 'POST':
                if uid in self.bots:
                    return {'error': 'UID already saved. Remove it first to change its password.'}, 409
                bot = main.BotInstance(uid, password)
                self.save({**self.bots, uid: bot})
                self.launch(bot)
            elif method == 'DELETE':
                if uid not in self.bots:
                    return {'error': 'Account no longer exists.'}, 404
                self.save({k: b for k, b in self.bots.items() if k != uid})
                bot = self.bots.pop(uid)
                bot.startup.cancel()
                task = asyncio.create_task(bot.close())
                self.stopping.add(task)
                task.add_done_callback(self.stopping.discard)
            return self.snapshot()


def create_app(accounts, loop, admin):
    if not re.fullmatch(r'[A-Za-z0-9_-]{32,128}', admin):
        raise ValueError("Set ADMIN_KEY using generate_keys.py")
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 4096

    @app.after_request
    def protect(response):
        response.headers.update({
            'Cache-Control': 'no-store',
            'Content-Security-Policy': "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'",
            'X-Content-Type-Options': 'nosniff',
            'Referrer-Policy': 'no-referrer',
            'Strict-Transport-Security': 'max-age=31536000',
        })
        return response

    @app.get('/')
    def index():
        return app.send_static_file('index.html')

    @app.get('/health')
    def health():
        return jsonify(ok=loop.is_running()), 200 if loop.is_running() else 503

    @app.route('/api/accounts', methods=['GET', 'POST', 'DELETE'])
    def management():
        supplied = request.headers.get('Authorization', '').encode()
        if not hmac.compare_digest(supplied, ('Bearer ' + admin).encode()):
            return jsonify(error='Check your admin key.'), 401
        uid = password = None
        if request.method in ('POST', 'DELETE'):
            data = request.get_json(silent=True)
            if not isinstance(data, dict):
                return jsonify(error='JSON required.'), 400
            uid = data.get('uid')
            if not isinstance(uid, str) or not re.fullmatch('[1-9][0-9]{0,19}', uid):
                return jsonify(error='Enter a numeric UID without leading zeros.'), 400
            if request.method == 'POST':
                password = data.get('password')
                if not isinstance(password, str) or not 1 <= len(password) <= 512 or not password.strip() or any(c in password for c in '\r\n\x00'):
                    return jsonify(error='Enter a valid account password.'), 400
        method = 'GET' if request.method == 'HEAD' else request.method
        future = asyncio.run_coroutine_threadsafe(accounts.handle(method, uid, password), loop)
        try:
            return future.result(timeout=10)
        except (TimeoutError, OSError):
            return jsonify(error='Storage or bot service unavailable. Refresh to check the account list.'), 503

    return app


if __name__ == '__main__':
    os.umask(0o077)
    mount = os.getenv('RAILWAY_VOLUME_MOUNT_PATH')
    if os.getenv('RAILWAY_PROJECT_ID') and not mount:
        raise SystemExit('Attach a Railway volume at /data before starting.')
    folder = Path(mount or os.getenv('DATA_DIR', './data'))
    ReQAPI._DEVICES_FILE = str(folder / 'devices.json')
    loop = asyncio.new_event_loop()
    accounts = Accounts(folder, os.environ['DATA_KEY'])
    app = create_app(accounts, loop, os.environ['ADMIN_KEY'])
    loop.run_until_complete(accounts.load())
    threading.Thread(target=loop.run_forever, daemon=True).start()
    serve(app, host='0.0.0.0', port=int(os.getenv('PORT', '8080')), max_request_body_size=8192)
