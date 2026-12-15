#!/usr/bin/env python3
"""Painel somente leitura do servidor. Instalar: sudo python3 painel.py --instalar"""
import html
import os
import shutil
import socket
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORTA = 8080
PASTA = "/srv/arquivos"
DESTINO = "/usr/local/bin/painel.py"
UNIDADE = "/etc/systemd/system/painel.service"
SERVICOS = [("smbd", "Compartilhamento (Samba)"), ("tailscaled", "Tailscale"),
            ("ssh", "SSH"), ("apt-daily-upgrade.timer", "Atualizações automáticas")]


def ler(caminho):
    try:
        with open(caminho, encoding="utf-8", errors="replace") as f:
            return f.read().strip("\x00\n ")
    except OSError:
        return ""


def rodar(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def uso_cpu():
    def amostra():
        v = [int(x) for x in ler("/proc/stat").split("\n")[0].split()[1:9]]
        return sum(v), v[3] + v[4]
    t1, p1 = amostra()
    time.sleep(0.5)
    t2, p2 = amostra()
    return 100 * (1 - (p2 - p1) / (t2 - t1)) if t2 > t1 else 0


def tamanho(b):
    for u in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return f"{b:.1f} {u}".replace(".", ",")
        b /= 1024
    return f"{b:.1f} TB".replace(".", ",")


def memoria():
    m = {}
    for linha in ler("/proc/meminfo").splitlines():
        chave, valor = linha.split(":")
        m[chave] = int(valor.split()[0]) * 1024
    return m


def barra(pct):
    cor = "#2e9e5b" if pct < 75 else "#d98e04" if pct < 90 else "#d64545"
    return f'<div class="b"><i style="width:{min(pct, 100):.0f}%;background:{cor}"></i></div>'


def disco(caminho):
    d = shutil.disk_usage(caminho)
    pct = 100 * d.used / max(d.used + d.free, 1)
    return f"{tamanho(d.used)} usados, {tamanho(d.free)} livres de {tamanho(d.total)} ({str(round(pct, 1)).replace(chr(46), chr(44))}% usado)" + barra(pct)


def cartao(titulo, linhas):
    corpo = "".join(f"<tr><th>{html.escape(k)}</th><td>{v}</td></tr>" for k, v in linhas)
    return f"<section><h2>{titulo}</h2><table>{corpo}</table></section>"


def pagina():
    e = html.escape
    temp = ler("/sys/class/thermal/thermal_zone0/temp")
    freq = ler("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq")
    protecao = ler("/sys/class/thermal/cooling_device0/cur_state")
    seg = int(float(ler("/proc/uptime").split()[0]))
    sistema = dict(l.split("=", 1) for l in ler("/etc/os-release").splitlines() if "=" in l)
    mem = memoria()
    ram = 100 * (1 - mem["MemAvailable"] / mem["MemTotal"])
    cpu = uso_cpu()

    agora = [("Temperatura", f"{int(temp) / 1000:.0f} °C" if temp else "sem leitura"),
             ("Uso do processador", f"{cpu:.0f}%" + barra(cpu)),
             ("Frequência", f"{int(freq) // 1000} MHz" if freq else "sem leitura"),
             ("Carga (1, 5, 15 min)", e(" / ".join(ler("/proc/loadavg").split()[:3]))),
             ("Proteção térmica", "sem leitura" if not protecao else
              "não acionada" if protecao == "0" else f"ACIONADA (nível {e(protecao)})"),
             ("Ligado há", f"{seg // 86400} d {seg % 86400 // 3600} h {seg % 3600 // 60} min")]

    mem_linhas = [("RAM", f"{tamanho(mem['MemAvailable'])} livres de {tamanho(mem['MemTotal'])}" + barra(ram))]
    if mem.get("SwapTotal"):
        usado = mem["SwapTotal"] - mem["SwapFree"]
        mem_linhas.append(("Swap", f"{tamanho(usado)} de {tamanho(mem['SwapTotal'])}"))

    if os.path.ismount(PASTA):
        arquivos = disco(PASTA)
    else:
        arquivos = '<b class="ruim">DISCO NÃO MONTADO</b>'
    discos = [("Arquivos", arquivos), ("Memória interna", disco("/"))]

    ips = []
    for linha in rodar("ip", "-4", "-o", "addr", "show").splitlines():
        p = linha.split()
        if len(p) > 3 and p[1] != "lo":
            ips.append((p[1], e(p[3].split("/")[0])))

    servicos = []
    for nome, rotulo in SERVICOS:
        estado = rodar("systemctl", "is-active", nome)
        servicos.append((rotulo, "sem leitura" if not estado else
                         '<b class="bom">ativo</b>' if estado == "active" else '<b class="ruim">parado</b>'))

    travados = rodar("apt-mark", "showhold").split()
    info = [("Nome", e(socket.gethostname())),
            ("Placa", e(ler("/proc/device-tree/model") or "sem leitura")),
            ("Sistema", e(sistema.get("PRETTY_NAME", "").strip('"'))),
            ("Kernel", e(os.uname().release)),
            ("Pacotes travados", "<br>".join(map(e, travados)) or "nenhum"),
            ("Reinício pendente", "sim" if os.path.exists("/var/run/reboot-required") else "não")]

    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="15">
<title>Painel do servidor</title><style>
:root{{color-scheme:light dark}}body{{font-family:system-ui,sans-serif;margin:0 auto;max-width:900px;padding:16px}}
main{{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}}
section{{border:1px solid #8886;border-radius:10px;padding:0 14px 10px}}h2{{font-size:1.05rem}}
table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;vertical-align:top;padding:5px 0;font-size:.92rem}}
th{{font-weight:500;opacity:.7;padding-right:10px;width:42%}}.b{{height:6px;background:#8884;border-radius:3px;margin-top:4px}}
.b i{{display:block;height:6px;border-radius:3px}}.bom{{color:#2e9e5b}}.ruim{{color:#d64545}}small{{opacity:.6}}
</style></head><body><h1>Painel do servidor</h1><main>
{cartao("Agora", agora)}{cartao("Armazenamento", discos)}{cartao("Memória", mem_linhas)}
{cartao("Serviços", servicos)}{cartao("Rede", ips)}{cartao("Sistema", info)}
</main><p><small>Atualizado às {time.strftime("%H:%M:%S")}. A página se atualiza a cada 15 segundos.</small></p></body></html>"""


class Pagina(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        corpo = pagina().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *args):
        pass


def instalar():
    if os.geteuid() != 0:
        sys.exit("Use: sudo python3 painel.py --instalar")
    shutil.copyfile(os.path.abspath(__file__), DESTINO)
    os.chmod(DESTINO, 0o755)
    if subprocess.run(["id", "painel"], capture_output=True).returncode != 0:
        subprocess.run(["useradd", "--system", "--no-create-home", "--shell",
                        "/usr/sbin/nologin", "painel"], check=True)
    with open(UNIDADE, "w", encoding="utf-8") as f:
        f.write(f"""[Unit]
Description=Painel do servidor
After=network.target

[Service]
ExecStart=/usr/bin/python3 {DESTINO}
User=painel
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
Restart=on-failure

[Install]
WantedBy=multi-user.target
""")
    for cmd in (["daemon-reload"], ["enable", "painel"], ["restart", "painel"]):
        subprocess.run(["systemctl", *cmd], check=True)
    print(f"Painel instalado. Acesse http://IP_DA_BOX:{PORTA}")


if __name__ == "__main__":
    if "--instalar" in sys.argv:
        instalar()
    else:
        ThreadingHTTPServer(("0.0.0.0", PORTA), Pagina).serve_forever()
