# 🛡️ Encrypted Chat App (AES + ECDH)

A simple Python **client/server chat prototype** where messages are encrypted using **AES-GCM** before being sent. It includes key exchange, message logging, and multi-client support.

---

## 🚀 Features

- 🔐 **AES-GCM encryption** for secure message confidentiality and integrity.
- 🔑 **X25519 key exchange** with HKDF-SHA256 to derive per-session symmetric keys.
- 🧵 **Multi-client server** using threads for basic concurrency.
- 🗂️ **Message logging** on the server for audit purposes.
- ⚙️ **Safe IV usage** (unique random 12-byte IV per message).
- 📄 **Error handling and clean disconnection** for clients.

---

## 🧠 How It Works

### Server
1. Waits for client connections via TCP.
2. Performs an **ECDH handshake** with each client to securely derive a symmetric AES key.
3. Receives encrypted messages, decrypts, logs plaintext to `server_messages.log`, then re-encrypts and forwards to other connected clients.

### Client
1. Connects to the server and performs an **ECDH key exchange**.
2. Derives the shared AES key and uses it to encrypt messages.
3. Decrypts messages from other clients using the same session key.

---

## ⚙️ Setup Instructions

### 1️⃣ Requirements
Install dependencies:
```bash
pip install cryptography
```

### 2️⃣ Run the Server
```bash
python server.py
```

### 3️⃣ Run Multiple Clients
```bash
python client.py --host 127.0.0.1 --port 9009 --name alice
python client.py --host 127.0.0.1 --port 9009 --name bob
```

Type messages in one client — others will receive them encrypted and decrypted locally.

---

## 🧩 Project Structure

```
encrypted_chat_app/
├── client.py
├── server.py
├── README.md
├── .gitignore
└── server_messages.log
```

---

## 🔒 Security Discussion

### Key Exchange
- Uses **X25519** elliptic-curve Diffie–Hellman to securely derive a symmetric key.
- **HKDF-SHA256** expands the shared secret into an AES-256 key.

### Encryption
- **AES-GCM** mode provides both confidentiality and message integrity.
- A **unique IV** is generated for each message using `os.urandom(12)`.

### Risks & Limitations
- ❗ No authentication for the key exchange (vulnerable to MITM if the server is untrusted).
- 🔓 Server decrypts all messages (acts as a trusted relay, not end-to-end).
- 🔐 No replay protection or sequence numbering.
- 🧍 No user authentication or TLS on metadata.

---

## 🛠️ Future Improvements
- ✅ Add **digital signatures** or pre-shared keys to authenticate the handshake.
- ✅ Implement **asyncio** or **selectors** for scalability.
- ✅ Encrypt the **server logs** to prevent plaintext storage.
- ✅ Add **biometric lock** or keychain protection on mobile ports.
- ✅ Move to **true end-to-end encryption** by deriving per-user keys and not decrypting on the server.

---

## 🧾 License

MIT License — free to use, modify, and distribute.

---

© 2025 Secure Chat Prototype — Educational demonstration only, not production-ready.
