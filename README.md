# TV Box MXQ Pro 5G como servidor de arquivos

Como transformar uma TV box MXQ Pro 5G (Rockchip RK3229) em um pequeno servidor de arquivos com Linux, acessível de casa e de fora, sem abrir portas no roteador.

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

> O projeto foi validado com um **pendrive** de teste. Os passos com HD são os mesmos, mas **ainda não foram testados** nesta box.

**Alimentação:** a porta USB da box pode não dar conta de um HD. Prefira um HD com fonte própria, ou um HD de 2,5" ligado a um hub USB alimentado.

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

## Case (planejada)

Ainda não construída. Pontos a considerar:

- **Ventilação:** a box marcou 65 °C mesmo com pouco uso. Faça aberturas embaixo e em cima, e use dissipador no processador.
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

## Segurança e limites

- **Não é backup.** Um HD falha sem aviso: mantenha outra cópia.
- A rede cabeada desta box é de 100 Mbit/s: espere cerca de 10 MB/s nas cópias, mesmo com um HD rápido.
- Não abra portas no roteador.
- Use senhas fortes.
- Estando fora, não use `sudo poweroff`: não há como religar.
- Puxar a tomada com a box ligada pode corromper os dados do HD.

## Créditos

- [Armbian](https://www.armbian.com/) e a comunidade do tópico RK322x
- [Educabox](https://github.com/educabox/educabox), projeto de reaproveitamento de TV boxes na educação
- [Radxa](https://docs.radxa.com/), pela hospedagem das ferramentas Rockchip
- [Tailscale](https://tailscale.com/) e [Samba](https://www.samba.org/)
