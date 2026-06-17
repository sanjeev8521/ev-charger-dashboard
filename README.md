# EV Charger Configuration Dashboard

A local web dashboard for configuring and monitoring EV charger components over the local network.

## Purpose

Provides a single-page interface to read live configuration and status from:

- **SECC** (Supply Equipment Communication Controller)
- **SECC LE**
- **OCPP** client
- **AC Energy Meter** — MFM384-C-CE via Modbus RTU/TCP

Planned future modules: DC Energy Meter, IMD, ELR, RCD.

## Quick Start

Run the server:

```bash
scripts\start.bat
```

Open [http://localhost:8080](http://localhost:8080) in your browser.

## Project Structure

```
ev_charger_dashboard/
├── src/
│   ├── app/          # Frontend (HTML/CSS/JS)
│   └── server/       # Python proxy / Modbus server
├── scripts/          # Automation scripts
├── specs/            # Planning documents
├── docs/             # Documentation
├── tests/            # Tests
├── knowledge/        # Lessons learned and decisions
├── prompts/          # Reusable AI prompts
├── data/             # Project data
├── assets/           # Images and diagrams
└── .claude/          # Claude-specific assets
```

## Technology Stack

- **Frontend:** Vanilla HTML5, CSS3, JavaScript (no build step)
- **Backend:** Python 3 `http.server` with urllib-based proxy
- **Communication:** HTTP proxy for REST APIs, pymodbus for Modbus RTU/TCP

## License

Internal project.
