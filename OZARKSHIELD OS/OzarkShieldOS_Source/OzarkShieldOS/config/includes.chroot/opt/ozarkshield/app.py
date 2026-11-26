#!/usr/bin/env python3
"""OzarkShield local defensive monitoring dashboard."""
import json, socket, time
from datetime import datetime, timezone
from pathlib import Path
import psutil
from flask import Flask, jsonify, render_template_string

CFG_PATH = Path("/etc/ozarkshield/config.json")
DEFAULT = {"app_name":"OzarkShield","bind_host":"127.0.0.1","port":8080,
           "event_file":"/var/lib/ozarkshield/events.jsonl",
           "suricata_eve":"/var/log/suricata/eve.json","max_events":200}
try:
    CFG = {**DEFAULT, **json.loads(CFG_PATH.read_text())}
except (OSError, ValueError):
    CFG = DEFAULT
app = Flask(__name__)
PAGE = """<!doctype html><html><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'>
<title>OzarkShield</title><style>
body{margin:0;background:#101318;color:#edf2f7;font:15px system-ui}
header{padding:22px 5%;background:#191f27;border-bottom:1px solid #303a46}
b{color:#ff7a18;font-size:22px;letter-spacing:1px}main{max-width:1100px;margin:auto;padding:24px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}
.card{background:#191f27;border:1px solid #303a46;border-radius:12px;padding:18px}
small{color:#9eacbb}.value{font-size:30px;font-weight:750;margin-top:8px}
h2{font-size:18px;margin-top:28px}table{width:100%;border-collapse:collapse}
td,th{text-align:left;padding:10px;border-bottom:1px solid #303a46;font-size:13px}
th{color:#9eacbb}footer{color:#9eacbb;margin-top:30px;font-size:12px}
</style></head><body><header><b>OZARKSHIELD OS</b> &nbsp; <small>DEFENSIVE OPERATIONS CONSOLE</small></header>
<main><p><small>Local host security overview · Dashboard online · Refreshes every 5 seconds</small></p>
<section class='grid'>
<div class='card'><small>CPU UTILIZATION</small><div class='value' id='cpu'>--%</div></div>
<div class='card'><small>MEMORY UTILIZATION</small><div class='value' id='mem'>--%</div></div>
<div class='card'><small>ROOT DISK</small><div class='value' id='disk'>--%</div></div>
<div class='card'><small>UPTIME</small><div class='value' id='up'>--</div></div></section>
<h2>Network interfaces</h2><div class='card'><table><thead><tr><th>Interface</th><th>State</th><th>IPv4</th></tr></thead><tbody id='ifaces'></tbody></table></div>
<h2>Recent security events</h2><div class='card'><table><thead><tr><th>Time UTC</th><th>Severity</th><th>Source</th><th>Message</th></tr></thead><tbody id='events'></tbody></table></div>
<footer>OzarkShield is a defensive monitoring starter system. A healthy dashboard does not certify host security.</footer></main>
<script>
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
async function refresh(){try{
let [m,n,e]=await Promise.all(['/api/metrics','/api/interfaces','/api/events'].map(x=>fetch(x).then(r=>r.json())));
cpu.textContent=m.cpu_percent+'%';mem.textContent=m.memory_percent+'%';disk.textContent=m.disk_percent+'%';up.textContent=m.uptime;
ifaces.innerHTML=n.interfaces.map(x=>`<tr><td>${esc(x.name)}</td><td>${x.up?'UP':'DOWN'}</td><td>${esc(x.addresses.join(', ')||'—')}</td></tr>`).join('');
events.innerHTML=e.events.map(x=>`<tr><td>${esc(x.timestamp||'')}</td><td>${esc(x.severity||'INFO')}</td><td>${esc(x.source||'local')}</td><td>${esc(x.message||'')}</td></tr>`).join('')||'<tr><td colspan=4>No events recorded</td></tr>';
}catch(err){console.log('Dashboard refresh failed',err)}}refresh();setInterval(refresh,5000);
</script></body></html>"""

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def uptime():
    s=max(0,int(time.time()-psutil.boot_time()))
    d,s=divmod(s,86400); h,s=divmod(s,3600); m=s//60
    return f"{d}d {h}h {m}m"

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.get("/api/health")
def health():
    return jsonify(status="ok", service="ozarkshield", time=now())

@app.get("/api/metrics")
def metrics():
    return jsonify(cpu_percent=round(psutil.cpu_percent(.15),1),
                   memory_percent=round(psutil.virtual_memory().percent,1),
                   disk_percent=round(psutil.disk_usage("/").percent,1),
                   uptime=uptime())

@app.get("/api/interfaces")
def interfaces():
    stats, addrs=psutil.net_if_stats(), psutil.net_if_addrs()
    rows=[]
    for name, st in stats.items():
        ips=[a.address for a in addrs.get(name,[]) if a.family==socket.AF_INET]
        rows.append({"name":name,"up":st.isup,"addresses":ips})
    return jsonify(interfaces=rows)

@app.get("/api/events")
def events():
    path=Path(CFG["event_file"]); rows=[]
    try:
        for line in path.read_text(errors="replace").splitlines()[-500:]:
            try:
                obj=json.loads(line)
                if isinstance(obj,dict): rows.append(obj)
            except ValueError: pass
    except OSError: pass
    return jsonify(events=rows[-int(CFG["max_events"]):][::-1])

@app.get("/api/suricata")
def suricata():
    path=Path(CFG["suricata_eve"]); rows=[]
    try: lines=path.read_text(errors="replace").splitlines()[-1000:]
    except OSError: lines=[]
    for line in lines:
        try:
            obj=json.loads(line)
            if obj.get("event_type")=="alert":
                a=obj.get("alert",{})
                rows.append({"timestamp":obj.get("timestamp",""),
                             "severity":a.get("severity","unknown"),
                             "signature":a.get("signature","Alert")})
        except (ValueError,AttributeError): pass
    return jsonify(alerts=rows[-100:][::-1])

if __name__ == "__main__":
    app.run(host=CFG["bind_host"],port=int(CFG["port"]),debug=False)
