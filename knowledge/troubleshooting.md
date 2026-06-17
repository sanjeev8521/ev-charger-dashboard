# Troubleshooting

## Server won't start

- Ensure Python 3.10+ is installed.
- Ensure no other process is using port 8080.
- Run from the project root so `src/server/server.py` can resolve paths.

## SECC/SECC LE/OCPP show offline

- Verify the device IP addresses in `src/server/server.py`.
- Check network connectivity with `ping`.
- Ensure the device endpoint paths have not changed.

## AC Meter serial connection fails

- Confirm the correct COM port is selected.
- Verify baud rate, parity, stop bits, and slave ID match the meter.
- Check that the USB-RS485 adapter is recognized by the OS.

## AC Meter values look wrong

- Try switching **Endianness** between Big (ABCD) and Mid-Little (CDAB).
- Verify CT/PT ratios in the Configuration tab.

## Exports don't download

- Ensure data has been loaded first (click Read Meter or Connect).
- Check browser popup/download permissions.
