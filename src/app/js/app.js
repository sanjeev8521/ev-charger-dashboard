/**
 * EV Charger Local Configuration Dashboard
 */

const $ = (sel, el = document) => el.querySelector(sel);
const $$ = (sel, el = document) => Array.from(el.querySelectorAll(sel));

const LOCAL = {
    secc: { label: 'SECC', proxy: '/api/secc', frontend: 'http://10.20.27.100/#/configurations' },
    'secc-le': { label: 'SECC LE', proxy: '/api/secc-le', frontend: 'http://10.20.27.101/#/configurations' },
    ocpp: { label: 'OCPP', proxy: '/api/ocpp', frontend: 'http://10.20.27.50:3001/swagger/#/OCPP%20client/get_ocpp_client_config' },
};

const GENERIC = {
    secc: { label: 'SECC', port: 3002, path: '/api/system/userconfig', frontendPath: '/#/configurations' },
    'secc-le': { label: 'SECC LE', port: 3003, path: '/api/system/userconfig', frontendPath: '/#/configurations' },
    ocpp: { label: 'OCPP', port: 3001, path: '/ocpp-client/config', frontendPath: '/swagger/#/OCPP%20client/get_ocpp_client_config' },
};

const state = {
    connected: false,
    data: { secc: null, 'secc-le': null, ocpp: null },
};

function toast(msg, type = 'success') {
    const c = $('#toastContainer');
    const el = document.createElement('div');
    el.className = `toast ${type}`;
    el.textContent = msg;
    c.appendChild(el);
    setTimeout(() => el.remove(), 3500);
}

function fmt(v) {
    if (v == null) return '—';
    if (typeof v === 'boolean') return v ? '✅ True' : '❌ False';
    if (Array.isArray(v)) return v.length ? v.join(', ') : '[]';
    if (typeof v === 'object') return JSON.stringify(v);
    return String(v);
}

function flatten(obj, prefix = '', out = {}) {
    for (const [k, v] of Object.entries(obj)) {
        const key = prefix ? `${prefix}.${k}` : k;
        if (v !== null && typeof v === 'object' && !Array.isArray(v)) flatten(v, key, out);
        else out[key] = v;
    }
    return out;
}

async function fetchLocal(type) {
    const cfg = LOCAL[type];
    setStatus(type, 'connecting');
    $(`#endpoint-${type}`).textContent = cfg.proxy;
    $(`#url${cfg.label.replace(/\s/g, '')}`).textContent = cfg.frontend;

    const res = await fetch(cfg.proxy, {
        method: 'GET',
        headers: { 'Accept': 'application/json' },
    });
    if (!res.ok) {
        const text = await res.text();
        let err = `HTTP ${res.status}`;
        try { const j = JSON.parse(text); if (j.error) err = j.error; } catch (_) {}
        throw new Error(err);
    }
    return await res.json();
}

async function fetchGeneric(type, ip) {
    const cfg = GENERIC[type];
    setStatus(type, 'connecting');
    $(`#endpoint-${type}`).textContent = `/api/connect/${type}?ip=${ip}`;
    $(`#url${cfg.label.replace(/\s/g, '')}`).textContent = `http://${ip}:${cfg.port}${cfg.frontendPath}`;

    const res = await fetch(`/api/connect/${type}?ip=${ip}`, {
        method: 'GET',
        headers: { 'Accept': 'application/json' },
    });
    if (!res.ok) {
        const text = await res.text();
        let err = `HTTP ${res.status}`;
        try { const j = JSON.parse(text); if (j.error) err = j.error; } catch (_) {}
        throw new Error(err);
    }
    return await res.json();
}

function showData(type, data) {
    state.data[type] = data;
    renderTable(type, data);
    renderRaw(type, data);
    setStatus(type, 'online');
    $(`#status${LOCAL[type].label.replace(/\s/g, '')}`).classList.add('live');
}

async function loadLocal(type) {
    try {
        const data = await fetchLocal(type);
        showData(type, data);
        toast(`${LOCAL[type].label}: connected`);
    } catch (err) {
        console.error(err);
        state.data[type] = null;
        renderError(type, err.message);
        setStatus(type, 'offline');
        toast(`${LOCAL[type].label}: ${err.message}`, 'error');
    }
}

async function loadGeneric(type, ip) {
    try {
        const data = await fetchGeneric(type, ip);
        showData(type, data);
        toast(`${GENERIC[type].label}: connected`);
    } catch (err) {
        console.error(err);
        state.data[type] = null;
        renderError(type, err.message);
        setStatus(type, 'offline');
        toast(`${GENERIC[type].label}: ${err.message}`, 'error');
    }
}

async function onGenericConnect() {
    const ip = $('#ipAddress').value.trim();
    if (!ip) { $('#ipAddress').focus(); toast('Enter IP address', 'warn'); return; }
    state.connected = true;
    toast(`Connecting to ${ip}...`);
    await Promise.all([
        loadGeneric('secc', ip),
        loadGeneric('secc-le', ip),
        loadGeneric('ocpp', ip),
    ]);
    updateBadge();
    updateTime();
    toast('Connected');
}

async function onLocalConnect() {
    state.connected = true;
    toast('Connecting to local setup...');
    await Promise.all([
        loadLocal('secc'),
        loadLocal('secc-le'),
        loadLocal('ocpp'),
    ]);
    updateBadge();
    updateTime();
    toast('Connected');
}

function onDisconnect() {
    state.connected = false;
    state.data = { secc: null, 'secc-le': null, ocpp: null };

    ['secc', 'secc-le', 'ocpp'].forEach(type => {
        const cfg = LOCAL[type];
        const label = cfg.label.replace(/\s/g, '');

        // Reset table
        const tbody = $(`#table-${type} tbody`);
        tbody.innerHTML = '<tr class="empty-row"><td colspan="2">Disconnected — click Local Connect to load data</td></tr>';

        // Reset raw
        $(`#raw-${type} code`).textContent = '// Disconnected';

        // Reset status
        setStatus(type, 'offline');
        $(`#status${label}`).classList.remove('live');

        // Reset endpoint display
        $(`#endpoint-${type}`).textContent = '—';
        $(`#url${label}`).textContent = '—';
    });

    updateBadge();
    toast('Disconnected');
}

function updateBadge() {
    const el = $('#liveIndicator');
    if (!state.connected) {
        el.textContent = '○ IDLE';
        el.classList.remove('live-active');
        return;
    }
    const any = ['secc', 'secc-le', 'ocpp'].some(t =>
        $(`#status${LOCAL[t].label.replace(/\s/g, '')}`).classList.contains('live')
    );
    el.textContent = any ? '● LIVE' : '○ OFFLINE';
    el.classList.toggle('live-active', any);
}

function updateTime() {
    $('#lastUpdated').textContent = 'Last updated: ' + new Date().toLocaleTimeString();
}

function renderTable(type, data) {
    const flat = flatten(data);
    const tbody = $(`#table-${type} tbody`);
    const fv = ($(`input[data-target="${type}"]`)?.value || '').toLowerCase();
    tbody.innerHTML = '';
    let n = 0;
    for (const [k, v] of Object.entries(flat)) {
        const m = !fv || k.toLowerCase().includes(fv) || String(v).toLowerCase().includes(fv);
        const tr = document.createElement('tr');
        if (!m) tr.classList.add('hidden'); else n++;
        tr.innerHTML = `<td>${k}</td><td>${fmt(v)}</td>`;
        tbody.appendChild(tr);
    }
    if (!n) tbody.innerHTML = '<tr class="empty-row"><td colspan="2">No match</td></tr>';
}

function renderRaw(type, data) {
    $(`#raw-${type} code`).textContent = JSON.stringify(data, null, 2);
}

function renderError(type, message) {
    const tbody = $(`#table-${type} tbody`);
    tbody.innerHTML = `<tr class="error-row"><td colspan="2">⚠️ Failed to load: ${message}</td></tr>`;
    $(`#raw-${type} code`).textContent = `// Error: ${message}`;
}

function setStatus(type, s) {
    const el = $(`#status${LOCAL[type].label.replace(/\s/g, '')}`);
    el.classList.remove('online', 'offline', 'connecting');
    el.classList.add(s);
}

function init() {
    $$('.tab-btn').forEach(b => b.addEventListener('click', () => {
        $$('.tab-btn').forEach(x => x.classList.remove('active'));
        $$('.tab-panel').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        $(`#panel-${b.dataset.tab}`).classList.add('active');
    }));

    $$('.filter-input').forEach(i => i.addEventListener('input', () => {
        const d = state.data[i.dataset.target];
        if (d) renderTable(i.dataset.target, d);
    }));

    $$('.btn-toggle').forEach(b => b.addEventListener('click', () => {
        const el = $(`#${b.dataset.toggle}`);
        const h = el.hasAttribute('hidden');
        el.toggleAttribute('hidden', !h);
        b.textContent = h ? 'Hide' : 'Show';
    }));

    $$('.btn-refresh').forEach(b => b.addEventListener('click', () => {
        if (!state.connected) { toast('Click Connect or Local Connect first', 'warn'); return; }
        loadLocal(b.dataset.refresh);
    }));

    $$('.btn-export').forEach(b => b.addEventListener('click', () => exportCSV(b.dataset.export)));
    $$('.btn-png').forEach(b => b.addEventListener('click', () => downloadPNG(b.dataset.png)));

    $('#connectBtn').addEventListener('click', onGenericConnect);
    $('#localConnectBtn').addEventListener('click', onLocalConnect);
    $('#disconnectBtn').addEventListener('click', onDisconnect);
    $('#ipAddress').addEventListener('keydown', e => { if (e.key === 'Enter') onGenericConnect(); });
}

function exportCSV(type) {
    const data = state.data[type];
    if (!data) { toast('No data to export. Connect first.', 'warn'); return; }
    const flat = flatten(data);
    let csv = 'Parameter,Value\n';
    for (const [k, v] of Object.entries(flat)) {
        const key = `"${String(k).replace(/"/g, '""')}"`;
        const val = `"${String(v).replace(/"/g, '""')}"`;
        csv += `${key},${val}\n`;
    }
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${type}_config_${new Date().toISOString().slice(0,10)}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast('Excel (CSV) downloaded');
}

function downloadPNG(type) {
    const data = state.data[type];
    if (!data) { toast('No data to download. Connect first.', 'warn'); return; }
    const text = JSON.stringify(data, null, 2);
    const lines = text.split('\n');
    const lineHeight = 22;
    const padding = 24;
    const width = 900;
    const height = Math.max(400, lines.length * lineHeight + padding * 2);

    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext('2d');

    // Background
    ctx.fillStyle = '#0b1220';
    ctx.fillRect(0, 0, width, height);

    // Title
    ctx.fillStyle = '#0ea5e9';
    ctx.font = 'bold 16px "Segoe UI", monospace';
    ctx.fillText(`${type.toUpperCase()} Configuration — ${new Date().toLocaleString()}`, padding, padding);

    // JSON text
    ctx.fillStyle = '#a5b4fc';
    ctx.font = '13px "Fira Code", "Consolas", monospace';
    lines.forEach((line, i) => {
        ctx.fillText(line, padding, padding + 28 + i * lineHeight);
    });

    // Border
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 2;
    ctx.strokeRect(4, 4, width - 8, height - 8);

    const a = document.createElement('a');
    a.href = canvas.toDataURL('image/png');
    a.download = `${type}_config_${new Date().toISOString().slice(0,10)}.png`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    toast('PNG downloaded');
}

init();

/* ─── AC Energy Meter (MFM384-C-CE) ─── */

const acState = {
    connected: false,
    data: null,
    autoTimer: null,
    registerMeta: { read: {}, write: {}, options: {} },
    log: [],
};

const AC_DASH_CARDS = [
    ['Voltage V1N', 'V1N', 'V'],
    ['Voltage V2N', 'V2N', 'V'],
    ['Voltage V3N', 'V3N', 'V'],
    ['Average Voltage L-L', 'VLL', 'V'],
    ['Current I1', 'I1', 'A'],
    ['Current I2', 'I2', 'A'],
    ['Current I3', 'I3', 'A'],
    ['Average Current', 'Iavg', 'A'],
    ['Total Active Power', 'P', 'kW'],
    ['Total Apparent Power', 'S', 'kVA'],
    ['Total Reactive Power', 'Q', 'kVAr'],
    ['Average Power Factor', 'PF', ''],
    ['Frequency', 'Freq', 'Hz'],
    ['Total kWh Import', 'Imp', 'kWh'],
    ['Total kWh Export', 'Exp', 'kWh'],
    ['Run Hour', 'RunH', 'h'],
];

function acLog(msg, type = 'info') {
    const ts = new Date().toLocaleTimeString();
    acState.log.push(`<span class="log-${type}">[${ts}] ${msg}</span>`);
    if (acState.log.length > 200) acState.log.shift();
    const el = $('#acLog');
    if (el) el.innerHTML = acState.log.join('\n');
}

function acGetConnectionCfg() {
    const mode = $('#acMode').value;
    const cfg = {
        mode,
        slave: parseInt($('#acSlave').value, 10) || 1,
        endianness: parseInt($('#acEndian').value, 10),
    };
    if (mode === 'serial') {
        cfg.port = $('#acPort').value;
        cfg.baud = parseInt($('#acBaud').value, 10);
        cfg.parity = $('#acParity').value;
        cfg.stopbits = parseInt($('#acStopbits').value, 10);
    } else if (mode === 'tcp') {
        cfg.host = $('#acTcpHost').value.trim();
        cfg.port = parseInt($('#acTcpPort').value, 10) || 502;
    }
    return cfg;
}

function acSetStatus(status, text) {
    const el = $('#acStatus');
    const txt = $('#acStatusText');
    el.classList.remove('online', 'offline');
    el.classList.add(status);
    txt.textContent = text;
}

async function acRefreshPorts() {
    try {
        const res = await fetch('/api/ac-meter/ports');
        const data = await res.json();
        const sel = $('#acPort');
        const current = sel.value;
        sel.innerHTML = '';
        if (!data.ports || !data.ports.length) {
            const opt = document.createElement('option');
            opt.value = ''; opt.textContent = 'No ports found';
            sel.appendChild(opt);
        } else {
            data.ports.forEach(p => {
                const opt = document.createElement('option');
                opt.value = p.device;
                opt.textContent = `${p.device} — ${p.description}`;
                sel.appendChild(opt);
            });
        }
        if (current) sel.value = current;
        acLog(`Found ${(data.ports || []).length} serial port(s)`, 'info');
    } catch (e) {
        acLog(`Port refresh failed: ${e.message}`, 'err');
    }
}

async function acLoadRegisters() {
    try {
        const res = await fetch('/api/ac-meter/registers');
        acState.registerMeta = await res.json();
        acRenderConfigSkeleton();
    } catch (e) {
        acLog(`Register map load failed: ${e.message}`, 'err');
    }
}

function acRenderConfigSkeleton() {
    const grid = $('#acConfigGrid');
    if (!grid) return;
    grid.innerHTML = '';
    const write = acState.registerMeta.write || {};
    const options = acState.registerMeta.options || {};
    Object.keys(write).sort((a, b) => parseInt(a) - parseInt(b)).forEach(addrStr => {
        const addr = parseInt(addrStr);
        const meta = write[addrStr];
        const item = document.createElement('div');
        item.className = `ac-config-item ${meta.access === 'WO' ? 'wo' : 'rw'}`;
        item.dataset.addr = addr;
        item.innerHTML = `
            <div class="cfg-name">${meta.name} <span style="opacity:.6">(${addr})</span></div>
            <div class="cfg-current" id="ac-cur-${addr}">—</div>
            <div class="cfg-input-row">
                ${options[addrStr]
                    ? `<select id="ac-in-${addr}"><option value="">—</option>${Object.entries(options[addrStr]).map(([k, v]) => `<option value="${v}">${k}</option>`).join('')}</select>`
                    : `<input type="number" id="ac-in-${addr}" placeholder="new value" min="0" max="65535">`}
                ${meta.access === 'WO'
                    ? `<button class="btn-reset" data-ac-reset="${addr}">Reset</button>`
                    : `<button class="btn-write" data-ac-write="${addr}">Write</button>`}
            </div>
            <div style="font-size:11px;color:var(--text-muted);margin-top:6px">${meta.range}</div>
        `;
        grid.appendChild(item);
    });

    $$('[data-ac-write]').forEach(b => b.addEventListener('click', () => acWriteRegister(parseInt(b.dataset.acWrite))));
    $$('[data-ac-reset]').forEach(b => b.addEventListener('click', () => acWriteRegister(parseInt(b.dataset.acReset), 1, true)));
}

async function acReadMeter() {
    const cfg = acGetConnectionCfg();
    acSetStatus('offline', cfg.mode === 'demo' ? 'Demo reading...' : 'Reading...');
    acLog(`Reading meter (${cfg.mode})...`, 'info');

    try {
        const res = await fetch('/api/ac-meter/read-all', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(cfg),
        });
        const data = await res.json();
        if (data.error) throw new Error(data.error);

        acState.data = data;
        acRender(data);
        acSetStatus('online', cfg.mode === 'demo' ? 'Demo Mode' : 'Connected');
        acLog(`Read OK — ${data.input?.length || 0} input, ${data.holding?.length || 0} holding`, 'rx');
        updateTime();
    } catch (e) {
        acSetStatus('offline', 'Error');
        acLog(`Read failed: ${e.message}`, 'err');
        toast(`AC Meter: ${e.message}`, 'error');
    }
}

function acRender(data) {
    acRenderDashboard(data.input || []);
    acRenderReadings(data.input || []);
    acRenderConfig(data.holding || []);
    acRenderRaw(data);
}

function acRenderDashboard(inputValues) {
    const grid = $('#acDashboardGrid');
    if (!grid) return;
    const map = new Map(inputValues.map(v => [v.name, v]));
    grid.innerHTML = '';
    AC_DASH_CARDS.forEach(([name, short, unit]) => {
        const reading = map.get(name);
        const valText = reading ? reading.text : '—';
        const card = document.createElement('div');
        card.className = 'ac-meter-card';
        card.innerHTML = `
            <div class="card-label">${short}</div>
            <div class="card-value">${valText}${unit ? `<span class="card-unit">${unit}</span>` : ''}</div>
            <div class="card-sub">${name}</div>
        `;
        grid.appendChild(card);
    });
}

function acRenderReadings(inputValues) {
    const tbody = $('#acReadingsTable tbody');
    if (!tbody) return;
    tbody.innerHTML = '';
    if (!inputValues.length) {
        tbody.innerHTML = '<tr class="empty-row"><td colspan="4">No data</td></tr>';
        return;
    }
    inputValues.forEach(v => {
        const tr = document.createElement('tr');
        tr.innerHTML = `<td>${v.address}</td><td>${v.name}</td><td>${v.text}</td><td>${v.unit || ''}</td>`;
        tbody.appendChild(tr);
    });
}

function acRenderConfig(holdingValues) {
    const map = new Map(holdingValues.map(v => [v.address, v]));
    Object.keys(acState.registerMeta.write || {}).forEach(addrStr => {
        const addr = parseInt(addrStr);
        const curEl = $(`#ac-cur-${addr}`);
        if (!curEl) return;
        const v = map.get(addr);
        if (v) {
            curEl.textContent = `${v.text}${v.unit ? ' ' + v.unit : ''} (${v.value})`;
        }
    });
}

function acRenderRaw(data) {
    const pre = $('#acRaw code');
    if (pre) pre.textContent = JSON.stringify(data, null, 2);
}

async function acWriteRegister(addr, value, isReset = false) {
    const cfg = acGetConnectionCfg();
    if (!isReset) {
        const input = $(`#ac-in-${addr}`);
        if (!input || input.value === '') { toast('Enter a value first', 'warn'); return; }
        value = parseInt(input.value, 10);
    }

    const meta = (acState.registerMeta.write || {})[addr];
    const name = meta ? meta.name : `Register ${addr}`;
    if (isReset && !confirm(`Execute reset command "${name}"?`)) return;

    acLog(`Writing ${addr} = ${value} (${name})...`, 'tx');
    try {
        const res = await fetch('/api/ac-meter/write', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ ...cfg, address: addr - 40000, value }),
        });
        const data = await res.json();
        if (data.error) throw new Error(data.error);
        acLog(`Write OK ${addr}=${value}`, 'rx');
        toast(`${name} written`);
        // Refresh holding registers after a short delay
        setTimeout(acReadMeter, 500);
    } catch (e) {
        acLog(`Write failed ${addr}: ${e.message}`, 'err');
        toast(`Write failed: ${e.message}`, 'error');
    }
}

function acToggleMode() {
    const mode = $('#acMode').value;
    const serialHidden = mode !== 'serial';
    const tcpHidden = mode !== 'tcp';
    $('#acSerialFields').hidden = serialHidden;
    $('#acBaudField').hidden = serialHidden;
    $('#acParityField').hidden = serialHidden;
    $('#acStopbitsField').hidden = serialHidden;
    $('#acTcpHostField').hidden = tcpHidden;
    $('#acTcpPortField').hidden = tcpHidden;
    if (mode === 'serial') acRefreshPorts();
}

function acToggleAuto() {
    if ($('#acAutoRead').checked) {
        acReadMeter();
        acState.autoTimer = setInterval(acReadMeter, 3000);
    } else {
        clearInterval(acState.autoTimer);
        acState.autoTimer = null;
    }
}

function acExportCSV() {
    const data = acState.data;
    if (!data) { toast('No data to export', 'warn'); return; }
    let csv = 'Type,Address,Parameter,Value,Unit\n';
    (data.input || []).forEach(v => csv += `Input,${v.address},"${v.name}",${v.text},"${v.unit || ''}"\n`);
    (data.holding || []).forEach(v => csv += `Holding,${v.address},"${v.name}",${v.value},"${v.unit || ''}"\n`);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ac_meter_${new Date().toISOString().slice(0,10)}.csv`;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    URL.revokeObjectURL(url);
    toast('AC Meter CSV downloaded');
}

function acExportPNG() {
    const data = acState.data;
    if (!data) { toast('No data to export', 'warn'); return; }
    const text = JSON.stringify(data, null, 2);
    const lines = text.split('\n');
    const lineHeight = 20;
    const padding = 24;
    const width = 1000;
    const height = Math.max(400, lines.length * lineHeight + padding * 2);
    const canvas = document.createElement('canvas');
    canvas.width = width; canvas.height = height;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#0b1220'; ctx.fillRect(0, 0, width, height);
    ctx.fillStyle = '#0ea5e9'; ctx.font = 'bold 16px "Segoe UI", monospace';
    ctx.fillText(`AC Energy Meter (MFM384-C-CE) — ${new Date().toLocaleString()}`, padding, padding);
    ctx.fillStyle = '#a5b4fc'; ctx.font = '12px "Fira Code", "Consolas", monospace';
    lines.forEach((line, i) => ctx.fillText(line, padding, padding + 28 + i * lineHeight));
    ctx.strokeStyle = '#334155'; ctx.lineWidth = 2; ctx.strokeRect(4, 4, width - 8, height - 8);
    const a = document.createElement('a');
    a.href = canvas.toDataURL('image/png');
    a.download = `ac_meter_${new Date().toISOString().slice(0,10)}.png`;
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
    toast('AC Meter PNG downloaded');
}

function initAcMeter() {
    acLoadRegisters();
    acRefreshPorts();

    $('#acMode').addEventListener('change', acToggleMode);
    $('#acRefreshPorts').addEventListener('click', acRefreshPorts);
    $('#acReadBtn').addEventListener('click', acReadMeter);
    $('#acExportCsv').addEventListener('click', acExportCSV);
    $('#acExportPng').addEventListener('click', acExportPNG);
    $('#acAutoRead').addEventListener('change', acToggleAuto);

    $$('.ac-section-btn').forEach(b => b.addEventListener('click', () => {
        $$('.ac-section-btn').forEach(x => x.classList.remove('active'));
        $$('.ac-section').forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        $(`#ac-section-${b.dataset.acSection}`).classList.add('active');
    }));

    acToggleMode();
}

initAcMeter();
