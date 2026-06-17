# User Guide

## Requirements

- Windows, Linux, or macOS.
- Python 3.10+ installed.
- `pymodbus` and `pyserial` installed for Modbus support:
  ```bash
  pip install pymodbus pyserial
  ```

## Installation

1. Clone or copy the `ev_charger_dashboard` folder.
2. Open a terminal inside the folder.
3. Run:
   ```bash
   scripts\start.bat
   ```

## Dashboard Controls

### Header

- **IP Address** — target IP for generic connection.
- **Connect** — connect to generic IP.
- **Local Connect** — connect to fixed lab IPs.
- **Disconnect** — clear all data.

### Status Bar

Shows connection status for SECC, SECC LE, and OCPP.

### Tabs

Click any tab to switch device view.

### AC Energy Meter Panel

- **Mode** — Demo, Serial, or TCP.
- **Port / Baud / Parity / Stop Bits** — serial settings.
- **TCP Host / Port** — network Modbus gateway.
- **Slave ID** — Modbus device address.
- **Endianness** — Big (ABCD) or Mid-Little (CDAB).
- **Read Meter** — fetch all input and holding registers.
- **Auto Read** — repeat every 3 seconds.
- **Export CSV / PNG** — save readings.

## Troubleshooting

- If no serial ports appear, click **🔄 Ports** or check the USB adapter.
- If a device shows offline, verify the IP/serial settings and network/cable connection.
- For Modbus errors, check baud rate, parity, stop bits, and slave ID.
