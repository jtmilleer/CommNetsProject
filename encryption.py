import os 
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def encrypt_message(message, key):
    aes = AESGCM(key)
    nonce = os.urandom(12)  # Generate a random nonce

    ciphertext = aes.encrypt(nonce, message.encode(), None)
    return nonce + ciphertext  # Prepend nonce to ciphertext for decryption

def decrypt_message(encrypted_message, key):
    aes = AESGCM(key)
    nonce = encrypted_message[:12]  # Extract the nonce
    ciphertext = encrypted_message[12:]  # Extract the ciphertext

    plaintext = aes.decrypt(nonce, ciphertext, None)
    return plaintext.decode()