#!/usr/bin/env python3
"""Painel somente leitura do servidor. Instalar: sudo python3 painel.py --instalar

Lê só contadores do sistema (/proc e /sys): não acessa o HD nem interfere nas cópias.
"""
import html
import os
import re
import shutil
import socket
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORTA = 8080
PASTA = "/srv/arquivos"
REGISTRO = "/var/lib/verifica-usb.log"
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


def tamanho(b):
    for u in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return f"{b:.1f} {u}".replace(".", ",")
        b /= 1024
    return f"{b:.1f} TB".replace(".", ",")


def taxa(b):
    return f"{b / 1048576:.1f} MB/s".replace(".", ",")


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
    try:
        d = shutil.disk_usage(caminho)
    except OSError:
        return "sem leitura"
    pct = 100 * d.used / max(d.used + d.free, 1)
    return (f"{tamanho(d.used)} usados, {tamanho(d.free)} livres de {tamanho(d.total)} "
            f"({str(round(pct, 1)).replace('.', ',')}% usado)" + barra(pct))


def cartao(titulo, linhas):
    corpo = "".join(f"<tr><th>{html.escape(k)}</th><td>{v}</td></tr>" for k, v in linhas)
    return f"<section><h2>{titulo}</h2><table>{corpo}</table></section>"


# ---------- disco, USB e rede ----------

def dispositivo_montado(pasta):
    for linha in ler("/proc/mounts").splitlines():
        p = linha.split()
        if len(p) > 1 and p[1] == pasta:
            return p[0]
    return None


def nome_base(dispositivo):
    nome = os.path.basename(dispositivo)
    for padrao in (r"^(sd[a-z]+)\d+$", r"^(mmcblk\d+)p\d+$", r"^(nvme\d+n\d+)p\d+$"):
        m = re.match(padrao, nome)
        if m:
            return m.group(1)
    return nome


def velocidade_usb(nome):
    """Velocidade (Mbps) da conexão USB do disco: 480 = normal, 12 = lenta."""
    caminho = os.path.realpath("/sys/block/" + nome)
    if "/usb" not in caminho:
        return None
    while caminho not in ("", "/"):
        arq = os.path.join(caminho, "speed")
        if os.path.isfile(arq):
            valor = ler(arq)
            return int(valor) if valor.isdigit() else None
        caminho = os.path.dirname(caminho)
    return None


def stat_disco(nome):
    for linha in ler("/proc/diskstats").splitlines():
        p = linha.split()
        if len(p) > 9 and p[2] == nome:
            return int(p[5]) * 512, int(p[9]) * 512  # bytes lidos, gravados
    return None


def interface_padrao():
    for linha in ler("/proc/net/route").splitlines()[1:]:
        p = linha.split()
        if len(p) > 1 and p[1] == "00000000":
            return p[0]
    return None


def stat_rede(nome):
    for linha in ler("/proc/net/dev").splitlines()[2:]:
        if ":" in linha:
            n, resto = linha.split(":", 1)
            if n.strip() == nome:
                c = resto.split()
                return int(c[0]), int(c[8])  # bytes recebidos, enviados
    return None


def instantaneo(nome_disco, iface):
    cpu = [int(x) for x in ler("/proc/stat").split("\n")[0].split()[1:9]]
    return (time.monotonic(), cpu,
            stat_disco(nome_disco) if nome_disco else None,
            stat_rede(iface) if iface else None)


def amostrar(nome_disco, iface):
    """Mede por 1 segundo: processador, espera pelo disco, vazão do disco e da rede."""
    a = instantaneo(nome_disco, iface)
    time.sleep(1.0)
    b = instantaneo(nome_disco, iface)
    dt = max(b[0] - a[0], 0.001)
    total = sum(b[1]) - sum(a[1])
    ocioso = (b[1][3] + b[1][4]) - (a[1][3] + a[1][4])
    r = {"cpu": 100 * (1 - ocioso / total) if total > 0 else 0,
         "io": 100 * (b[1][4] - a[1][4]) / total if total > 0 else 0,
         "leitura": None, "escrita": None, "rx": None, "tx": None}
    if a[2] and b[2]:
        r["leitura"], r["escrita"] = (b[2][0] - a[2][0]) / dt, (b[2][1] - a[2][1]) / dt
    if a[3] and b[3]:
        r["rx"], r["tx"] = (b[3][0] - a[3][0]) / dt, (b[3][1] - a[3][1]) / dt
    return r


def pagina():
    e = html.escape
    temp = ler("/sys/class/thermal/thermal_zone0/temp")
    freq = ler("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq")
    protecao = ler("/sys/class/thermal/cooling_device0/cur_state")
    seg = int(float(ler("/proc/uptime").split()[0] or 0))
    sistema = dict(l.split("=", 1) for l in ler("/etc/os-release").splitlines() if "=" in l)
    mem = memoria()
    ram = 100 * (1 - mem["MemAvailable"] / mem["MemTotal"])

    dispositivo = dispositivo_montado(PASTA)
    nome_disco = nome_base(dispositivo) if dispositivo and dispositivo.startswith("/dev/") else None
    iface = interface_padrao()
    m = amostrar(nome_disco, iface)
    vel_usb = velocidade_usb(nome_disco) if nome_disco else None

    avisos = []
    if dispositivo is None:
        avisos.append("HD não montado: arquivos copiados agora NÃO vão para o HD.")
    if vel_usb is not None and vel_usb != 480:
        avisos.append(f"HD em USB lento ({vel_usb} Mbps; o normal é 480). Veja o cabo e a porta.")
    faixa = "".join(f'<div class="aviso">{e(a)}</div>' for a in avisos)

    agora = [("Temperatura", f"{int(temp) / 1000:.0f} °C" if temp else "sem leitura"),
             ("Uso do processador", f"{m['cpu']:.0f}%" + barra(m["cpu"])),
             ("Frequência", f"{int(freq) // 1000} MHz" if freq else "sem leitura"),
             ("Carga (1, 5, 15 min)", e(" / ".join(ler("/proc/loadavg").split()[:3]))),
             ("Proteção térmica", "sem leitura" if not protecao else
              "não acionada" if protecao == "0" else f"ACIONADA (nível {e(protecao)})"),
             ("Ligado há", f"{seg // 86400} d {seg % 86400 // 3600} h {seg % 3600 // 60} min")]

    mem_linhas = [("RAM", f"{tamanho(mem['MemAvailable'])} livres de {tamanho(mem['MemTotal'])}" + barra(ram))]
    if mem.get("SwapTotal"):
        usado = mem["SwapTotal"] - mem["SwapFree"]
        mem_linhas.append(("Swap", f"{tamanho(usado)} de {tamanho(mem['SwapTotal'])}"))

    arquivos = disco(PASTA) if dispositivo else '<b class="ruim">DISCO NÃO MONTADO</b>'
    discos = [("Arquivos", arquivos), ("Memória interna", disco("/"))]

    def ou(valor, f):
        return f(valor) if valor is not None else "sem leitura"

    if vel_usb is None:
        usb = "sem leitura"
    elif vel_usb == 480:
        usb = '<b class="bom">480 Mbps (normal)</b>'
    else:
        usb = f'<b class="ruim">{vel_usb} Mbps (lento)</b>'
    io = m["io"]
    atividade = [("Conexão USB do HD", usb),
                 ("Leitura do HD", ou(m["leitura"], taxa)),
                 ("Gravação no HD", ou(m["escrita"], taxa)),
                 ("Espera pelo disco", f"{io:.0f}%" + barra(io)),
                 (f"Rede recebida ({e(iface or '?')})", ou(m["rx"], taxa)),
                 ("Rede enviada", ou(m["tx"], taxa))]

    ultima = ler(REGISTRO).splitlines()
    if ultima:
        texto = e(ultima[-1])
        ruim = "LENTO" in ultima[-1] or "NAO MONTADO" in ultima[-1]
        partida = f'<b class="ruim">{texto}</b>' if ruim else texto
    else:
        partida = "sem registro"
    registro = [("Verificação do HD na partida", partida)]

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
.aviso{{background:#d64545;color:#fff;border-radius:8px;padding:10px 14px;margin-bottom:12px;font-weight:600}}
</style></head><body><h1>Painel do servidor</h1>{faixa}<main>
{cartao("Agora", agora)}{cartao("Armazenamento", discos)}{cartao("Disco e rede (agora)", atividade)}
{cartao("Memória", mem_linhas)}{cartao("Serviços", servicos)}{cartao("Última partida", registro)}
{cartao("Rede", ips)}{cartao("Sistema", info)}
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
