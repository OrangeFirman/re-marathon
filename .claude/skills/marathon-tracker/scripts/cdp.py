"""Tiny DevTools-protocol client for headless Edge/Chrome (stdlib only, no websocket package)."""
import base64, json, os, socket, struct, subprocess, time, urllib.request

BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/usr/bin/google-chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]


class Browser:
    def __init__(self, width, height, port=9333):
        exe = next(b for b in BROWSERS if os.path.exists(b))
        prof = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".profile")
        self.proc = subprocess.Popen([exe, "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={prof}",
                                      f"--window-size={width},{height}", "--hide-scrollbars", "about:blank"],
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            try:
                page = next(t for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json")) if t["type"] == "page"); break
            except Exception:
                time.sleep(.2)
        path = page["webSocketDebuggerUrl"].split(str(port), 1)[1]
        self.s = socket.create_connection(("127.0.0.1", port))
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.send(f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                    f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode())
        self.buf = b""
        while b"\r\n\r\n" not in self.buf: self.buf += self.s.recv(4096)
        self.buf = self.buf.split(b"\r\n\r\n", 1)[1]
        self.n = 0

    def _send(self, obj):
        data = json.dumps(obj).encode(); m = os.urandom(4); n = len(data)
        hdr = bytes([0x81]) + (bytes([0x80 | n]) if n < 126 else bytes([0xFE]) + struct.pack(">H", n) if n < 65536 else bytes([0xFF]) + struct.pack(">Q", n))
        self.s.send(hdr + m + bytes(b ^ m[i % 4] for i, b in enumerate(data)))

    def _need(self, n):
        while len(self.buf) < n: self.buf += self.s.recv(65536)

    def _recv(self):
        self._need(2); ln = self.buf[1] & 127; off = 2
        if ln == 126: self._need(4); ln = struct.unpack(">H", self.buf[2:4])[0]; off = 4
        elif ln == 127: self._need(10); ln = struct.unpack(">Q", self.buf[2:10])[0]; off = 10
        self._need(off + ln); msg = self.buf[off:off + ln]; self.buf = self.buf[off + ln:]
        return json.loads(msg)

    def call(self, method, params=None):
        self.n += 1; i = self.n; self._send({"id": i, "method": method, "params": params or {}})
        while True:
            r = self._recv()
            if r.get("id") == i: return r.get("result", r)

    def eval(self, expr, await_promise=True):
        r = self.call("Runtime.evaluate", {"expression": expr, "awaitPromise": await_promise, "returnByValue": True})
        return r.get("result", {}).get("value")

    def goto(self, url, wait=3.0):
        self.call("Page.enable"); self.call("Page.navigate", {"url": url}); time.sleep(wait)

    def close(self):
        self.proc.kill()
