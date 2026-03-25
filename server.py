import socket
import threading
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import base64

HOST = '127.0.0.1'
PORT = 5000

# Pre-shared key (must be 16, 24, or 32 bytes)
KEY = b'1234567890123456'

clients = []

def decrypt_message(data):
    try:
        raw = base64.b64decode(data)
        iv = raw[:16]
        cipher = AES.new(KEY, AES.MODE_CBC, iv)
        decrypted = unpad(cipher.decrypt(raw[16:]), AES.block_size)
        return decrypted.decode()
    except:
        return "Decryption Error"

def broadcast(message, sender_conn):
    for client in clients:
        if client != sender_conn:
            try:
                client.send(message)
            except:
                client.close()
                clients.remove(client)

def handle_client(conn, addr):
    print(f"[NEW CONNECTION] {addr} connected.")
    clients.append(conn)

    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break

            decrypted_msg = decrypt_message(data)
            print(f"[{addr}] {decrypted_msg}")

            broadcast(data, conn)

        except:
            break

    print(f"[DISCONNECTED] {addr}")
    clients.remove(conn)
    conn.close()

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()

    print(f"[LISTENING] Server running on {HOST}:{PORT}")

    while True:
        conn, addr = server.accept()
        thread = threading.Thread(target=handle_client, args=(conn, addr))
        thread.start()

start_server()