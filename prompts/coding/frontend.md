# Frontend Coding Prompt

When modifying the EV Charger Dashboard frontend:

1. Keep the existing CSS variables and component classes.
2. Use vanilla JavaScript only — no frameworks.
3. Add new device tabs by following the SECC/OCPP/AC Meter pattern.
4. Update event listeners in `init()` or dedicated `init<Device>()` functions.
5. Reuse `toast()`, `flatten()`, `exportCSV()`, and `downloadPNG()` helpers.
6. Ensure mobile layout does not break.
7. Test by running `scripts/start.bat` and refreshing the browser.
