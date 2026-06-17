@echo off
echo Installing EV Charger Dashboard dependencies...
python -m pip install --upgrade pip
python -m pip install pymodbus pyserial
echo Done.
pause
