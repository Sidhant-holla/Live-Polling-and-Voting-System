import socket
import struct
import threading
import time
from cryptography.fernet import Fernet

# ---------------- CONFIG ----------------
SERVER_IP = "0.0.0.0"
VOTE_PORT = 5005

key = b'hHH45OCLySuQoFiVzp5iEZnPuRQcsvvc9yEAhD29NHk='
cipher = Fernet(key)

# ---------------- SOCKET ----------------
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
sock.bind((SERVER_IP, VOTE_PORT))

print("Server running on port 5005")

# ---------------- DATA ----------------
vote_tallies = {1:0, 2:0, 3:0}
client_sequences = {}
client_addresses = {}
next_client_id = 1

total_packets = 0
valid_votes = 0
duplicate_votes = 0

print_lock = threading.Lock()

# ---------------- BROADCAST ----------------
def broadcast_results():
    last_sent = None

    while True:
        time.sleep(5)

        message = f"Live Results: {vote_tallies}"

        if message != last_sent:

            for addr in client_addresses:
                try:
                    sock.sendto(message.encode(), addr)
                except:
                    pass

            with print_lock:
                print("\n[BROADCAST]")
                print(message)

                expected = valid_votes + duplicate_votes
                loss = 0 if expected == 0 else (expected - total_packets)/expected

                print("Packet Stats:")
                print("Total:", total_packets)
                print("Valid:", valid_votes)
                print("Duplicate:", duplicate_votes)
                print("Loss:", round(loss,3))

            last_sent = message

threading.Thread(target=broadcast_results, daemon=True).start()

# ---------------- MAIN LOOP ----------------
while True:

    try:
        data, addr = sock.recvfrom(1024)
    except ConnectionResetError:
        continue

    # -------- HELLO --------
    if data.decode(errors="ignore") == "HELLO":

        if addr not in client_addresses:
            client_id = next_client_id
            client_addresses[addr] = client_id
            next_client_id += 1

            with print_lock:
                print(f"[NEW CLIENT] {addr} -> ID {client_id}")
        else:
            client_id = client_addresses[addr]

        sock.sendto(str(client_id).encode(), addr)
        continue

    # -------- DECRYPT --------
    try:
        decrypted = cipher.decrypt(data)
    except:
        with print_lock:
            print("Invalid encrypted packet")
        continue

    if len(decrypted) == 13:

        total_packets += 1

        msg_type, client_id, seq_num, vote_id = struct.unpack('!BIII', decrypted)

        # invalid vote
        if vote_id not in vote_tallies:
            with print_lock:
                print(f"[REJECTED] Invalid vote {vote_id}")
            continue

        # duplicate detection
        if client_id in client_sequences and seq_num <= client_sequences[client_id]:
            duplicate_votes += 1
            with print_lock:
                print(f"[REJECTED] Duplicate vote from {client_id}")
            continue

        # accept vote
        client_sequences[client_id] = seq_num
        vote_tallies[vote_id] += 1
        valid_votes += 1

        with print_lock:
            print(f"[ACCEPTED] Client {client_id} voted {vote_id}")
            print("Tallies:", vote_tallies)