"""
MFM384-C-CE AC Energy Meter register map.
Extracted from MFM384-C-CE_Instruction-Manual.pdf (OP805-V03).

Address convention used by the manual:
  - Input registers : 30000 + offset (float, 2 registers each)
  - Holding registers: 40000 + offset (uint16, 1 register each)
The offset is the raw Modbus address passed to FC03/FC04/FC06/FC10.
"""

# -----------------------------------------------------------------------------
# READ-ONLY INPUT REGISTERS (FC04) - Float, 2 registers each
# -----------------------------------------------------------------------------
MFM384_READ_REGISTERS = {
    # Voltages
    30000: ("Voltage V1N", "V"),
    30002: ("Voltage V2N", "V"),
    30004: ("Voltage V3N", "V"),
    30006: ("Average Voltage L-N", "V"),
    30008: ("Voltage V12", "V"),
    30010: ("Voltage V23", "V"),
    30012: ("Voltage V31", "V"),
    30014: ("Average Voltage L-L", "V"),
    # Currents
    30016: ("Current I1", "A"),
    30018: ("Current I2", "A"),
    30020: ("Current I3", "A"),
    30022: ("Average Current", "A"),
    # Per-phase active power
    30024: ("Active Power kW1", "kW"),
    30026: ("Active Power kW2", "kW"),
    30028: ("Active Power kW3", "kW"),
    # Per-phase apparent power
    30030: ("Apparent Power kVA1", "kVA"),
    30032: ("Apparent Power kVA2", "kVA"),
    30034: ("Apparent Power kVA3", "kVA"),
    # Per-phase reactive power
    30036: ("Reactive Power kVAr1", "kVAr"),
    30038: ("Reactive Power kVAr2", "kVAr"),
    30040: ("Reactive Power kVAr3", "kVAr"),
    # Totals
    30042: ("Total Active Power", "kW"),
    30044: ("Total Apparent Power", "kVA"),
    30046: ("Total Reactive Power", "kVAr"),
    # Power factor
    30048: ("Power Factor PF1", ""),
    30050: ("Power Factor PF2", ""),
    30052: ("Power Factor PF3", ""),
    30054: ("Average Power Factor", ""),
    # Frequency & net energy
    30056: ("Frequency", "Hz"),
    30058: ("Total net kWh", "kWh"),
    30060: ("Total net kVAh", "kVAh"),
    30062: ("Total net kVArh", "kVArh"),
    # Max/Min demand power
    30064: ("Max. Active Power Demand", "kW"),
    30066: ("Min. Active Power Demand", "kW"),
    30068: ("Max. Reactive Power Demand", "kVAr"),
    30070: ("Min. Reactive Power Demand", "kVAr"),
    30072: ("Max. Apparent Power Demand", "kVA"),
    # Status / run hour
    30080: ("Auxiliary Interrupt", ""),
    30082: ("Run Hour", "h"),
    # Per-phase import active energy
    30084: ("kWh Import L1", "kWh"),
    30086: ("kWh Import L2", "kWh"),
    30088: ("kWh Import L3", "kWh"),
    # Per-phase export active energy
    30090: ("kWh Export L1", "kWh"),
    30092: ("kWh Export L2", "kWh"),
    30094: ("kWh Export L3", "kWh"),
    # Total active energy
    30096: ("Total kWh Import", "kWh"),
    30098: ("Total kWh Export", "kWh"),
    # Per-phase import reactive energy
    30100: ("kVArh Import L1", "kVArh"),
    30102: ("kVArh Import L2", "kVArh"),
    30104: ("kVArh Import L3", "kVArh"),
    # Per-phase export reactive energy
    30106: ("kVArh Export L1", "kVArh"),
    30108: ("kVArh Export L2", "kVArh"),
    30110: ("kVArh Export L3", "kVArh"),
    # Total reactive energy
    30112: ("Total kVArh Import", "kVArh"),
    30114: ("Total kVArh Export", "kVArh"),
    # Apparent energy
    30116: ("kVAh L1", "kVAh"),
    30118: ("kVAh L2", "kVAh"),
    30120: ("kVAh L3", "kVAh"),
    30122: ("Neutral Current", "A"),
    # THD (Voltage)
    30124: ("THD Voltage V1N", "%"),
    30126: ("THD Voltage V2N", "%"),
    30128: ("THD Voltage V3N", "%"),
    30130: ("THD Voltage V12", "%"),
    30132: ("THD Voltage V23", "%"),
    30134: ("THD Voltage V31", "%"),
    # THD (Current)
    30136: ("THD Current I1", "%"),
    30138: ("THD Current I2", "%"),
    30140: ("THD Current I3", "%"),
    # Phase sequence
    30700: ("Phase Sequence", ""),  # 0=Invalid, 1=Anticlockwise, 2=OK clockwise
    # Existing max/min demand values
    30702: ("Existing Max. Active Power Demand", "kW"),
    30704: ("Existing Min. Active Power Demand", "kW"),
    30706: ("Existing Max. Reactive Power Demand", "kVAr"),
    30708: ("Existing Min. Reactive Power Demand", "kVAr"),
    30710: ("Existing Max. Apparent Power Demand", "kVA"),
    30712: ("Existing Max. I1 Demand", "A"),
    30714: ("Existing Max. I2 Demand", "A"),
    30716: ("Existing Max. I3 Demand", "A"),
    30718: ("Existing Max. Average Current Demand", "A"),
}

# Registers that are single uint16 (not float) despite being input registers
MFM384_INPUT_UINT16 = {30080, 30700}

# -----------------------------------------------------------------------------
# READ/WRITE HOLDING REGISTERS (FC03 / FC06 / FC10) - Integer, 1 register each
# -----------------------------------------------------------------------------
MFM384_WRITE_REGISTERS = {
    # Configuration
    40000: ("RW", "Password", "UINT16", "", "0..9998"),
    40001: ("RW", "Network Selection", "UINT16", "", "0=3P4W,1=3P3W,2=1P2W-P1,3=1P2W-P2,4=1P2W-P3"),
    40002: ("RW", "CT Secondary", "UINT16", "A", "1 or 5"),
    40003: ("RW", "CT Primary", "UINT16", "A", "1/5..10000"),
    40004: ("RW", "PT Secondary", "UINT16", "V", "100..500"),
    40005: ("RW", "PT Primary", "UINT16", "V", "100..500000"),
    40007: ("RW", "Slave ID", "UINT16", "", "1..255"),
    40008: ("RW", "Baud Rate", "UINT16", "bps", "0=300,1=600,2=1200,3=2400,4=4800,5=9600,6=19200"),
    40009: ("RW", "Parity", "UINT16", "", "0=None,1=Odd,2=Even"),
    40010: ("RW", "Stop Bit", "UINT16", "", "1 or 2"),
    40011: ("RW", "Backlight OFF", "UINT16", "sec", "0..7200"),
    40015: ("RW", "Auto Mode Pages", "UINT16", "", "0=No,1=Yes"),
    # Page sequence (40016-40032, 40054-40060)
    40016: ("RW", "Page Address Sequence 1", "UINT16", "", "1..21"),
    40017: ("RW", "Page Address Sequence 2", "UINT16", "", "1..21"),
    40018: ("RW", "Page Address Sequence 3", "UINT16", "", "1..21"),
    40019: ("RW", "Page Address Sequence 4", "UINT16", "", "1..21"),
    40020: ("RW", "Page Address Sequence 5", "UINT16", "", "1..21"),
    40021: ("RW", "Page Address Sequence 6", "UINT16", "", "1..21"),
    40022: ("RW", "Page Address Sequence 7", "UINT16", "", "1..21"),
    40023: ("RW", "Page Address Sequence 8", "UINT16", "", "1..21"),
    40024: ("RW", "Page Address Sequence 9", "UINT16", "", "1..21"),
    40025: ("RW", "Page Address Sequence 10", "UINT16", "", "1..21"),
    40026: ("RW", "Page Address Sequence 11", "UINT16", "", "1..21"),
    40027: ("RW", "Page Address Sequence 12", "UINT16", "", "1..21"),
    40028: ("RW", "Page Address Sequence 13", "UINT16", "", "1..21"),
    40029: ("RW", "Page Address Sequence 14", "UINT16", "", "1..21"),
    40030: ("RW", "Page Address Sequence 15", "UINT16", "", "1..21"),
    40031: ("RW", "Page Address Sequence 16", "UINT16", "", "1..21"),
    40032: ("RW", "Page Address Sequence 17", "UINT16", "", "1..21"),
    40054: ("RW", "Page Address Sequence 18", "UINT16", "", "1..21"),
    40055: ("RW", "Page Address Sequence 19", "UINT16", "", "1..21"),
    40057: ("RW", "Pulse Duration", "UINT16", "sec", "0.1..2.0"),
    40058: ("RW", "Pulse Weight", "UINT16", "kWh", "0.01..99.99"),
    40059: ("RW", "Page Address Sequence 20", "UINT16", "", "1..21"),
    40060: ("RW", "Page Address Sequence 21", "UINT16", "", "1..21"),
    40070: ("RW", "Change Endianness", "UINT16", "", "0=Mid-Little(CDAB),1=Big(ABCD)"),
    # Demand settings
    40034: ("RW", "Demand Interval Method", "UINT16", "", "0=Sliding,1=Fixed"),
    40035: ("RW", "Demand Interval Duration", "UINT16", "min", "1..30"),
    40036: ("RW", "Demand Interval Length", "UINT16", "min", "1..30"),
    # Write-only reset commands
    40012: ("WO", "Factory Default", "UINT16", "", "Write 1"),
    40013: ("WO", "Reset Active Energy", "UINT16", "", "Write 1"),
    40014: ("WO", "Reset Apparent Energy", "UINT16", "", "Write 1"),
    40037: ("WO", "Reset Max Active Power Demand", "UINT16", "", "Write 1"),
    40038: ("WO", "Reset Min Active Power Demand", "UINT16", "", "Write 1"),
    40039: ("WO", "Reset Max Reactive Power Demand", "UINT16", "", "Write 1"),
    40040: ("WO", "Reset Min Reactive Power Demand", "UINT16", "", "Write 1"),
    40041: ("WO", "Reset Max Apparent Power Demand", "UINT16", "", "Write 1"),
    40042: ("WO", "Reset Run Hour", "UINT16", "", "Write 1"),
    40043: ("WO", "Reset Auxiliary Interrupt", "UINT16", "", "Write 1"),
    40064: ("WO", "Reset Max Current", "UINT16", "", "Write 1"),
}

# -----------------------------------------------------------------------------
# VALUE MAPS FOR DROPDOWN CONFIG EDITORS
# -----------------------------------------------------------------------------
MFM384_NETWORK_OPTIONS = {
    "3P-4W": 0,
    "3P-3W": 1,
    "1P-2W P1": 2,
    "1P-2W P2": 3,
    "1P-2W P3": 4,
}

MFM384_CT_SECONDARY_OPTIONS = {
    "1A": 1,
    "5A": 5,
}

MFM384_BAUD_OPTIONS = {
    "300": 0,
    "600": 1,
    "1200": 2,
    "2400": 3,
    "4800": 4,
    "9600": 5,
    "19200": 6,
}

MFM384_PARITY_OPTIONS = {
    "None": 0,
    "Odd": 1,
    "Even": 2,
}

MFM384_STOPBIT_OPTIONS = {
    "1": 1,
    "2": 2,
}

MFM384_YESNO_OPTIONS = {
    "No": 0,
    "Yes": 1,
}

MFM384_ENDIAN_OPTIONS = {
    "Mid-Little (CDAB)": 0,
    "Big (ABCD)": 1,
}

MFM384_DEMAND_METHOD_OPTIONS = {
    "Sliding": 0,
    "Fixed": 1,
}

MFM384_CFG_OPTIONS = {
    40001: MFM384_NETWORK_OPTIONS,
    40002: MFM384_CT_SECONDARY_OPTIONS,
    40008: MFM384_BAUD_OPTIONS,
    40009: MFM384_PARITY_OPTIONS,
    40010: MFM384_STOPBIT_OPTIONS,
    40015: MFM384_YESNO_OPTIONS,
    40034: MFM384_DEMAND_METHOD_OPTIONS,
    40070: MFM384_ENDIAN_OPTIONS,
}

MFM384_VALUE_LABELS = {
    40001: {v: k for k, v in MFM384_NETWORK_OPTIONS.items()},
    40002: {v: k for k, v in MFM384_CT_SECONDARY_OPTIONS.items()},
    40008: {v: k for k, v in MFM384_BAUD_OPTIONS.items()},
    40009: {v: k for k, v in MFM384_PARITY_OPTIONS.items()},
    40010: {v: k for k, v in MFM384_STOPBIT_OPTIONS.items()},
    40015: {v: k for k, v in MFM384_YESNO_OPTIONS.items()},
    40034: {v: k for k, v in MFM384_DEMAND_METHOD_OPTIONS.items()},
    40070: {v: k for k, v in MFM384_ENDIAN_OPTIONS.items()},
}

# -----------------------------------------------------------------------------
# DASHBOARD HIGHLIGHTS (subset shown as cards)
# -----------------------------------------------------------------------------
MFM384_DASH_CARDS = [
    ("Voltage V1N", "V1N", "V"),
    ("Voltage V2N", "V2N", "V"),
    ("Voltage V3N", "V3N", "V"),
    ("Average Voltage L-L", "VLL", "V"),
    ("Current I1", "I1", "A"),
    ("Current I2", "I2", "A"),
    ("Current I3", "I3", "A"),
    ("Average Current", "Iavg", "A"),
    ("Total Active Power", "P", "kW"),
    ("Total Apparent Power", "S", "kVA"),
    ("Total Reactive Power", "Q", "kVAr"),
    ("Average Power Factor", "PF", ""),
    ("Frequency", "Freq", "Hz"),
    ("Total kWh Import", "Imp", "kWh"),
    ("Total kWh Export", "Exp", "kWh"),
    ("Run Hour", "RunH", "h"),
]
