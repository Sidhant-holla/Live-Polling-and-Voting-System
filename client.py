import socket
import struct
import threading
import time
from cryptography.fernet import Fernet

SERVER_IP = "127.0.0.1"   # change if using another device
VOTE_PORT = 5005

key = b'hHH45OCLySuQoFiVzp5iEZnPuRQcsvvc9yEAhD29NHk='
cipher = Fernet(key)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# ---------------- LISTENER ----------------
def listen_results():
    last = None

    while True:
        try:
            data, _ = sock.recvfrom(1024)
            msg = data.decode()

            if msg != last:
                print("\n[RESULT UPDATE]")
                print(msg)
                last = msg
        except:
            pass

# ---------------- GET CLIENT ID ----------------
time.sleep(1)

sock.sendto(b"HELLO", (SERVER_IP, VOTE_PORT))

try:
    data, _ = sock.recvfrom(1024)
    client_id = int(data.decode())
except:
    print("Server not responding!")
    exit()

print(f"Assigned Client ID: {client_id}")

# ---------------- VOTING ----------------
msg_type = 1
seq_num = 1

print("\nPoll Options")
print("1 Candidate A")
print("2 Candidate B")
print("3 Candidate C")

while True:
    try:
        vote_id = int(input("Enter vote (1/2/3): "))
        if vote_id in [1,2,3]:
            break
        else:
            print("Invalid choice")
    except:
        print("Enter number")

packet = struct.pack('!BIII', msg_type, client_id, seq_num, vote_id)
encrypted_packet = cipher.encrypt(packet)

sock.sendto(encrypted_packet, (SERVER_IP, VOTE_PORT))

print("Vote sent securely!")

threading.Thread(target=listen_results, daemon=True).start()

while True:
    time.sleep(1)