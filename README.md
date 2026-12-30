# TV Box MXQ Pro 5G como servidor de arquivos

Como transformar uma TV box MXQ Pro 5G (Rockchip RK3229) em um pequeno servidor de arquivos com Linux, acessível de casa e de fora, sem abrir portas no roteador.

> **Manual completo:** veja o [MANUAL.md](MANUAL.md), com o passo a passo de instalação e como acessar o HD no computador e no celular.

> **Aviso:** este procedimento **apaga o Android da box, sem backup**, e pode inutilizar o aparelho. Faça por sua conta e risco.

## Por que fazer

TV boxes genéricas não homologadas podem vir com malware de fábrica (como o BadBox 2.0, alvo de alerta da Anatel). Trocar o sistema remove o Android de fábrica e dá um novo uso ao equipamento.

## Hardware testado

| Item | Valor |
|---|---|
| Placa | `RK3229_MXQ_5G_BT V1.0` (200117) |
| Processador | Rockchip RK3229, 32 bits |
| RAM | 1 GB |
| Armazenamento | eMMC de 8 GB (Samsung, 7456 MB) |
| Wi-Fi | SSV6051P (somente 2,4 GHz) |
| Sistema | Armbian community 26.11.0-trunk.137, Debian 13 (trixie), kernel 6.18.64, *minimal* |

Há muitas versões vendidas como "MXQ Pro". **Abra a sua e confira o código impresso na placa.** Se a memória for NAND em vez de eMMC, este guia não se aplica.

## Material

- TV box e sua fonte (normalmente 5 V, 2 A; confira a etiqueta)
- Cabo USB macho-macho (A-A)
- Computador com Windows
- TV ou monitor HDMI e teclado USB
- Cabo de rede
- HD externo USB, de preferência com fonte própria (será formatado)

## 1. Baixar os arquivos

| Arquivo | Onde |
|---|---|
| Imagem `rk322x-box`, trixie, *current*, *minimal* (`.img.xz`) | https://github.com/armbian/community/releases/ |
| `rk322x_loader_v1.10.238_256.bin` | [Tópico RK322x no fórum do Armbian](https://forum.armbian.com/topic/34923-csc-armbian-for-rk322x-tv-box-boards/) (pode exigir conta) |
| `DriverAssitant_v5.14.zip` e `RKDevTool_Release_v2.86.zip` | https://dl.radxa.com/tools/windows/ |
| 7-Zip | https://www.7-zip.org/ |

Extraia os `.zip` e o `.img.xz` (resultado: um `.img` de cerca de 1,4 GB). Depois instale o driver: `DriverInstall.exe`, como administrador, botão **Install Driver**.

## 2. Conectar a box ao computador

1. Deixe a fonte da box **desconectada**.
2. Abra o `RKDevTool.exe`.
3. **Segure o botão reset** (no fundo da entrada AV ou na placa) e ligue o cabo USB na box e no PC.
4. Solte quando aparecer `Found One LOADER Device` ou `MASKROM`.

Só uma das portas USB da box (a OTG) funciona. Teste uma por uma.

**Confira a memória antes de gravar:** aba *Advanced Function* > **ReadFlashInfo**. No teste, uma eMMC mostrou fabricante Samsung, 7456 MB, bloco de 512 KB e página de 2 KB.

## 3. Gravar o Armbian

1. Se estiver em **LOADER**, vá em *Advanced Function* > **Go Maskrom**.
2. Na aba *Download Image*, configure:

| Marcada | Endereço | Nome | Arquivo |
|---|---|---|---|
| Sim | `0x00000000` | loader | `rk322x_loader_v1.10.238_256.bin` |
| Sim | `0x00000000` | armbian | imagem `.img` |

3. Desmarque as demais linhas e marque **Write by Address**.
4. Clique em **Run** e espere `Download image OK`. Não mexa no cabo.

> **O ponto mais importante:** grave em **MASKROM**. Gravando em modo LOADER, o programa mostrou `Download image OK`, mas a box não iniciou. Em MASKROM funcionou.

## 4. Primeira inicialização

1. Desconecte o cabo USB.
2. Ligue HDMI, teclado, rede e, por último, a fonte. Espere alguns minutos (o LED pode ficar apagado).
3. No assistente, crie a senha do `root` e um usuário comum. Idioma: `pt_BR.UTF-8`. Fuso: `America/Sao_Paulo`.

Ajuste do teclado brasileiro:

```bash
sudo dpkg-reconfigure keyboard-configuration
sudo setupcon
```

Se a TV cortar as bordas, procure a opção *Just Scan*, *1:1* ou *Original* no menu de imagem.

## 5. Acessar pela rede (SSH)

Na box, descubra o IP (linha `inet` da interface de rede):

```bash
ip a
ping -c 3 google.com
```

No computador (PowerShell), troque `SEU_USUARIO` e `IP_DA_BOX`:

```bash
ssh SEU_USUARIO@IP_DA_BOX
```

Se ao colar aparecer `^[[200~` e "comando não encontrado", **digite** a linha abaixo e cole novamente:

```bash
bind 'set enable-bracketed-paste off'
```

## 6. Travar o kernel e atualizar

A combinação instalada funcionou. Travar o kernel e o boot evita que uma atualização mude isso.

```bash
sudo timedatectl set-timezone America/Sao_Paulo
sudo apt-mark hold $(dpkg-query -W -f='${Package}\n' 'linux-image-*' 'linux-dtb-*' 'linux-u-boot-*')
sudo apt update && sudo apt upgrade -y
sudo reboot
```

Erros sobre `linux-image-armbian` e `linux-dtb-armbian` no `apt-mark` podem ser ignorados, desde que os três pacotes `-current` apareçam como retidos.

Pacotes travados deixam de receber correções. Para liberar no futuro, use `sudo apt-mark unhold NOME_DO_PACOTE`.

## 7. Preparar o HD externo

> Testado com um **Seagate Expansion Portable de 1 TB** (2,5", USB) alimentado pela própria box: uma cópia de cerca de 3 GB terminou sem erros no disco, com o SHA256 conferindo. Testes mais longos ainda não foram feitos.

**Alimentação:** nos nossos testes a box alimentou o HD de 2,5", mas isso depende do disco e da fonte. Se houver estalos, desconexões ou reinícios, use um HD com fonte própria ou um hub USB alimentado.

Desligue a box, conecte somente o HD, ligue e identifique o disco:

```bash
lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINT
```

> **Cuidado:** nos comandos abaixo o HD é `/dev/sda`. Confirme pelo tamanho. `mmcblk` é a memória interna. **Tudo no HD será apagado.** Se houver arquivos nele, copie-os antes.

```bash
sudo apt install -y parted
lsblk /dev/sda
```

Se alguma partição aparecer montada, desmonte (`sudo umount /dev/sda1`). Depois crie a tabela de partições e formate:

```bash
sudo wipefs -a /dev/sda
sudo parted -s /dev/sda mklabel gpt mkpart dados ext4 0% 100%
sudo mkfs.ext4 -L dados /dev/sda1
```

Montagem automática:

```bash
sudo mkdir -p /srv/arquivos
echo 'LABEL=dados /srv/arquivos ext4 defaults,nofail,noatime 0 2' | sudo tee -a /etc/fstab
sudo systemctl daemon-reload
sudo mount -a
findmnt /srv/arquivos
```

O último comando deve mostrar o HD. Se não mostrar, não continue.

```bash
sudo chown $USER:$USER /srv/arquivos
```

### Trocar o pendrive pelo HD (quem já montou com pendrive)

1. Copie os arquivos da pasta compartilhada para o computador.
2. `sudo poweroff`, retire o pendrive e conecte o HD.
3. Ligue a box e formate o HD com os comandos acima, usando o mesmo nome `dados`.
4. **Não repita** a linha do `fstab` nem a configuração do Samba: elas continuam valendo. Rode apenas:

```bash
sudo systemctl daemon-reload
sudo mount -a
findmnt /srv/arquivos
sudo chown $USER:$USER /srv/arquivos
sudo systemctl restart smbd
```

5. Copie os arquivos de volta.

## 8. Pasta compartilhada (Samba)

```bash
sudo apt install -y samba
printf '\n[arquivos]\n path = /srv/arquivos\n read only = no\n valid users = %s\n veto files = /lost+found/\n' "$USER" | sudo tee -a /etc/samba/smb.conf
testparm -s
sudo smbpasswd -a $USER
sudo systemctl restart smbd
```

Se perguntar sobre WINS via DHCP, responda **Não**. Rode o `printf` uma única vez.

No Windows, digite no Explorador: `\\IP_DA_BOX\arquivos`

## 9. Acesso de fora (Tailscale)

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

Abra o link mostrado, entre na sua conta e autorize a box. Depois:

```bash
tailscale ip -4
```

1. Instale o Tailscale no PC e no celular (https://tailscale.com/download), na **mesma conta**.
2. No [painel](https://login.tailscale.com/admin/machines), na box, escolha **Disable key expiry**.
3. Ative a verificação em duas etapas na conta usada para entrar.

Acessos, com o IP `100.x.y.z` do Tailscale:

```
\\100.x.y.z\arquivos
ssh SEU_USUARIO@100.x.y.z
```

No celular, use um gerenciador de arquivos com suporte a SMB (pasta compartilhada `arquivos`).

**Unidade fixa no Windows:** *Este Computador* > *Mapear unidade de rede* > `\\100.x.y.z\arquivos`, marcando *Reconectar-se na entrada* e *Conectar usando credenciais diferentes*.

## 10. Conferir

```bash
sudo reboot
```

Reconecte e rode:

```bash
systemctl is-active tailscaled smbd
findmnt /srv/arquivos
```

Esperado: `active` duas vezes e a linha do HD.

Teste também:

- acesso pelo celular usando dados móveis;
- se a box liga sozinha ao voltar a energia (`sudo poweroff`, tire e recoloque a fonte).

## 11. Atualizações de segurança automáticas

Com o kernel travado (passo 6), instale e ative:

```bash
apt-mark showhold
sudo apt update && sudo apt install -y unattended-upgrades
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' | sudo tee /etc/apt/apt.conf.d/20auto-upgrades
sudo unattended-upgrade --dry-run --debug 2>&1 | tail -n 20
systemctl list-timers 'apt-daily*' --no-pager
```

Cobrem os pacotes do Debian. Os pacotes do Armbian e o Tailscale ficam de fora, e a box não reinicia sozinha.

## 12. Painel do servidor

O arquivo [`painel.py`](painel.py) cria uma página, somente leitura, com temperatura, processador, memória, discos, serviços, rede e pacotes travados. Também mostra, em tempo real, a **velocidade da conexão USB do HD** (480 Mbps é o normal), a leitura e a gravação do HD, a espera pelo disco, o tráfego de rede e o resultado da verificação feita na última partida (seção 14). Uma faixa vermelha no topo avisa quando o HD não está montado ou está em USB lento. O painel só lê contadores do sistema (`/proc` e `/sys`) e não mexe no HD. No computador, dentro da pasta onde baixou o arquivo:

```powershell
scp painel.py SEU_USUARIO@IP_DA_BOX:
```

Na box:

```bash
sudo python3 painel.py --instalar
```

Acesse `http://IP_DA_BOX:8080`. A página **não pede senha**: não libere a porta 8080 no roteador.

## 13. Reservar o IP no roteador

Na box, anote o endereço do roteador (depois de `via`) e o MAC (depois de `link/ether`):

```bash
ip route | grep default
ip link show end0
```

No roteador, procure **Reserva de endereço**, *DHCP reservation* ou **Ligação DHCP** (nome no ZTE ZXHN H199A, em Rede local > LAN) e associe o MAC ao IP da box.

## 14. Verificar o HD a cada partida

O script [`verifica-usb.sh`](verifica-usb.sh) espera o HD ser montado e registra, em `/var/lib/verifica-usb.log`, a velocidade USB, erros `-71` e a temperatura. O painel mostra a última linha.

```bash
sudo cp verifica-usb.sh /usr/local/bin/verifica-usb.sh
sudo chmod +x /usr/local/bin/verifica-usb.sh
sudo tee /etc/systemd/system/verifica-usb.service >/dev/null <<'EOF2'
[Unit]
Description=Verifica o HD USB na partida
After=multi-user.target

[Service]
Type=simple
ExecStart=/usr/local/bin/verifica-usb.sh

[Install]
WantedBy=multi-user.target
EOF2
sudo systemctl daemon-reload
sudo systemctl enable verifica-usb
```

Para o Samba só iniciar com o HD montado (evita gravar na memória interna se o HD faltar):

```bash
sudo mkdir -p /etc/systemd/system/smbd.service.d
printf '[Unit]\nRequiresMountsFor=/srv/arquivos\n' | sudo tee /etc/systemd/system/smbd.service.d/montagem.conf
sudo systemctl daemon-reload
```

## Montagem com ventoinha (exemplo real)

Fotos da montagem usada neste projeto: a placa dentro da caixa original, com abertura na tampa, ventoinha de computador por cima e um interruptor que liga e desliga todo o sistema. Uma fonte de **12 V, 3 A** é ligada na entrada de um conversor de tensão (*step-down*), que reduz para os 5 V da placa. A etiqueta com o MAC da placa foi coberta nas fotos.

| | |
|---|---|
| ![Montagem pronta: box com ventoinha em cima, HD ao lado](fotos/montagem-pronta.jpg) | ![Placa da box por dentro](fotos/placa-por-dentro.jpg) |
| Montagem pronta, com ventoinha e HD externo | Placa da box por dentro |
| ![Caixa aberta com conversor de tensão e ventoinha](fotos/caixa-aberta-conversor.jpg) | ![Abertura da ventoinha e conversor de tensão](fotos/ventoinha-e-conversor.jpg) |
| Caixa aberta: entrada de energia, conversor e ventoinha | Abertura feita na tampa para a ventoinha |

**Resultado medido (cópia de arquivo grande, caixa fechada):** de 46 a 47 °C com a ventoinha, contra 69 a 71 °C sem ela e cerca de 55 °C com a caixa aberta. A proteção térmica não foi acionada e a cópia ficou em cerca de 4 MB/s. Com a rotação da ventoinha reduzida para diminuir o ruído, a placa ficou em cerca de 51 °C em repouso e chegou a 57 °C no pico de uma cópia grande. Em outra cópia, com a box ligada direto ao roteador e num dia muito quente, o painel mostrou um pico de 60 °C, ainda sem acionar a proteção térmica.

**Cuidados com essa montagem** (ela mexe na alimentação da placa):

- Ajuste o conversor para **5,0 V com um multímetro antes de ligá-lo à placa**; tensão alta queima a box.
- Use um conversor de pelo menos 3 A e confira a polaridade dos fios.
- Ligue **uma única fonte** por vez: nunca a original e o conversor juntos.
- Um capacitor de 470 a 1000 µF e um fusível na entrada ajudam na segurança.
- A ventoinha de 12 V fica ligada na entrada de 12 V, junto com a entrada do conversor, e não nos 5 V da placa (onde não giraria direito).
- Com o interruptor, desligue a box só quando não houver cópia em andamento; cortar a energia com o HD em uso pode corromper os dados.

## Case (planejada)

Pontos a considerar para uma caixa definitiva:

- **Ventilação:** medimos 53 °C com a box parada e até 68 °C copiando arquivos, sem redução de velocidade por calor. Faça aberturas embaixo e em cima; um dissipador no processador é uma melhoria barata.
- **Acessos:** HDMI, rede, energia, a porta USB do HD, a porta OTG e o botão reset.
- **HD:** deixe separado da placa ou em compartimento próprio, para não somar calor, e bem apoiado, sem vibração.
- **Material:** em impressão 3D, PETG suporta mais calor que PLA.
- **Isolamento:** a placa não deve encostar em metal; fixe-a com espaçadores.

Para acompanhar a temperatura: `armbianmonitor -m` (Ctrl+C para sair).

## Wi-Fi (opcional, não testado até o fim)

O chip SSV6051P foi reconhecido pelo sistema, mas a conexão não foi testada (usamos cabo ligado a um repetidor). A versão *minimal* não traz `nmtui`; a configuração é pelo netplan. Veja o nome da interface com `ip link`.

```bash
sudo nano /etc/netplan/30-wifi.yaml
```

```yaml
network:
  version: 2
  renderer: networkd
  wifis:
    NOME_DA_INTERFACE:
      dhcp4: true
      access-points:
        "NOME_DA_REDE":
          password: "SENHA_DO_WIFI"
```

```bash
sudo chmod 600 /etc/netplan/30-wifi.yaml
sudo netplan apply
```

**Nunca publique esse arquivo com a sua senha.**

## Problemas comuns

| Problema | O que fazer |
|---|---|
| RKDevTool mostra `No Devices Found` | Outra porta USB, outro cabo, segurar o reset, reinstalar o driver |
| `Download image OK`, mas não inicia | Gravar novamente em **MASKROM** |
| `systemctl` não reconhecido | O comando foi digitado no Windows; conecte por SSH antes |
| Aviso de permissão em `lost+found` | Normal em `ext4`; não apague (o `veto files` esconde) |
| Comando com barra vertical no teclado sem ajuste | `Shift` + `]` em teclado ABNT2 |

**Cópia lenta (cerca de 1 MB/s) ou HD travando:** confira a velocidade USB do HD (o painel mostra) ou, na box:

```bash
cat /sys/bus/usb/devices/*/speed
sudo dmesg | grep -i "error -71"
```

Se aparecer `12` para o HD (em vez de `480`) ou erros `-71`, troque o cabo (curto e de boa qualidade) e a porta USB, e reinicie. Em nossos testes, isso fez a cópia sair de 1 MB/s para 3 MB/s pelo Tailscale.

**Depois de desligar de forma errada, a montagem demora:** o `fsck` do HD de 1 TB pode levar vários minutos na partida e a pasta só aparece depois. É normal; aguarde. Por isso não reinicie a box durante uma cópia: o arquivo incompleto pode ser removido na verificação.

**LED apagado ou parado:** a imagem genérica pode não acionar o LED desta placa, mesmo com tudo funcionando. Use o painel para saber se a box está ligada.

## Segurança e limites

- **Não é backup.** Um HD falha sem aviso: mantenha outra cópia.
- A rede cabeada desta box é de 100 Mbit/s (limite de cerca de 10 MB/s). Pelo Tailscale, com a box ligada a um repetidor, medimos de 2,5 a 4 MB/s. Com a box ligada direto ao roteador, numa cópia de cerca de 3 GB pela rede local, a rede chegou a 10 MB/s, o limite da porta, com o HD em 480 Mbps e sem espera relevante pelo disco.
- Não abra portas no roteador.
- Use senhas fortes.
- Estando fora, não use `sudo poweroff`: não há como religar.
- Puxar a tomada com a box ligada pode corromper os dados do HD.

## Créditos

- [Armbian](https://www.armbian.com/) e a comunidade do tópico RK322x
- [Educabox](https://github.com/educabox/educabox), projeto de reaproveitamento de TV boxes na educação
- [Radxa](https://docs.radxa.com/), pela hospedagem das ferramentas Rockchip
- [Tailscale](https://tailscale.com/) e [Samba](https://www.samba.org/)
