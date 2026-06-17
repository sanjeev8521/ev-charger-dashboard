# Lessons Learned

## Modbus Register Extraction

- `pdftotext -layout` produced the cleanest output from the MFM384-C-CE PDF.
- The PDF uses 30000/40000 notation where the offset equals the raw Modbus address.
- Floats occupy two registers; default format is Big Endian (ABCD) with high word in the second register.

## CORS Proxy Pattern

- Browsers block cross-origin requests to devices.
- A local Python proxy solves this without changing device firmware.
- Keep the proxy stateless to avoid connection-management complexity.

## Demo Mode Value

- Demo mode lets developers and testers verify UI behavior without hardware.
- Deterministic demo data makes screenshots and tests reproducible.

## File Organization

- Separating frontend (`src/app/`) and backend (`src/server/`) makes the project easier to navigate.
- Keeping register maps in a dedicated module (`mfm384_registers.py`) centralizes device knowledge.
