import socket
import threading
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import base64
import os

HOST = '127.0.0.1'
PORT = 5000

# Same key as server
KEY = b'1234567890123456'

def encrypt_message(message):
    iv = os.urandom(16)
    cipher = AES.new(KEY, AES.MODE_CBC, iv)
    encrypted = cipher.encrypt(pad(message.encode(), AES.block_size))
    return base64.b64encode(iv + encrypted)

def receive_messages(client):
    while True:
        try:
            data = client.recv(1024)
            if not data:
                break
            print(f"\n[Encrypted Received]: {data.decode()}")
        except:
            break

def send_messages(client):
    while True:
        message = input()
        encrypted = encrypt_message(message)
        client.send(encrypted)

def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))

    print("[CONNECTED TO SERVER]")

    threading.Thread(target=receive_messages, args=(client,), daemon=True).start()
    send_messages(client)

start_client()