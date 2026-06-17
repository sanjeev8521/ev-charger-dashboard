# CLAUDE.md — AI Instructions for EV Charger Dashboard

## Project Overview

This is a browser-based dashboard for local EV charger configuration. It runs a small Python HTTP server that serves static files and proxies API calls to local devices to avoid CORS issues.

## Repository Layout

```
ev_charger_dashboard/
├── src/app/        index.html, css/style.css, js/app.js
├── src/server/     server.py, mfm384_registers.py
├── scripts/        start.bat
├── specs/          planning
├── docs/           documentation
├── tests/          tests
├── knowledge/      decisions, lessons learned
├── prompts/        reusable AI prompts
├── data/           data files
└── assets/         images/diagrams
```

## Key Files

| File | Purpose |
|------|---------|
| `src/app/index.html` | Main dashboard markup |
| `src/app/js/app.js` | Frontend logic, tabs, exports, AC Meter |
| `src/app/css/style.css` | Theme and layout |
| `src/server/server.py` | Python proxy + Modbus gateway |
| `src/server/mfm384_registers.py` | MFM384-C-CE register map |
| `scripts/start.bat` | Launch server on Windows |

## How to Run

```bash
scripts\start.bat
```

Server binds to `127.0.0.1:8080`.

## Adding a New Device Tab

1. Add a tab button in `src/app/index.html`.
2. Add a corresponding `tab-panel` section.
3. Add proxy config in `src/server/server.py` (`LOCAL_PROXIES`, `GENERIC_PORTS`, `GENERIC_PATHS`).
4. Add frontend constants in `src/app/js/app.js` (`LOCAL`, `GENERIC`).
5. Add load/render/export logic in `src/app/js/app.js`.
6. Update `README.md`, `docs/architecture.md`, and `CHANGELOG.md`.

## Modbus Notes

- AC Energy Meter uses MFM384-C-CE.
- Input registers are floats (2 registers each) starting at 30000.
- Holding registers are uint16 starting at 40000.
- Default endianness is Big Endian (ABCD) — high word in second register.
- Use `mfm384_registers.py` as the single source of truth for register definitions.

## Coding Style

- Keep changes minimal and focused.
- Follow existing indentation and naming.
- Do not run `git commit`, `git push`, or other git mutations unless explicitly asked.
- Test the server with `scripts\start.bat` or `python src/server/server.py` after changes.
