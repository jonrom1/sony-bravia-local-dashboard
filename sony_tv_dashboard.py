#!/usr/bin/env python3
"""Local Sony BRAVIA IRCC dashboard.

Environment:
  SONY_TV_IP=television-ip-osoite
  SONY_TV_PSK=television-pre-shared-key
  SONY_TV_PORT=8095
"""

import json
import os
import socket
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from xml.sax.saxutils import escape

TV_IP = os.environ.get("SONY_TV_IP", "").strip()
TV_PSK = os.environ.get("SONY_TV_PSK", "").strip()
TV_MAC = os.environ.get("SONY_TV_MAC", "").strip()
BIND_HOST = os.environ.get("SONY_DASHBOARD_BIND", "127.0.0.1").strip()
PORT = int(os.environ.get("SONY_TV_PORT", "8095"))

commands = []
commands_lock = threading.Lock()
FALLBACK_NAMES = """PowerOff Input GGuide EPG Favorites Display Home Options Return Up Down Right Left Confirm Red Green Yellow Blue Num1 Num2 Num3 Num4 Num5 Num6 Num7 Num8 Num9 Num0 Num11 Num12 VolumeUp VolumeDown Mute ChannelUp ChannelDown SubTitle ClosedCaption Enter DOT Analog Teletext Exit Analog2 *AD Digital Analog? BS CS BSCS Ddata PicOff Tv_Radio Theater SEN InternetWidgets InternetVideo Netflix SceneSelect Mode3D iManual Audio Wide Jump PAP MyEPG ProgramDescription WriteChapter TrackID TenKey AppliCast acTVila DeleteVideo PhotoFrame TvPause KeyPad Media SyncMenu Forward Play Rewind Prev Stop Next Rec Eject FlashPlus FlashMinus TopMenu PopUpMenu RakurakuStart OneTouchTimeRec OneTouchView OneTouchRec OneTouchStop DUX FootballMode Social""".split()

HTML = r'''<!doctype html>
<html lang="fi">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sony BRAVIA local dashboard</title>
<style>
:root{color-scheme:dark;--bg:#0b0f16;--card:#151c27;--line:#283548;--text:#e9eef7;--muted:#91a0b5;--blue:#287cf0;--red:#d94255;--green:#32c477}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top,#17243a 0,#0b0f16 48%);color:var(--text);font:15px system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1180px;margin:auto;padding:20px}.top{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:18px}.logo{width:48px;height:48px;border-radius:14px;background:#fff;color:#080b10;display:grid;place-items:center;font-weight:900;font-size:13px;letter-spacing:-1px;box-shadow:0 6px 25px #0008}.title h1{font-size:23px;margin:0}.title p{margin:3px 0;color:var(--muted)}.status{margin-left:auto;display:flex;gap:8px;align-items:center;color:var(--muted)}.dot{width:10px;height:10px;background:var(--green);border-radius:50%;box-shadow:0 0 12px var(--green)}
.grid{display:grid;grid-template-columns:repeat(12,1fr);gap:14px}.card{background:#151c27dd;border:1px solid var(--line);border-radius:16px;padding:15px;box-shadow:0 8px 30px #0002}.info{grid-column:span 4}.remote{grid-column:span 5}.sources{grid-column:span 3}.all{grid-column:1/-1}.card h2{font-size:15px;margin:0 0 12px;color:#c5d1e4}.metrics{display:grid;grid-template-columns:1fr 1fr;gap:10px}.metric{background:#0d141e;border-radius:11px;padding:10px}.metric small{display:block;color:var(--muted);font-size:11px}.metric strong{display:block;margin-top:3px;font-size:18px}.buttons{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.buttons.wide{grid-template-columns:repeat(4,1fr)}button,select{border:1px solid #33445d;background:#202c3d;color:var(--text);border-radius:10px;min-height:40px;padding:8px 9px;font-weight:650;cursor:pointer;transition:.12s}button:hover{background:#2b405b;border-color:#5284bb;transform:translateY(-1px)}button:active{transform:translateY(0)}button.primary{background:var(--blue);border-color:#5b9cff}button.danger{background:#5e202d;border-color:#a73b50}button.icon{font-size:19px;min-height:46px}.source-list{display:grid;gap:8px}.source-list button{text-align:left}.source-list button.connected{border-color:var(--green);box-shadow:inset 3px 0 var(--green)}.section{margin-top:14px}.section:first-child{margin-top:0}.section h3{margin:0 0 8px;font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em}.all-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:7px}.all-grid button{font-size:12px;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.log{margin-top:12px;color:var(--muted);font-size:12px;min-height:18px}.note{color:var(--muted);font-size:12px;line-height:1.45;margin:10px 0 0}.footer{color:#73839b;font-size:12px;text-align:center;padding:18px}.toast{position:fixed;right:18px;bottom:18px;background:#233146;border:1px solid #4d6688;padding:12px 14px;border-radius:10px;opacity:0;transform:translateY(10px);transition:.2s;pointer-events:none}.toast.show{opacity:1;transform:none}@media(max-width:850px){.info,.remote,.sources{grid-column:1/-1}.status{margin-left:0}.buttons.wide{grid-template-columns:repeat(3,1fr)}}
</style></head>
<body><main>
<header class="top"><div class="logo">SONY</div><div class="title"><h1>BRAVIA local dashboard</h1><p>Verkko-ohjain · <span id="ip"></span></p></div><div class="status"><i class="dot" id="dot"></i><span id="status">Yhdistetään…</span></div></header>
<section class="grid">
<article class="card info"><h2>Television tila</h2><div class="metrics"><div class="metric"><small>Virta</small><strong id="power">–</strong></div><div class="metric"><small>Ääni</small><strong id="volume">–</strong></div><div class="metric"><small>Vaimennus</small><strong id="mute">–</strong></div><div class="metric"><small>Malli</small><strong id="model">–</strong></div><div class="metric"><small>Aktiivinen input</small><strong id="active-input">–</strong></div><div class="metric"><small>Laite</small><strong id="active-device">–</strong></div></div><div class="buttons" style="margin-top:12px"><button class="primary" data-cmd="PowerOn">⏻ Käynnistä TV</button><button class="danger" data-cmd="PowerOff">⏻ Sammuta TV</button></div><div class="log" id="log"></div><p class="note">Käynnistys käyttää Wake-on-LANia ja Sony Power On -komentoa. Pre-shared key ei näy selaimelle.</p></article>
<article class="card remote"><h2>Ohjaimet</h2><div class="section"><h3>Virta ja navigointi</h3><div class="buttons"><button class="danger" data-cmd="PowerOff">⏻ Sammuta</button><button data-cmd="Home">⌂ Home</button><button data-cmd="Return">↩ Takaisin</button><button data-cmd="Up" class="icon">▲</button><button data-cmd="Confirm">OK</button><button data-cmd="Down" class="icon">▼</button><button data-cmd="Left" class="icon">◀</button><button data-cmd="Options">☷ Valinnat</button><button data-cmd="Right" class="icon">▶</button></div></div><div class="section"><h3>Ääni ja kanava</h3><div class="buttons wide"><button data-cmd="VolumeDown">🔉 Ääni −</button><button data-cmd="Mute">🔇 Mykistä</button><button data-cmd="VolumeUp">🔊 Ääni +</button><button data-cmd="ChannelDown">CH −</button><button data-cmd="ChannelUp">CH +</button><button data-cmd="Display">ⓘ Info</button></div></div><div class="section"><h3>Media</h3><div class="buttons wide"><button data-cmd="Play">▶ Toista</button><button data-cmd="Pause">Ⅱ Tauko</button><button data-cmd="Stop">■ Stop</button><button data-cmd="Next">⏭ Seuraava</button><button data-cmd="Prev">⏮ Edellinen</button><button data-cmd="Rewind">◀◀ Taakse</button><button data-cmd="Forward">▶▶ Eteen</button><button data-cmd="Exit">✕ Poistu</button></div></div></article>
<article class="card sources"><h2>Lähteet ja laitteet</h2><div class="source-list" id="sources"><button data-cmd="Input">↔ Vaihda lähdettä</button><button data-cmd="Tv_Radio">TV / Radio</button><button data-cmd="Hdmi1">HDMI 1</button><button data-cmd="Hdmi2">HDMI 2</button><button data-cmd="Hdmi3">HDMI 3</button><button data-cmd="Hdmi4">HDMI 4</button><button data-cmd="SEN">Sony Entertainment</button><button data-cmd="Netflix">Netflix</button><button data-cmd="InternetVideo">Internet Video</button><button data-cmd="Media">Media</button></div><div class="section"><h3>Yhdistetyt laitteet</h3><div id="connected-devices" class="note">–</div></div><p class="note">Aktiivinen input näkyy tilakortissa ja laitteet päivittyvät viiden sekunnin välein.</p></article>
<article class="card all"><h2>Kaikki TV:n ilmoittamat IRCC-komennot</h2><div class="all-grid" id="all"></div><p class="note">Lista haetaan suoraan television <code>getRemoteControllerInfo</code>-rajapinnasta. Painike lähettää yhden komennon kerrallaan.</p></article>
</section><div class="footer">Sony BRAVIA local dashboard · port <span id="port"></span></div></main><div class="toast" id="toast"></div>
<script>
const $=s=>document.querySelector(s), esc=s=>String(s).replace(/[&<>"']/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[m]));
let timer;
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('show');clearTimeout(timer);timer=setTimeout(()=>e.classList.remove('show'),2200)}
async function api(path, opts={}){const r=await fetch(path,opts);const x=await r.json();if(!r.ok||x.error)throw Error(x.error||r.statusText);return x}
async function send(name){try{await api('/api/command',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name})});$('#log').textContent='Lähetetty: '+name;toast(name)}catch(e){$('#log').textContent='Virhe: '+e.message;toast('Komento epäonnistui')}}
function wire(){document.querySelectorAll('[data-cmd]').forEach(b=>b.onclick=()=>send(b.dataset.cmd))}
async function refresh(){try{const x=await api('/api/state');$('#status').textContent='Yhdistetty';$('#dot').style.background='var(--green)';$('#power').textContent=x.power||'–';$('#volume').textContent=x.volume==null?'–':x.volume+' / 100';$('#mute').textContent=x.mute?'Päällä':'Pois';$('#model').textContent=x.model||'–';if(x.sources){x.sources.filter(s=>s.connection).forEach(s=>{const b=document.querySelector('[data-title="'+CSS.escape(s.title)+'"]');if(b)b.classList.add('connected')})}}catch(e){$('#status').textContent='Ei yhteyttä';$('#dot').style.background='var(--red)'}}
async function load(){try{const x=await api('/api/info');$('#ip').textContent=x.ip;$('#port').textContent=x.port;const all=$('#all');all.innerHTML=x.commands.map(c=>'<button title="'+esc(c.name)+'" data-cmd="'+esc(c.name)+'">'+esc(c.label||c.name)+'</button>').join('');wire();}catch(e){$('#log').textContent='Komennot eivät latautuneet: '+e.message}await refresh();setInterval(refresh,5000)}
wire();load();
async function updateInputStatus(){try{const x=await api('/api/state');$('#active-input').textContent=x.active_input||'–';$('#active-device').textContent=x.active_device||'–';$('#connected-devices').textContent=x.connected_devices&&x.connected_devices.length?x.connected_devices.join(', '):'Ei havaittuja laitteita'}catch(e){}}
updateInputStatus();setInterval(updateInputStatus,5000);
</script></body></html>'''


def tv_json(service, method, params=None):
    require_config()
    payload = json.dumps({"method": method, "id": 1, "version": "1.0", "params": params or []}).encode()
    request = urllib.request.Request(f"http://{TV_IP}/sony/{service}", payload, {
        "Content-Type": "application/json", "X-Auth-PSK": TV_PSK,
    })
    with urllib.request.urlopen(request, timeout=5) as response:
        result = json.loads(response.read().decode())
    if "error" in result:
        raise RuntimeError(str(result["error"]))
    return result.get("result", [])


def ircc(name):
    require_config()
    with commands_lock:
        match = next((item for item in commands if item["name"] == name), None)
    if name == "PowerOn":
        # W828B advertises WOL and its web server is reachable in standby.
        # Send the standard magic packet first, then try the IRCC key as well.
        if TV_MAC:
            mac = bytes.fromhex(TV_MAC.replace(":", "").replace("-", ""))
            packet = b"\xff" * 6 + mac * 16
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                sock.sendto(packet, ("255.255.255.255", 9))
            finally:
                sock.close()
    if not match and name == "PowerOn":
        match = {"name": "PowerOn", "value": "AAAAAQAAAAEAAAAuAw=="}
    if not match:
        raise ValueError(f"Tuntematon komento: {name}")
    soap = ('<?xml version="1.0" encoding="utf-8"?>'
            '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
            's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
            '<s:Body><u:X_SendIRCC xmlns:u="urn:schemas-sony-com:service:IRCC:1">'
            f'<IRCCCode>{escape(match["value"])}</IRCCCode>'
            '</u:X_SendIRCC></s:Body></s:Envelope>').encode()
    request = urllib.request.Request(f"http://{TV_IP}/sony/IRCC", soap, {
        "Content-Type": 'text/xml; charset="utf-8"',
        "SOAPACTION": '"urn:schemas-sony-com:service:IRCC:1#X_SendIRCC"',
        "X-Auth-PSK": TV_PSK,
    })
    with urllib.request.urlopen(request, timeout=5) as response:
        response.read()


def refresh_commands():
    global commands
    try:
        result = tv_json("system", "getRemoteControllerInfo")
        entries = result[1] if len(result) > 1 else []
    except Exception:
        # This generation returns "not power-on" for the command list in standby.
        entries = []
    with commands_lock:
        commands = [{"name": item["name"], "value": item["value"], "label": item["name"]}
                    for item in entries if isinstance(item, dict) and item.get("name") and item.get("value")]
        if not commands:
            # Values are filled from the TV when it is on; the common IRCC values
            # below keep the dashboard usable while the TV is in standby.
            known = {
                "PowerOff":"AAAAAQAAAAEAAAAvAw==", "Input":"AAAAAQAAAAEAAAAlAw==", "Home":"AAAAAQAAAAEAAABgAw==",
                "Options":"AAAAAgAAAJcAAAA2Aw==", "Return":"AAAAAgAAAJcAAAAjAw==", "Up":"AAAAAQAAAAEAAAB0Aw==",
                "Down":"AAAAAQAAAAEAAAB1Aw==", "Left":"AAAAAQAAAAEAAAA0Aw==", "Right":"AAAAAQAAAAEAAAAzAw==",
                "Confirm":"AAAAAQAAAAEAAABlAw==", "PowerOn":"AAAAAQAAAAEAAAAuAw==", "PowerToggle":"AAAAAQAAAAEAAAAVAw==",
                "PowerOff":"AAAAAQAAAAEAAAAvAw==", "VolumeUp":"AAAAAQAAAAEAAAASAw==", "VolumeDown":"AAAAAQAAAAEAAAATAw==",
                "Mute":"AAAAAQAAAAEAAAAUAw==", "ChannelUp":"AAAAAQAAAAEAAAAQAw==", "ChannelDown":"AAAAAQAAAAEAAAARAw==",
                "Display":"AAAAAQAAAAEAAAA6Aw==", "Exit":"AAAAAQAAAAEAAABjAw==", "Play":"AAAAAgAAAJcAAAAaAw==",
                "Pause":"AAAAAgAAAJcAAAAZAw==", "Stop":"AAAAAgAAAJcAAAAYAw==", "Next":"AAAAAgAAAJcAAAA9Aw==",
                "Prev":"AAAAAgAAAJcAAAA8Aw==", "Rewind":"AAAAAgAAAJcAAAAbAw==", "Forward":"AAAAAgAAAJcAAAAcAw==",
                "Tv_Radio":"AAAAAgAAABoAAABXAw==", "SEN":"AAAAAgAAABoAAAB9Aw==", "InternetVideo":"AAAAAgAAABoAAAB5Aw==",
                "Netflix":"AAAAAgAAABoAAAB8Aw==", "Media":"AAAAAgAAAJcAAAA4Aw==", "SyncMenu":"AAAAAgAAABoAAABYAw==",
                "Hdmi1":"AAAAAgAAABoAAABaAw==", "Hdmi2":"AAAAAgAAABoAAABbAw==", "Hdmi3":"AAAAAgAAABoAAABcAw==", "Hdmi4":"AAAAAgAAABoAAABdAw==",
            }
            commands = [{"name": n, "value": known.get(n, ""), "label": n} for n in FALLBACK_NAMES if known.get(n)]


def require_config():
    missing = [name for name, value in (("SONY_TV_IP", TV_IP), ("SONY_TV_PSK", TV_PSK)) if not value]
    if missing:
        raise RuntimeError("Määritä ympäristömuuttujat: " + ", ".join(missing))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_json(self, value, status=200):
        data = json.dumps(value, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def do_GET(self):
        try:
            if self.path == "/":
                data = HTML.encode(); self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
            if self.path == "/api/info":
                # When the TV is on, replace the standby fallback with its
                # complete model-specific command list.
                with commands_lock: command_count = len(commands)
                if command_count < 60:
                    refresh_commands()
                with commands_lock: listed = list(commands)
                self.send_json({"ip": TV_IP, "port": PORT, "commands": listed}); return
            if self.path == "/api/state":
                power = tv_json("system", "getPowerStatus")[0].get("status")
                try: audio = tv_json("audio", "getVolumeInformation")[0][0]
                except Exception: audio = {}
                try: info = tv_json("system", "getInterfaceInformation")[0]
                except Exception: info = {"modelName": "–"}
                try: sources = tv_json("avContent", "getCurrentExternalInputsStatus")[0]
                except Exception: sources = []
                try: playing = tv_json("avContent", "getPlayingContentInfo")[0]
                except Exception: playing = {}
                connected = [item.get("label") or item.get("title") for item in sources if item.get("connection")]
                self.send_json({"power": power, "volume": audio.get("volume"), "mute": audio.get("mute"),
                                "model": info.get("modelName"), "active_input": playing.get("title"),
                                "active_device": playing.get("label") or "Ei tunnistettu",
                                "connected_devices": connected, "sources": sources}); return
            self.send_json({"error": "not found"}, 404)
        except Exception as exc:
            self.send_json({"error": str(exc)}, 502)

    def do_POST(self):
        if self.path != "/api/command": self.send_json({"error": "not found"}, 404); return
        try:
            length = int(self.headers.get("Content-Length", "0")); payload = json.loads(self.rfile.read(length))
            name = payload.get("name", "")
            ircc(name); self.send_json({"ok": True, "command": name})
        except Exception as exc: self.send_json({"error": str(exc)}, 502)


if __name__ == "__main__":
    refresh_commands()
    print(f"Sony BRAVIA dashboard: http://{BIND_HOST}:{PORT}/")
    ThreadingHTTPServer((BIND_HOST, PORT), Handler).serve_forever()
