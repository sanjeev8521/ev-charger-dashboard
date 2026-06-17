# Requirements

## Functional Requirements

1. **Dashboard Tabs**
   - SECC Configuration
   - SECC LE Configuration
   - OCPP Configuration
   - AC Energy Meter (MFM384-C-CE)
   - DC Energy Meter (planned)
   - IMD (planned)
   - ELR (planned)
   - RCD (planned)

2. **Connection Modes**
   - Local Connect: fixed IPs for lab setup.
   - Generic Connect: user-entered IP.
   - Serial RS485 for Modbus devices.
   - Modbus TCP for network gateways.
   - Demo Mode: simulated data without hardware.

3. **Live Data**
   - Fetch configuration from REST APIs (SECC, SECC LE, OCPP).
   - Read Modbus registers from AC energy meter.
   - Auto-refresh option for Modbus devices.

4. **Data Display**
   - Filterable configuration tables.
   - Dashboard cards for key electrical values.
   - Raw JSON toggle.
   - Communication log for Modbus transactions.

5. **Export**
   - CSV export for all tabs.
   - PNG download of raw JSON.

6. **Write Support**
   - Edit and write AC energy meter configuration registers.
   - Execute reset commands with confirmation.

## Non-Functional Requirements

- Single-file static frontend (no build step).
- Python 3 standard library + pymodbus backend.
- Cross-platform (Windows primary, Linux/macOS compatible).
- Responsive layout for typical laptop screens.
