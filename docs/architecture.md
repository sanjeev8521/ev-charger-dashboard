# Architecture

## Component Diagram

```
┌─────────────┐      HTTP       ┌─────────────────┐      HTTP/Modbus     ┌────────────┐
│   Browser   │ ◄──────────────► │  Python Server  │ ◄──────────────────► │   Devices  │
│  (app.js)   │                  │   (server.py)   │                    │            │
└─────────────┘                  └─────────────────┘                    └────────────┘
                                        │
                                        ├──► SECC      (10.20.27.100)
                                        ├──► SECC LE   (10.20.27.101)
                                        ├──► OCPP      (10.20.27.50:3001)
                                        ├──► AC Meter  (Serial/TCP Modbus)
                                        └──► DC/IMD/ELR/RCD  (future)
```

## Server Routing

| Endpoint | Purpose |
|----------|---------|
| `/` | Serves `src/app/index.html` |
| `/api/secc` | Proxy to local SECC config |
| `/api/secc-le` | Proxy to local SECC LE config |
| `/api/ocpp` | Proxy to local OCPP config |
| `/api/connect/<svc>?ip=...` | Generic device proxy |
| `/api/ac-meter/registers` | MFM384 register map metadata |
| `/api/ac-meter/ports` | Serial COM port list |
| `/api/ac-meter/read-all` | Read input + holding registers |
| `/api/ac-meter/read` | Generic Modbus read |
| `/api/ac-meter/write` | Generic Modbus write |

## File Responsibilities

- `src/app/index.html` — markup and tab layout.
- `src/app/js/app.js` — all frontend logic.
- `src/app/css/style.css` — styling.
- `src/server/server.py` — HTTP server, proxy, Modbus client.
- `src/server/mfm384_registers.py` — register definitions and value maps.

## Design Decisions

- **No frontend build step** — simpler deployment and debugging.
- **Python proxy** — bypasses browser CORS when calling device APIs.
- **Stateless Modbus connections** — each request opens and closes the client, making the server robust against hardware disconnects.
