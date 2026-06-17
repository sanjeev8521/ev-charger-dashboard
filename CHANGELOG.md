# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]

### Added
- AC Energy Meter module for MFM384-C-CE via Modbus RTU/TCP.
- `mfm384_registers.py` register map extracted from `MFM384-C-CE_Instruction-Manual.pdf`.
- Demo mode for AC Meter (no hardware required).
- AC Meter dashboard cards, full readings table, config editor, raw JSON/log view.
- CSV and PNG export for AC Meter data.
- Auto-read (3s interval) for AC Meter.

### Changed
- Reorganized repository into Universal Repository Framework structure.
- Moved frontend to `src/app/` and backend to `src/server/`.
- Moved `start.bat` to `scripts/`.
- Fixed generic OCPP frontend URL to point to Swagger endpoint.

### Removed
- Deleted unused root-level files and build artifacts.
- Deleted `__pycache__`, `build/`, `dist/`, and old reference files.

## [Earlier]

- Initial dashboard with SECC, SECC LE, and OCPP tabs.
- Local and generic IP connection modes.
- CSV/PNG export for SECC/SECC LE/OCPP.
