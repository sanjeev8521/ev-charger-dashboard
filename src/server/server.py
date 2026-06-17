#!/usr/bin/env python3
"""Proxy server for EV Charger Dashboard — supports local + generic IP connect and Modbus RTU/TCP for AC/DC meters."""

import json
import os
import struct
import urllib.request
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

PORT = 8080
DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app'))

LOCAL_PROXIES = {
    '/api/secc': 'http://10.20.27.100/api/system/userconfig',
    '/api/secc-le': 'http://10.20.27.101/api/system/userconfig',
    '/api/ocpp': 'http://10.20.27.50:3001/ocpp-client/config',
}

GENERIC_PORTS = {
    'secc': 3002,
    'secc-le': 3003,
    'ocpp': 3001,
}

GENERIC_PATHS = {
    'secc': '/api/system/userconfig',
    'secc-le': '/api/system/userconfig',
    'ocpp': '/ocpp-client/config',
}

# Modbus support (best-effort; missing on some systems)
try:
    from pymodbus.client import ModbusSerialClient, ModbusTcpClient
    from pymodbus.exceptions import ModbusException
    HAS_PMODBUS = True
except Exception as _e:
    HAS_PMODBUS = False
    print(f'[WARN] pymodbus not available: {_e}')

try:
    import serial.tools.list_ports
    HAS_SERIAL = True
except Exception as _e:
    HAS_SERIAL = False

from mfm384_registers import (
    MFM384_READ_REGISTERS,
    MFM384_WRITE_REGISTERS,
    MFM384_INPUT_UINT16,
    MFM384_CFG_OPTIONS,
    MFM384_VALUE_LABELS,
)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def log_message(self, fmt, *args):
        print(fmt % args)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, PATCH, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def _send_json(self, status, body):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def _read_body_json(self):
        length = int(self.headers.get('Content-Length', 0))
        if not length:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode())

    def _proxy(self, target):
        try:
            req = urllib.request.Request(target, headers={'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                self.send_response(resp.status)
                self.send_header('Content-Type', resp.headers.get('Content-Type', 'application/json'))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(data)
        except Exception as e:
            print(f'Proxy error: {e}')
            self._send_json(502, {'error': str(e)})

    def _decode_float(self, regs, endianness=1):
        """Decode two 16-bit registers into a float.

        MFM384 default Big Endian (ABCD): high word is in the second register.
        endianness=1 -> ABCD (high word second), endianness=0 -> CDAB (high word first).
        """
        if not regs or len(regs) < 2:
            return None
        if endianness == 1:  # ABCD: word order little, byte order big
            b = struct.pack('>HH', regs[1], regs[0])
        else:  # CDAB
            b = struct.pack('>HH', regs[0], regs[1])
        try:
            return struct.unpack('>f', b)[0]
        except Exception:
            return None

    def _modbus_client(self, cfg):
        mode = cfg.get('mode', 'serial')
        if mode == 'demo':
            return None, 'demo'
        if not HAS_PMODBUS:
            raise RuntimeError('pymodbus is not installed on the server')
        if mode == 'tcp':
            host = cfg.get('host', '127.0.0.1')
            port = int(cfg.get('port', 502))
            client = ModbusTcpClient(host=host, port=port, timeout=5)
            if not client.connect():
                raise ConnectionError(f'Could not connect to Modbus TCP {host}:{port}')
            return client, None
        # serial
        parity_map = {'N': 'N', 'None': 'N', 'O': 'O', 'Odd': 'O', 'E': 'E', 'Even': 'E'}
        port = cfg.get('port')
        if not port:
            raise ValueError('Serial port is required')
        client = ModbusSerialClient(
            port=port,
            baudrate=int(cfg.get('baud', 9600)),
            bytesize=int(cfg.get('bytesize', 8)),
            parity=parity_map.get(cfg.get('parity', 'N'), 'N'),
            stopbits=int(cfg.get('stopbits', 1)),
            timeout=float(cfg.get('timeout', 1)),
        )
        if not client.connect():
            raise ConnectionError(f'Could not open serial port {port}')
        return client, None

    def _close_client(self, client):
        if client is not None:
            try:
                client.close()
            except Exception:
                pass

    def _do_modbus_read(self, body):
        try:
            cfg = body or {}
            mode = cfg.get('mode', 'serial')
            slave = int(cfg.get('slave', 1))
            regtype = cfg.get('regtype', 'input')  # input | holding
            start = int(cfg.get('start', 0))
            count = int(cfg.get('count', 1))
            endianness = int(cfg.get('endianness', 1))

            if mode == 'demo':
                return self._demo_read(regtype, start, count, endianness)

            client, _ = self._modbus_client(cfg)
            try:
                if regtype == 'input':
                    result = client.read_input_registers(start, count=count, device_id=slave)
                else:
                    result = client.read_holding_registers(start, count=count, device_id=slave)
                if result.isError():
                    return {'error': f'Modbus error: {result}'}
                return {'registers': result.registers}
            finally:
                self._close_client(client)
        except ModbusException as e:
            return {'error': f'Modbus exception: {e}'}
        except Exception as e:
            return {'error': str(e)}

    def _do_modbus_write(self, body):
        try:
            cfg = body or {}
            mode = cfg.get('mode', 'serial')
            slave = int(cfg.get('slave', 1))
            address = int(cfg['address'])
            value = int(cfg['value'])

            if mode == 'demo':
                return {'success': True, 'demo': True, 'address': address, 'value': value}

            client, _ = self._modbus_client(cfg)
            try:
                result = client.write_register(address, value, device_id=slave)
                if result.isError():
                    return {'error': f'Modbus write error: {result}'}
                return {'success': True, 'address': address, 'value': value}
            finally:
                self._close_client(client)
        except ModbusException as e:
            return {'error': f'Modbus exception: {e}'}
        except Exception as e:
            return {'error': str(e)}

    def _demo_read(self, regtype, start, count, endianness=1):
        """Return realistic demo data when no hardware is attached."""
        import random
        rng = random.Random(42)  # deterministic demo
        regs = []
        if regtype == 'input':
            # Pre-compute realistic float values for known addresses
            demo_floats = {
                30000: 231.5, 30002: 232.1, 30004: 230.8,  # V1N, V2N, V3N
                30006: 231.5,                                # Avg LN
                30008: 401.2, 30010: 402.1, 30012: 399.8,    # V12, V23, V31
                30014: 401.0,                                # Avg LL
                30016: 12.45, 30018: 12.38, 30020: 12.52,    # I1, I2, I3
                30022: 12.45,                                # Avg I
                30024: 2.88, 30026: 2.87, 30028: 2.89,       # kW1-3
                30030: 2.99, 30032: 2.98, 30034: 3.01,       # kVA1-3
                30036: 0.75, 30038: 0.74, 30040: 0.76,       # kVAr1-3
                30042: 8.64,                                 # Total kW
                30044: 8.98,                                 # Total kVA
                30046: 2.25,                                 # Total kVAr
                30048: 0.96, 30050: 0.96, 30052: 0.96,       # PF1-3
                30054: 0.96,                                 # Avg PF
                30056: 50.02,                                # Frequency
                30058: 1247.50,                              # Total net kWh
                30060: 1296.40,                              # Total net kVAh
                30062: 325.10,                               # Total net kVArh
                30080: 0,                                    # Aux interrupt
                30082: 356.5,                                # Run hour
                30084: 1248.0, 30086: 1248.0, 30088: 1248.0, # kWh import per phase
                30090: 0.5, 30092: 0.5, 30094: 0.5,          # kWh export per phase
                30096: 1247.50,                              # Total kWh import
                30098: 1.50,                                 # Total kWh export
                30100: 312.0, 30102: 312.0, 30104: 312.0,    # kVArh import per phase
                30106: 13.0, 30108: 13.0, 30110: 13.0,       # kVArh export per phase
                30112: 936.0,                                # Total kVArh import
                30114: 39.0,                                 # Total kVArh export
                30116: 1248.0, 30118: 1248.0, 30120: 1248.0, # kVAh per phase
                30122: 0.05,                                 # Neutral current
                30124: 2.1, 30126: 2.3, 30128: 2.2,          # THD V
                30130: 1.9, 30132: 2.0, 30134: 2.1,          # THD VLL
                30136: 3.5, 30138: 3.4, 30140: 3.6,          # THD I
                30700: 2,                                    # Phase sequence OK
            }
            # Build full input register array (offsets 0..123)
            full_regs = []
            for full_addr in range(30000, 30124):
                if full_addr in MFM384_INPUT_UINT16:
                    full_regs.append(int(demo_floats.get(full_addr, rng.randint(0, 5))))
                elif full_addr % 2 == 0:
                    val = demo_floats.get(full_addr, rng.uniform(0, 100))
                    b = struct.pack('>f', float(val))
                    if endianness == 1:  # ABCD: high word second
                        full_regs.append((b[2] << 8) | b[3])   # low word
                        full_regs.append((b[0] << 8) | b[1])   # high word
                    else:  # CDAB
                        full_regs.append((b[0] << 8) | b[1])
                        full_regs.append((b[2] << 8) | b[3])
            regs = full_regs[start:start + count]
        else:
            for addr in range(start, start + count):
                full_addr = 40000 + addr
                if full_addr in MFM384_WRITE_REGISTERS:
                    access, name, fmt, unit, range_desc = MFM384_WRITE_REGISTERS[full_addr]
                    defaults = {
                        40000: 0, 40001: 0, 40002: 5, 40003: 100,
                        40004: 350, 40005: 350, 40007: 1, 40008: 5,
                        40009: 0, 40010: 1, 40011: 0, 40015: 1,
                        40034: 0, 40035: 15, 40036: 1, 40070: 1,
                    }
                    if full_addr in defaults:
                        regs.append(defaults[full_addr])
                    elif 40016 <= full_addr <= 40032 or full_addr in (40054, 40055, 40059, 40060):
                        regs.append(full_addr - 40015)
                    else:
                        regs.append(0)
                else:
                    regs.append(0)
        return {'registers': regs, 'demo': True}

    def _list_serial_ports(self):
        if not HAS_SERIAL:
            return {'ports': []}
        ports = []
        for p in serial.tools.list_ports.comports():
            ports.append({'device': p.device, 'description': p.description})
        return {'ports': ports}

    def _mfm_read_all(self, body):
        """Read all input registers and holding config in one call."""
        try:
            cfg = body or {}
            mode = cfg.get('mode', 'serial')
            slave = int(cfg.get('slave', 1))
            endianness = int(cfg.get('endianness', 1))

            if mode == 'demo':
                input_result = self._demo_read('input', 0, 124, endianness)
                holding_result = self._demo_read('holding', 0, 71, endianness)
            else:
                client, _ = self._modbus_client(cfg)
                try:
                    # Read input registers 0-123 (30000-30123)
                    res1 = client.read_input_registers(0, count=124, device_id=slave)
                    if res1.isError():
                        return {'error': f'Input register read error: {res1}'}
                    # Read holding registers 0-70 (40000-40070)
                    res2 = client.read_holding_registers(0, count=71, device_id=slave)
                    if res2.isError():
                        return {'error': f'Holding register read error: {res2}'}
                    input_result = {'registers': res1.registers}
                    holding_result = {'registers': res2.registers}
                finally:
                    self._close_client(client)

            input_values = self._parse_mfm_input(input_result.get('registers', []), endianness)
            holding_values = self._parse_mfm_holding(holding_result.get('registers', []))
            return {
                'input': input_values,
                'holding': holding_values,
                'demo': input_result.get('demo', False),
            }
        except ModbusException as e:
            return {'error': f'Modbus exception: {e}'}
        except Exception as e:
            return {'error': str(e)}

    def _parse_mfm_input(self, regs, endianness=1):
        values = []
        for addr, (name, unit) in sorted(MFM384_READ_REGISTERS.items()):
            offset = addr - 30000
            if addr in MFM384_INPUT_UINT16:
                if offset < len(regs):
                    val = regs[offset]
                    text = {30080: {0: 'Off', 1: 'On'}.get(val, str(val)),
                            30700: {0: 'Invalid', 1: 'Anticlockwise', 2: 'Clockwise'}.get(val, str(val))}.get(addr, str(val))
                    values.append({'address': addr, 'name': name, 'value': val, 'text': text, 'unit': unit, 'type': 'uint16'})
            else:
                if offset + 1 < len(regs):
                    fval = self._decode_float(regs[offset:offset + 2], endianness)
                    values.append({'address': addr, 'name': name, 'value': fval, 'text': self._fmt_float(fval), 'unit': unit, 'type': 'float'})
        return values

    def _parse_mfm_holding(self, regs):
        values = []
        for addr in sorted(MFM384_WRITE_REGISTERS.keys()):
            access, name, fmt, unit, range_desc = MFM384_WRITE_REGISTERS[addr]
            offset = addr - 40000
            if offset < len(regs):
                val = regs[offset]
                text = self._fmt_holding_value(addr, val)
                values.append({
                    'address': addr,
                    'name': name,
                    'value': val,
                    'text': text,
                    'unit': unit,
                    'access': access,
                    'range': range_desc,
                })
        return values

    def _fmt_float(self, v):
        if v is None:
            return '—'
        if abs(v) >= 1000:
            return f'{v:,.2f}'
        if abs(v) >= 1:
            return f'{v:.2f}'
        return f'{v:.4f}'

    def _fmt_holding_value(self, addr, val):
        label_map = MFM384_VALUE_LABELS.get(addr)
        if label_map and val in label_map:
            return label_map[val]
        return str(val)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        # Local connect (fixed IPs)
        if path in LOCAL_PROXIES:
            print(f'[LOCAL] {path} -> {LOCAL_PROXIES[path]}')
            self._proxy(LOCAL_PROXIES[path])
            return

        # Generic connect (user-entered IP)
        if path.startswith('/api/connect/'):
            service = path.replace('/api/connect/', '')
            if service in GENERIC_PORTS and 'ip' in query:
                ip = query['ip'][0]
                port = GENERIC_PORTS[service]
                api_path = GENERIC_PATHS[service]
                target = f"http://{ip}:{port}{api_path}"
                print(f'[GENERIC] {path}?ip={ip} -> {target}')
                self._proxy(target)
                return

        # AC Meter register map metadata
        if path == '/api/ac-meter/registers':
            self._send_json(200, {
                'read': {str(k): {'name': v[0], 'unit': v[1]} for k, v in MFM384_READ_REGISTERS.items()},
                'write': {str(k): {'name': v[1], 'access': v[0], 'unit': v[3], 'range': v[4]} for k, v in MFM384_WRITE_REGISTERS.items()},
                'options': {str(k): v for k, v in MFM384_CFG_OPTIONS.items()},
                'has_pymodbus': HAS_PMODBUS,
                'has_serial': HAS_SERIAL,
            })
            return

        # Serial port list
        if path == '/api/ac-meter/ports':
            self._send_json(200, self._list_serial_ports())
            return

        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == '/api/ac-meter/read':
            body = self._read_body_json()
            result = self._do_modbus_read(body)
            self._send_json(200 if 'error' not in result else 502, result)
            return

        if path == '/api/ac-meter/write':
            body = self._read_body_json()
            result = self._do_modbus_write(body)
            self._send_json(200 if 'error' not in result else 502, result)
            return

        if path == '/api/ac-meter/read-all':
            body = self._read_body_json()
            result = self._mfm_read_all(body)
            self._send_json(200 if 'error' not in result else 502, result)
            return

        self._send_json(404, {'error': 'Not found'})


if __name__ == '__main__':
    print('=' * 50)
    print(' EV Charger Dashboard running at:')
    print(f' http://localhost:{PORT}')
    print('=' * 50)
    print(' Press Ctrl+C to stop')
    HTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
