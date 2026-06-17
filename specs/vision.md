# Vision

## Why this project exists

EV charger commissioning and maintenance requires reading and writing configuration from multiple devices: SECC controllers, OCPP clients, energy meters, insulation monitors, and safety relays. Each device has its own interface, protocol, and tool.

This dashboard unifies those interactions into a single local web application that:

- Runs entirely on the technician's machine.
- Avoids browser CORS issues by proxying device APIs through a local Python server.
- Provides a consistent, professional UI across all device types.
- Supports both live connection and demo mode for development/testing.

## Target Users

- Field technicians configuring EV chargers.
- Engineers testing charger integrations locally.
- Developers extending the dashboard for new hardware.

## Success Criteria

- One-click local connection to known hardware.
- Clear display of device status, configuration, and readings.
- Exportable data for reporting.
- Easy to extend for new device types.
