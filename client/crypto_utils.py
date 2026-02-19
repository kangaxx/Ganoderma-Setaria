import base64
import json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Shared key (for demo). Must match server's base64 key. 16 bytes key here.
SHARED_KEY = base64.b64decode('AAAAAAAAAAAAAAAAAAAAAA==')

def encrypt_json(obj: dict) -> dict:
    aesgcm = AESGCM(SHARED_KEY)
    nonce = AESGCM.generate_nonce()
    data = json.dumps(obj).encode('utf-8')
    ct = aesgcm.encrypt(nonce, data, None)
    return {
        'nonce': base64.b64encode(nonce).decode('utf-8'),
        'ciphertext': base64.b64encode(ct).decode('utf-8')
    }

def decrypt_payload(payload: dict) -> dict:
    aesgcm = AESGCM(SHARED_KEY)
    nonce = base64.b64decode(payload['nonce'])
    ct = base64.b64decode(payload['ciphertext'])
    pt = aesgcm.decrypt(nonce, ct, None)
    return json.loads(pt.decode('utf-8'))
