import socket
import threading
import os
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

HOST = "127.0.0.1"
PORT = 9009

clients = {}
keys = {}

def broadcast(sender, data):
    for client, conn in clients.items():
        if client != sender:
            try:
                conn.sendall(data)
            except:
                pass

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")
    private_key = x25519.X25519PrivateKey.generate()
    public_key = private_key.public_key()
    conn.sendall(public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    ))

    client_pub = conn.recv(32)
    client_pub_key = x25519.X25519PublicKey.from_public_bytes(client_pub)

    shared_key = private_key.exchange(client_pub_key)
    derived_key = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"handshake data",
    ).derive(shared_key)
    keys[conn] = derived_key

    with open("server_messages.log", "a", encoding="utf-8") as log:
        while True:
            try:
                iv = conn.recv(12)
                if not iv:
                    break
                ciphertext = conn.recv(1024)
                aesgcm = AESGCM(derived_key)
                msg = aesgcm.decrypt(iv, ciphertext, None).decode()
                print(f"{addr}: {msg}")
                log.write(f"{addr}: {msg}
")
                log.flush()

                for c in clients.values():
                    if c != conn:
                        iv2 = os.urandom(12)
                        aesgcm2 = AESGCM(derived_key)
                        ct = aesgcm2.encrypt(iv2, msg.encode(), None)
                        c.sendall(iv2 + ct)
            except Exception as e:
                print(f"[DISCONNECTED] {addr} - {e}")
                conn.close()
                del clients[addr]
                break

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[LISTENING] Server running on {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()
        clients[addr] = conn
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()

if __name__ == "__main__":
    start_server()
