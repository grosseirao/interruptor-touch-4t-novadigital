"""Cliente do gravador SWS no ESP32 (tools/sws-esp32).

Uso:
  python tools/sws_dump.py --port COM14 info
  python tools/sws_dump.py --port COM14 diag
  python tools/sws_dump.py --port COM14 dump [--size 0x100000]

O dump lê a flash inteira duas vezes, compara os SHA-256 e só então grava
backup/ztu-firmware-original-1MB.bin e o .sha256 correspondente.
"""
import argparse
import hashlib
import os
import sys
import time

import serial

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP = os.path.join(ROOT, "backup")
CHUNK = 4096


class Sws:
    def __init__(self, port):
        self.s = serial.Serial()
        self.s.port, self.s.baudrate, self.s.timeout = port, 2000000, 5
        self.s.dtr = self.s.rts = False  # não reiniciar o ESP32 ao abrir a porta
        self.s.open()
        self.retries = 0
        self.mode = "A"  # A = leitura automática (rápida); F = byte a byte (lenta)
        time.sleep(0.3)
        self.s.reset_input_buffer()

    def cmd(self, text, timeout=60):
        """Envia um comando e devolve (linhas de dados, comentários, ok)."""
        self.s.write(text.encode())
        data, notes = [], []
        t = time.time()
        while time.time() - t < timeout:
            line = self.s.readline().decode(errors="replace").strip()
            if not line:
                continue
            if line == "S":
                return data, notes, True
            if line in ("E", "?"):
                return data, notes, False
            (notes if line.startswith("#") else data).append(line)
        raise TimeoutError(f"sem resposta ao comando {text[:12]!r}")

    def init(self, tries=5):
        notes = []
        for _ in range(tries):
            _, n, ok = self.cmd("i")
            notes += n
            if ok:
                return True, notes
        return False, notes

    def read_flash(self, addr, n, tries=6):
        """Lê n bytes da flash. Em erro, relê o bloco inteiro (o comando READ recomeça em addr)."""
        for k in range(tries):
            data, _, ok = self.cmd(f"{self.mode}{addr:06x}{n:04x}", timeout=120)
            raw = bytes.fromhex(data[0]) if data else b""
            if ok and len(raw) == n:
                return raw
            self.retries += 1
            if k >= 2:
                self.init()
        raise IOError(f"erro lendo a flash em 0x{addr:06x} após {tries} tentativas")


def dump_once(sws, size, path):
    t0 = time.time()
    with open(path, "wb") as f:
        for a in range(0, size, CHUNK):
            f.write(sws.read_flash(a, CHUNK))
            done = a + CHUNK
            rate = done / max(time.time() - t0, 1e-3)
            eta = (size - done) / rate
            print(f"\r  0x{done:06x}/0x{size:06x}  {rate/1024:5.1f} KB/s  faltam {eta/60:4.1f} min", end="", flush=True)
    print()
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(f"  SHA-256 {h}")
    return h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    ap.add_argument("op", choices=["info", "diag", "dump"])
    ap.add_argument("--size", type=lambda x: int(x, 0), default=0x100000)
    ap.add_argument("--lento", action="store_true", help="lê byte a byte (modo F), mais lento")
    a = ap.parse_args()

    sws = Sws(a.port)
    if a.lento:
        sws.mode = "F"
    ok, notes = sws.init()
    for n in notes:
        print(n)
    if not ok:
        print("Falha ao conectar no alvo (SOC ID inválido).")
        if a.op != "diag":
            sys.exit(1)

    if a.op == "info":
        d, _, ok = sws.cmd("J")
        print(f"JEDEC da flash: {d[0] if d else '?'} ({'ok' if ok else 'erro'})")
        d, _, ok = sws.cmd(f"F{0:06x}{32:04x}")
        print(f"Primeiros 32 bytes da flash: {d[0] if d else '?'}")
    elif a.op == "diag":
        _, notes, _ = sws.cmd("d")
        print("\n".join(notes))
    else:
        os.makedirs(BACKUP, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        f1 = os.path.join(BACKUP, f"ztu-leitura1-{stamp}.bin")
        f2 = os.path.join(BACKUP, f"ztu-leitura2-{stamp}.bin")
        print("Leitura 1:")
        h1 = dump_once(sws, a.size, f1)
        print("Leitura 2:")
        sws.init()
        h2 = dump_once(sws, a.size, f2)
        if h1 != h2:
            print("ERRO: as duas leituras são diferentes. Arquivos mantidos para análise.")
            sys.exit(2)
        final = os.path.join(BACKUP, "ztu-firmware-original-1MB.bin")
        if os.path.exists(final):
            old = hashlib.sha256(open(final, "rb").read()).hexdigest()
            if old != h1:
                print(f"ERRO: {final} já existe com outro hash ({old}). Nada foi sobrescrito.")
                sys.exit(3)
        else:
            os.replace(f1, final)
        with open(os.path.join(BACKUP, "ztu-firmware-original-1MB.sha256"), "w") as f:
            f.write(f"{h1} *ztu-firmware-original-1MB.bin\n")
        for p in (f1, f2):
            if os.path.exists(p):
                os.remove(p)
        print(f"OK: as duas leituras conferem.\nBackup: {final}")


if __name__ == "__main__":
    main()
