import base64
import json
import os
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding

def decrypt_aes_cbc(ciphertext, key, iv):
    try:
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted_data = decryptor.update(ciphertext) + decryptor.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        return unpadder.update(decrypted_data) + unpadder.finalize()
    except:
        return None

def test_piste_jared(filepath):
    with open(filepath, 'r') as f:
        content = f.read().strip()
    encrypted_data = base64.b64decode(content)
    
    # Jared Key variants (from community sources)
    # v10/v20 often use this base
    base_key = b"jared-socksip-tunnel-key"
    keys = [
        base_key.ljust(16, b'\x00')[:16],
        base_key.ljust(32, b'\x00')[:32],
        hashlib.md5(base_key).digest(),
        hashlib.sha256(base_key).digest()
    ]
    
    ivs = [
        b'\x00' * 16,
        b'\x01\x02\x03\x04\x05\x06\x07\x08\x09\x0a\x0b\x0c\x0d\x0e\x0f\x10',
        bytes.fromhex("000102030405060708090a0b0c0d0e0f")
    ]
    
    for key in keys:
        for iv in ivs:
            res = decrypt_aes_cbc(encrypted_data, key, iv)
            if res and (res.startswith(b'{') or res.startswith(b'<')):
                return res
            # Check for Gzip header
            if res and res.startswith(b'\x1f\x8b'):
                import gzip
                try: return gzip.decompress(res)
                except: pass
    return None

if __name__ == "__main__":
    files = ["/home/samson/argentIA/Décryptage/FAST ⚡ MOOV 🇧🇯.sip", "/home/samson/argentIA/Décryptage/MOOV VPS RAPIDE ⚡🔥🐺🇵🇾🇵🇾.sip"]
    for f in files:
        print(f"\nScanning: {os.path.basename(f)}")
        result = test_piste_jared(f)
        if result:
            print("✅ SUCCÈS !")
            print(result.decode('utf-8', errors='ignore'))
        else:
            print("❌ Échec.")
