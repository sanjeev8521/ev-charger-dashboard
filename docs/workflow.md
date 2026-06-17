# Workflow

## Starting the Dashboard

1. Open a terminal in the project root.
2. Run:
   ```bash
   scripts\start.bat
   ```
3. Open `http://localhost:8080` in a browser.

## Using the SECC / SECC LE / OCPP Tabs

1. Click **Local Connect** for lab IPs or enter an IP and click **Connect**.
2. Wait for the status indicators to update.
3. Switch tabs to view each device's configuration.
4. Use the search box to filter parameters.
5. Click **Export Excel** or **Download PNG** to save data.

## Using the AC Energy Meter Tab

1. Select connection mode:
   - **Demo Mode** — simulated data, no hardware needed.
   - **Serial** — choose COM port, baud, parity, stop bits.
   - **TCP** — enter host and port.
2. Set the **Slave ID** and **Endianness**.
3. Click **Read Meter**.
4. Switch between **Dashboard**, **All Readings**, **Configuration**, and **Raw JSON**.
5. In **Configuration**, edit values or execute reset commands.
6. Enable **Auto Read** to refresh every 3 seconds.

## Stopping the Server

Close the terminal window or press `Ctrl+C`.
