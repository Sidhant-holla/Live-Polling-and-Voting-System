# Live Polling and Voting System (UDP)

## Problem Statement

Create a real-time polling system where clients submit votes over UDP, and the server aggregates results with basic reliability guarantees.

## Key Features

- **Custom Vote Packet Format** — Votes are packed into a binary struct (`msg_type`, `client_id`, `seq_num`, `vote_id`) using Python's `struct` module.
- **Encryption** — All vote packets are encrypted using Fernet symmetric encryption before transmission.
- **Duplicate Detection** — Server tracks sequence numbers per client to reject duplicate votes.
- **Statistical Loss Analysis** — Server computes and displays packet loss statistics (total, valid, duplicate, loss ratio).
- **Periodic Result Broadcasting** — Server broadcasts live vote tallies to all connected clients every 5 seconds.

## Tech Stack

- **Protocol:** UDP
- **Languages:** Python

## How to Run

### 1. Install dependencies

```bash
pip install cryptography
```

### 2. Start the server

```bash
python server.py
```

### 3. Run client(s)

```bash
python client.py
```

Each client is assigned a unique ID by the server and can vote for one of three candidates. Results are broadcast live to all connected clients.

## Architecture

```
Client                          Server
  |  -- HELLO (UDP) ---------->  |   (assigns client ID)
  |  <-- client_id ----------   |
  |                              |
  |  -- encrypted vote (UDP) ->  |   (decrypt, validate, tally)
  |                              |
  |  <-- broadcast results ---   |   (every 5 seconds)
```
