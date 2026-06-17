# Overview

The EV Charger Configuration Dashboard is a local single-page web application backed by a small Python server. It is designed for technicians and engineers who need to inspect and configure multiple EV charger subsystems from one place.

## Supported Workflows

1. **Local Lab Setup**
   - Connect laptop to the charger network.
   - Click **Local Connect** to read SECC, SECC LE, and OCPP configs from fixed IPs.

2. **Generic Device Setup**
   - Enter a target IP.
   - Click **Connect** to query the same endpoints on that IP.

3. **AC Energy Meter**
   - Select Serial or TCP mode.
   - Choose demo mode if no meter is attached.
   - Click **Read Meter** to display voltages, currents, power, energy, and configuration.

## Architecture Summary

- Browser loads `index.html` from `http://localhost:8080`.
- All JavaScript runs in the browser.
- API calls go to the local Python server.
- Python server forwards requests to devices or talks directly to Modbus hardware.
