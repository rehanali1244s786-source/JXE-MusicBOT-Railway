import base64
import secrets

if __name__ == '__main__':
    print('ADMIN_KEY=' + secrets.token_urlsafe(32))
    print('DATA_KEY=' + base64.urlsafe_b64encode(secrets.token_bytes(32)).decode())
