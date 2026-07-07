from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes
import base64
import os

class AESCipher:
    def __init__(self, key):
        # Key should be 16, 24, or 32 bytes long
        self.key = key.encode('utf-8') if isinstance(key, str) else key
        if len(self.key) > 32:
            self.key = self.key[:32]
        elif len(self.key) < 32:
            self.key = self.key.ljust(32, b'\0')

    def encrypt(self, raw_data):
        if isinstance(raw_data, str):
            raw_data = raw_data.encode('utf-8')
        iv = get_random_bytes(AES.block_size)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        ciphertext = cipher.encrypt(pad(raw_data, AES.block_size))
        return base64.b64encode(iv + ciphertext).decode('utf-8')

    def decrypt(self, enc_data):
        enc_data = base64.b64decode(enc_data)
        iv = enc_data[:AES.block_size]
        ciphertext = enc_data[AES.block_size:]
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        decrypted = unpad(cipher.decrypt(ciphertext), AES.block_size)
        return decrypted.decode('utf-8')

    def encrypt_file(self, file_path, output_path):
        with open(file_path, 'rb') as f:
            raw_data = f.read()
        
        iv = get_random_bytes(AES.block_size)
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        ciphertext = cipher.encrypt(pad(raw_data, AES.block_size))
        
        with open(output_path, 'wb') as f:
            f.write(iv + ciphertext)

    def decrypt_file(self, encrypted_file_path, output_path):
        with open(encrypted_file_path, 'rb') as f:
            enc_data = f.read()
            
        iv = enc_data[:AES.block_size]
        ciphertext = enc_data[AES.block_size:]
        cipher = AES.new(self.key, AES.MODE_CBC, iv)
        decrypted = unpad(cipher.decrypt(ciphertext), AES.block_size)
        
        with open(output_path, 'wb') as f:
            f.write(decrypted)
