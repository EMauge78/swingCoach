#!/usr/bin/env python3
"""Swing Cam camera mirror: iPhone camera -> this Mac, over your Wi-Fi. Python 3.6+ standard library only.

  python3 mirror.py

Then: open the printed http://localhost:8080 on the Mac, and the printed https://<mac-ip>:8443/send on the iPhone
(Safari shows a certificate warning once: Show Details > visit this website). Press Start on the phone.
Frames stay on your home network; nothing is sent to the internet or saved to disk.
Note: iOS cannot share its whole screen from a web page, so this mirrors the camera view (your framing).
Close this before opening the Swing Cam app: the iPhone camera can only be used by one page at a time.
"""
import os, socket, ssl, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HTTPS_PORT, HTTP_PORT = 8443, 8080
STATE = {'jpg': None, 'n': 0, 't': 0.0, 'cond': threading.Condition()}

SEND = r"""<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Mirror sender</title><style>
html,body{margin:0;height:100%;background:#000;color:#e8f1ec;font:16px -apple-system,sans-serif;touch-action:manipulation;-webkit-user-select:none}
video{position:fixed;inset:0;width:100%;height:100%;object-fit:contain}
#ui{position:fixed;left:0;right:0;bottom:0;padding:14px 14px calc(14px + env(safe-area-inset-bottom));background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.8) 30%)}
button{width:100%;min-height:58px;font-size:19px;font-weight:700;border:0;border-radius:14px;background:#34d399;color:#06241a}
#st{text-align:center;margin-bottom:8px;font-size:14px;color:#cfe}</style></head><body>
<video id="v" playsinline muted autoplay></video>
<div id="ui"><div id="st">Tap Start to send this camera to the Mac.</div><button id="b">Start</button></div>
<script>
const v=document.getElementById('v'),st=document.getElementById('st'),b=document.getElementById('b');
let stream=null,busy=false,sent=0,t0=0,timer=0;
document.addEventListener('gesturestart',e=>e.preventDefault());
async function start(){
  try{
    stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:720}},audio:false});
  }catch(e){st.textContent='Camera error: '+(e.message||e.name)+(window.isSecureContext?'':' (page is not a secure context)');return;}
  v.srcObject=stream;await v.play().catch(()=>{});
  try{if(navigator.wakeLock)await navigator.wakeLock.request('screen');}catch(e){}
  const c=document.createElement('canvas'),x=c.getContext('2d');t0=performance.now();sent=0;
  b.textContent='Stop';
  timer=setInterval(()=>{
    if(busy||!v.videoWidth)return;
    const w=Math.min(960,v.videoWidth),h=Math.round(w*v.videoHeight/v.videoWidth);c.width=w;c.height=h;x.drawImage(v,0,0,w,h);busy=true;
    c.toBlob(bl=>{fetch('/frame',{method:'POST',body:bl}).then(()=>{sent++;}).catch(()=>{}).finally(()=>{busy=false;});},'image/jpeg',0.6);
  },66);
  setInterval(()=>{st.textContent='Sending '+(sent/((performance.now()-t0)/1000)).toFixed(1)+' frames/s — keep this screen open';},1000);
}
function stop(){clearInterval(timer);if(stream)stream.getTracks().forEach(t=>t.stop());stream=null;v.srcObject=null;b.textContent='Start';st.textContent='Stopped.';}
b.onclick=()=>stream?stop():start();
</script></body></html>"""

VIEW = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>iPhone camera mirror</title><style>
html,body{margin:0;height:100%;background:#0b1410;color:#e8f1ec;font:15px -apple-system,sans-serif}
#bar{position:fixed;top:0;left:0;right:0;padding:8px 12px;background:rgba(0,0,0,.6);z-index:2}
img{position:fixed;inset:0;width:100%;height:100%;object-fit:contain;background:#000}
</style></head><body>
<div id="bar">iPhone camera mirror — <span id="s">waiting for the phone…</span> &nbsp; <small>(click the picture for full screen)</small></div>
<img id="i" src="/stream">
<script>
document.getElementById('i').onclick=()=>{document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()};
setInterval(()=>fetch('/stat').then(r=>r.json()).then(j=>{document.getElementById('s').textContent=j.age<3?'live ('+j.n+' frames)':'no frames yet — open the /send page on the phone and press Start'}).catch(()=>{}),1000);
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code); self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body))); self.send_header('Cache-Control', 'no-store')
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        p = self.path.split('?')[0]
        if p == '/send':
            return self._send(200, SEND.encode(), 'text/html; charset=utf-8')
        if p in ('/', '/view'):
            return self._send(200, VIEW.encode(), 'text/html; charset=utf-8')
        if p == '/stat':
            age = time.time() - STATE['t'] if STATE['jpg'] else 999
            return self._send(200, ('{"n":%d,"age":%.1f}' % (STATE['n'], age)).encode(), 'application/json')
        if p == '/latest.jpg':
            return self._send(200, STATE['jpg'], 'image/jpeg') if STATE['jpg'] else self._send(404, b'no frame', 'text/plain')
        if p == '/stream':
            self.send_response(200); self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame'); self.send_header('Connection', 'close')
            self.end_headers()
            last = -1
            try:
                while True:
                    with STATE['cond']:
                        STATE['cond'].wait_for(lambda: STATE['n'] != last, timeout=2)
                        n, jpg = STATE['n'], STATE['jpg']
                    if jpg is None or n == last:
                        continue
                    last = n
                    self.wfile.write(b'--frame\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n' % len(jpg) + jpg + b'\r\n')
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ssl.SSLError, OSError):
                return
        self._send(404, b'not found', 'text/plain')

    def do_POST(self):
        if self.path.split('?')[0] != '/frame':
            return self._send(404, b'not found', 'text/plain')
        n = int(self.headers.get('Content-Length') or 0)
        if n <= 0 or n > 5000000:
            return self._send(400, b'bad length', 'text/plain')
        body = self.rfile.read(n)
        with STATE['cond']:
            STATE['jpg'], STATE['t'] = body, time.time(); STATE['n'] += 1
            STATE['cond'].notify_all()
        self._send(204, b'', 'text/plain')


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1)); return s.getsockname()[0]
    except OSError:
        return '127.0.0.1'
    finally:
        s.close()


def make_cert(d):
    crt, key = os.path.join(d, 'cert.pem'), os.path.join(d, 'key.pem')
    if not (os.path.exists(crt) and os.path.exists(key)):
        os.makedirs(d, exist_ok=True)
        subprocess.check_call(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-keyout', key, '-out', crt,
                               '-days', '365', '-subj', '/CN=swingcam-mirror'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return crt, key


def main():
    crt, key = make_cert(os.path.join(os.path.expanduser('~'), '.swingcam-mirror'))
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER) if hasattr(ssl, 'PROTOCOL_TLS_SERVER') else ssl.SSLContext(ssl.PROTOCOL_SSLv23)
    ctx.load_cert_chain(crt, key)
    https = ThreadingHTTPServer(('0.0.0.0', HTTPS_PORT), H); https.daemon_threads = True
    https.socket = ctx.wrap_socket(https.socket, server_side=True)
    http = ThreadingHTTPServer(('0.0.0.0', HTTP_PORT), H); http.daemon_threads = True
    threading.Thread(target=http.serve_forever, daemon=True).start()
    ip = lan_ip()
    print('\nOn this Mac, open:   http://localhost:%d' % HTTP_PORT)
    print('On the iPhone, open: https://%s:%d/send   (accept the certificate warning once)' % (ip, HTTPS_PORT))
    print('Phone and Mac must be on the same Wi-Fi. Press Ctrl+C to stop.\n')
    try:
        https.serve_forever()
    except KeyboardInterrupt:
        print('stopped')


if __name__ == '__main__':
    main()
