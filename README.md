# Load-Balancing Proxy Server

An HTTP proxy written on raw Python sockets that spreads requests across several web servers. Term project for Introduction to Computer Networks (EE 4020), National Taiwan University, Spring 2025.

## Features

- **Round robin:** alternates new clients between two backends.
- **Sticky sessions:** a `sticky_backend` cookie keeps a client on the same backend.
- **Caching:** saves successful responses to disk and serves repeats without contacting a backend.
- **Error handling:** returns `502 Bad Gateway` when a backend is down and `504 Gateway Timeout` when connecting takes over 3 seconds.
- **Concurrency:** handles each connection in its own thread.

## Run it

Needs Python 3 only, with no extra packages.

```bash
python3 web_server.py      # terminal 1: backends on ports 8001 and 8002
python3 load_balancer.py   # terminal 2: proxy on port 8080
curl -i localhost:8080/helloworld.html
```

Run the `curl` command twice. The proxy prints `Cache Miss`, then `Cache Hit`. Delete `cache/` to start fresh.

## Files

| File | Purpose |
|---|---|
| `load_balancer.py` | The load-balancing proxy |
| `web_server.py` | Runs the two backend servers |
| `proxy_server.py` | Earlier single-backend proxy |
| `PA/` | Separate backend scripts and test pages |

## Limitations

Requests are read in a single 4 KB chunk, and cached pages never expire.
