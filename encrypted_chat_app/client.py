import socket
import threading
import os
import argparse
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def receive_messages(sock, aes_key):
    while True:
        try:
            iv = sock.recv(12)
            if not iv:
                break
            ciphertext = sock.recv(1024)
            aesgcm = AESGCM(aes_key)
            msg = aesgcm.decrypt(iv, ciphertext, None).decode()
            print(f"\n[Message] {msg}\n> ", end="")
        except Exception:
            break

def main(host, port, name):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((host, port))

    private_key = x25519.X25519PrivateKey.generate()
    public_key = private_key.public_key()
    server_pub = sock.recv(32)
    server_pub_key = x25519.X25519PublicKey.from_public_bytes(server_pub)
    sock.sendall(public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    ))

    shared_key = private_key.exchange(server_pub_key)
    aes_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"handshake data"
    ).derive(shared_key)

    threading.Thread(target=receive_messages, args=(sock, aes_key), daemon=True).start()

    print(f"Connected as {name}. Type messages below:\n")
    while True:
        msg = input("> ")
        if msg.lower() == "exit":
            break
        msg = f"{name}: {msg}"
        aesgcm = AESGCM(aes_key)
        iv = os.urandom(12)
        ciphertext = aesgcm.encrypt(iv, msg.encode(), None)
        sock.sendall(iv + ciphertext)

    sock.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Encrypted Chat Client")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9009)
    parser.add_argument("--name", required=True)
    args = parser.parse_args()
    main(args.host, args.port, args.name)
