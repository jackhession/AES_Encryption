import os
import zipfile
import subprocess

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2


def derive_key(password, salt):
    return PBKDF2(password, salt, dkLen=32, count=200000)


def encrypt(data, password):
    salt = get_random_bytes(16)
    key = derive_key(password, salt)

    cipher = AES.new(key, AES.MODE_GCM)
    ciphertext, tag = cipher.encrypt_and_digest(data)

    return salt + cipher.nonce + tag + ciphertext


def decrypt(data, password):
    salt = data[:16]
    nonce = data[16:32]
    tag = data[32:48]
    ciphertext = data[48:]

    key = derive_key(password, salt)

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    return cipher.decrypt_and_verify(ciphertext, tag)


def drwho_encrypt(filename, key):
    print(f"Encrypting {filename}...")

    with open(filename, "rb") as f:
        data = f.read()

    encrypted = encrypt(data, key)

    with open("gallifrey.ohwrd2", "wb") as f:
        f.write(encrypted)

    print(f"Encrypted file saved as gallifrey.ohwrd2.")


def drwho_decrypt(filename, key):
    print(f"Decrypting {filename}...")

    with open(filename, "rb") as f:
        data = f.read()

    try:
        decrypted = decrypt(data, key)
    except Exception:
        print("Wrong password or corrupted file!")
        subprocess.run(["python3", ".safe.py"])
        return

    with open("output.zip", "wb") as f:
        f.write(decrypted)

    print("Decrypted file saved as output.zip.")


key1 = input("Key: ")
key2 = input("Verify key: ")

if key1 != key2:
    print("Keys do not match. Exiting.")
    exit()

print("Searching for files...")

for file in os.listdir():
    if file.endswith(".py"):
        continue
    elif file.endswith(".ohwrd2"):
        print("Beginning decryption...")
        drwho_decrypt(file, key1)
    elif file.endswith(".zip"):
        print("Beginning encryption...")
        drwho_encrypt(file, key1)
    else:
        print(f"Skipping {file} (not a .zip or .ohwrd2 file)")

try:
    with zipfile.ZipFile("output.zip", "r") as zip_ref:
        zip_ref.testzip()
except zipfile.BadZipFile:
    print("Invalid ZIP after decryption!")
    subprocess.run(["python3", ".safe.py"])
