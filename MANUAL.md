# Manual de instalação: servidor de arquivos com TV box


> **Leia antes de começar: a box pode parar de funcionar e não ter volta.** Este procedimento **apaga o Android de fábrica, sem backup**, e não dá para restaurar o sistema original, porque a cópia dele não é feita aqui. Uma gravação errada, uma queda de energia durante a gravação ou um defeito na memória interna pode deixar a box sem iniciar. Em geral ainda dá para tentar regravar em modo MASKROM, mas isso não é garantido. Faça por sua conta e risco, só com uma box que você aceite perder, e sem pressa.

## 1. Acessar o HD no computador e no celular

O HD aparece como uma pasta de rede chamada `arquivos`, aberta com o protocolo SMB, que Windows, Mac, Linux, Android e iPhone já entendem. Esta parte vale depois que a box estiver pronta (seções 2 a 6); ela vem primeiro porque é o uso do dia a dia.

**O que você precisa ter em mãos**

- A box ligada, com o HD conectado.
- O **usuário e a senha do Samba** (o usuário criado na box e a senha definida com `smbpasswd`, na seção 6).
- O endereço da box: `IP_DA_BOX` quando estiver em casa (por exemplo `192.168.x.x`, o que aparece no comando `ip a`) ou o IP `100.x.y.z` do Tailscale quando estiver fora (seção 7). Para o endereço de casa não mudar, reserve o IP no roteador (seção 8).

| Aparelho | Onde digitar | Endereço |
| --- | --- | --- |
| Windows | Explorador de Arquivos, barra de endereço | `\\IP_DA_BOX\arquivos` |
| Mac | Finder, menu Ir > Conectar ao Servidor (Cmd+K) | `smb://IP_DA_BOX/arquivos` |
| Linux | Gerenciador de arquivos, Ctrl+L | `smb://IP_DA_BOX/arquivos` |
| Android | App gerenciador de arquivos com SMB | host `IP_DA_BOX`, pasta `arquivos` |
| iPhone e iPad | App Arquivos, Conectar ao Servidor | `smb://IP_DA_BOX` |

Fora de casa, troque `IP_DA_BOX` pelo IP do Tailscale e mantenha o Tailscale ligado no aparelho.

### No computador com Windows

1. Abra o Explorador de Arquivos (tecla Windows + E).
2. Clique na barra de endereço, digite `\\IP_DA_BOX\arquivos` e tecle Enter.
3. Informe o usuário e a senha do Samba e marque **Lembrar minhas credenciais**.
4. Para ter uma letra de unidade fixa: clique com o botão direito em *Este Computador* > *Mapear unidade de rede*, escolha uma letra, digite o mesmo endereço e marque *Reconectar-se na entrada* e *Conectar usando credenciais diferentes*.

### No Mac

1. No Finder, tecle Cmd+K.
2. Digite `smb://IP_DA_BOX/arquivos` e clique em **Conectar**.
3. Escolha *Usuário registrado*, informe o usuário e a senha do Samba e, se quiser, marque para guardar no chaveiro.

### No celular Android

> **Antes de tudo, ligue o Tailscale no celular.** Fora de casa (e sempre que usar o IP `100.x.y.z`), sem ele a conexão dá “tempo esgotado”. Confira se o ícone de chave aparece na barra de notificações.

O Android não traz um acesso SMB nativo no gerenciador de arquivos. Instale um aplicativo de arquivos com suporte a rede (SMB), como o CX Explorer ou o Solid Explorer, e configure assim:

1. No aplicativo, procure a opção de **adicionar um local de rede** ou **SMB / Rede local**.
2. Informe o servidor `IP_DA_BOX` (ou o IP do Tailscale, fora de casa).
3. Em pasta compartilhada, ou *share*, digite `arquivos`.
4. Informe o usuário e a senha do Samba, salve e abra a conexão.

Os nomes das opções mudam de um aplicativo para outro, mas os quatro dados pedidos são sempre esses.

**CX Explorer (testado neste projeto):** na aba **Rede**, adicione uma conexão **SMB** e preencha *Host* (`IP_DA_BOX`, ou o IP do Tailscale fora de casa), *Nome de usuário* e *Senha* (a do Samba), com **Anônimo desmarcado**. Toque em **OK** e abra a pasta `arquivos`. O campo **Mais** guarda a pasta compartilhada e a porta (445). Outros aplicativos gratuitos com SMB: Material Files (código aberto) e X-plore File Manager.

**Fora de casa, instale também o aplicativo Tailscale no celular**, entre com a mesma conta da box e deixe-o conectado. Sem ele, o IP `100.x.y.z` não existe para o aparelho e a conexão dá “tempo esgotado”.

### No iPhone ou iPad

> **Antes de tudo, ligue o Tailscale no iPhone.** Fora de casa (e sempre que usar o IP `100.x.y.z`), sem ele a conexão dá “tempo esgotado”. Confira se o indicador de VPN aparece no topo da tela.

O aplicativo **Arquivos**, que já vem no aparelho, faz a conexão:

1. Abra o aplicativo Arquivos e vá na aba **Navegar**.
2. Toque nos três pontinhos (…) no canto superior e em **Conectar ao Servidor**.
3. Digite `smb://IP_DA_BOX` e toque em **Conectar**.
4. Escolha **Usuário registrado**, informe o usuário e a senha do Samba e toque em **Avançar**.
5. O servidor passa a aparecer em *Compartilhado*; abra-o e entre na pasta `arquivos`.

### Fora de casa (computador e celular)

1. Instale o aplicativo Tailscale no computador e no celular (tailscale.com/download), entrando na **mesma conta** usada na box.
2. Deixe o Tailscale conectado no aparelho.
3. Use os mesmos passos acima, mas com o IP `100.x.y.z` da box no lugar de `IP_DA_BOX`.

### Se não abrir

- Confirme que a box está ligada e que o painel (`http://IP_DA_BOX:8080`) abre.
- Confirme o usuário e a senha **do Samba**, não os da sua conta Microsoft ou Apple.
- No Windows, se o erro persistir depois de trocar a senha, use *Conectar usando credenciais diferentes* e informe o usuário de novo.
- Fora de casa, confira se o Tailscale aparece como conectado nos dois aparelhos.
- Se a pasta abre vazia ou dá erro de gravação, o HD pode não estar montado: veja o painel e a seção de problemas comuns.

## 2. Visão geral e material necessário

Este manual transforma uma TV box MXQ Pro 5G (Rockchip RK3229) em um pequeno servidor de arquivos com Linux, acessível em casa e de fora, sem abrir portas no roteador.

> **Aviso:** o procedimento **apaga o Android da box, sem backup**, e pode inutilizar o aparelho. Faça por sua conta e risco.

TV boxes genéricas não homologadas podem vir com malware de fábrica, como o BadBox 2.0, alvo de alerta da Anatel. Trocar o sistema remove o Android de fábrica e dá um novo uso ao equipamento.

### Hardware testado

| Item | Valor |
| --- | --- |
| Placa | `RK3229_MXQ_5G_BT V1.0` (200117) |
| Processador | Rockchip RK3229, 32 bits |
| RAM | 1 GB |
| Armazenamento | eMMC de 8 GB (Samsung, 7456 MB) |
| Rede | Ethernet de 100 Mbit/s |
| Wi-Fi | SSV6051P, só 2,4 GHz (não usado neste manual) |
| Sistema | Armbian community 26.11.0-trunk, Debian 13 (trixie), kernel 6.18.64, *minimal* |

Há muitas versões vendidas como “MXQ Pro”. **Abra a sua e confira o código impresso na placa.** Se a memória for NAND em vez de eMMC, este manual não se aplica.

### Material

| Item | Observação |
| --- | --- |
| TV box e fonte | Normalmente 5 V, 2 A; confira a etiqueta |
| Cabo USB macho-macho (A-A) | Para gravar o sistema a partir do computador |
| Computador com Windows | Para gravar e, depois, acessar os arquivos |
| TV ou monitor HDMI e teclado USB | Só para a primeira configuração |
| Cabo de rede | A rede cabeada é a usada pela box |
| HD externo USB | Será formatado; use um cabo curto e de boa qualidade |
| Ventoinha, fonte de 12 V e conversor para 5 V | Opcional, para fechar a caixa (seção 9) |

### Etapas, em resumo

1. Baixar os arquivos e gravar o Armbian na memória da box (seção 3).
2. Acessar a box por SSH e atualizar (seção 4).
3. Formatar o HD e montá-lo automaticamente (seção 5).
4. Compartilhar a pasta pela rede com o Samba (seção 6).
5. Liberar o acesso de fora com o Tailscale (seção 7).
6. Ativar atualizações automáticas, painel de status e verificação do HD (seção 8).

## 3. Instalar o Armbian na box

O sistema é gravado na memória interna (eMMC) pelo computador, com a box ligada por um cabo USB macho-macho. O ponto que decide o resultado: **grave em modo MASKROM**.

### 3.1 Baixar os arquivos

| Arquivo | Onde |
| --- | --- |
| Imagem `rk322x-box`, trixie, *current*, *minimal* (`.img.xz`) | [github.com/armbian/community/releases](https://github.com/armbian/community/releases/) |
| `rk322x_loader_v1.10.238_256.bin` | [Tópico RK322x no fórum do Armbian](https://forum.armbian.com/topic/34923-csc-armbian-for-rk322x-tv-box-boards/) (pode exigir conta) |
| `DriverAssitant_v5.14.zip` e `RKDevTool_Release_v2.86.zip` | [dl.radxa.com/tools/windows](https://dl.radxa.com/tools/windows/) |
| 7-Zip | [7-zip.org](https://www.7-zip.org/) |

Extraia os `.zip` e o `.img.xz` (resultado: um `.img` de cerca de 1,4 GB). Depois instale o driver: `DriverInstall.exe`, como administrador, botão **Install Driver**.

### 3.2 Conectar a box ao computador

1. Deixe a fonte da box **desconectada**.
2. Abra o `RKDevTool.exe`.
3. **Segure o botão reset** (no fundo da entrada AV ou na placa) e ligue o cabo USB na box e no PC.
4. Solte quando aparecer `Found One LOADER Device` ou `MASKROM`.

Só uma das portas USB da box (a OTG) funciona para isso. Teste uma por uma.

**Confira a memória antes de gravar:** na aba *Advanced Function*, use **ReadFlashInfo**. No teste, a eMMC mostrou fabricante Samsung, 7456 MB, bloco de 512 KB e página de 2 KB.

### 3.3 Gravar o Armbian

1. Se estiver em **LOADER**, vá em *Advanced Function* > **Go Maskrom**.
2. Na aba *Download Image*, configure:

| Marcada | Endereço | Nome | Arquivo |
| --- | --- | --- | --- |
| Sim | `0x00000000` | loader | `rk322x_loader_v1.10.238_256.bin` |
| Sim | `0x00000000` | armbian | a imagem `.img` |

3. Desmarque as demais linhas e marque **Write by Address**.
4. Clique em **Run** e espere `Download image OK`. Não mexa no cabo.

> Gravando em modo LOADER, o programa mostrou `Download image OK`, mas a box não iniciou. Em MASKROM funcionou.

### 3.4 Primeira inicialização

1. Desconecte o cabo USB.
2. Ligue o HDMI, o teclado, a rede e, por último, a fonte. Espere alguns minutos (o LED pode ficar apagado).
3. No assistente, crie a senha do `root` e um usuário comum. Idioma: `pt_BR.UTF-8`. Fuso: `America/Sao_Paulo`.

Ajuste do teclado brasileiro:

```bash
sudo dpkg-reconfigure keyboard-configuration
sudo setupcon
```

Se a TV cortar as bordas da imagem, procure a opção *Just Scan*, *1:1* ou *Original* no menu de imagem da TV.

## 4. Acesso por SSH e atualização

Depois da primeira inicialização, a box passa a ser controlada pelo computador, sem TV nem teclado.

### 4.1 Acessar pela rede (SSH)

Na box, descubra o IP (linha `inet` da interface de rede) e teste a internet:

```bash
ip a
ping -c 3 google.com
```

No computador (PowerShell), troque `SEU_USUARIO` e `IP_DA_BOX`:

```bash
ssh SEU_USUARIO@IP_DA_BOX
```

Se, ao colar um comando, aparecer `^[[200~` e “comando não encontrado”, **digite** a linha abaixo e cole novamente:

```bash
bind 'set enable-bracketed-paste off'
```

### 4.2 Travar o kernel e atualizar

A combinação de kernel e boot instalada funcionou. Travar esses pacotes evita que uma atualização mude isso.

```bash
sudo timedatectl set-timezone America/Sao_Paulo
sudo apt-mark hold $(dpkg-query -W -f='${Package}\n' 'linux-image-*' 'linux-dtb-*' 'linux-u-boot-*')
sudo apt update && sudo apt upgrade -y
sudo reboot
```

Erros sobre `linux-image-armbian` e `linux-dtb-armbian` no `apt-mark` podem ser ignorados, desde que os três pacotes `-current` apareçam como retidos (`apt-mark showhold`).

Pacotes travados deixam de receber correções. Para liberar um deles no futuro, use `sudo apt-mark unhold NOME_DO_PACOTE`.

### 4.3 Reservar o IP no roteador

Para o endereço da box não mudar quando o roteador reiniciar, reserve o IP. Na box, anote o endereço do roteador (depois de `via`) e o MAC (depois de `link/ether`):

```bash
ip route | grep default
ip link show end0
```

No roteador, procure **Reserva de endereço**, *DHCP reservation* ou **Ligação DHCP** (no ZTE ZXHN H199A, em Rede local > LAN) e associe o MAC ao IP da box. Esse passo é o que mantém o `\\IP_DA_BOX\arquivos` sempre válido em casa.

**Nunca publique prints ou fotos com a senha do roteador ou o MAC da box.**

## 5. Preparar o HD externo

O HD é formatado em `ext4` e montado sempre em `/srv/arquivos`. Testado com um **Seagate Expansion Portable de 1 TB** (2,5", USB) alimentado pela própria box: uma cópia de cerca de 3 GB terminou sem erros no disco, com o SHA256 conferindo.

**Alimentação:** nos testes, a box alimentou o HD de 2,5", mas isso depende do disco e da fonte. Se houver estalos, desconexões ou reinícios, use um HD com fonte própria ou um hub USB alimentado.

### 5.1 Identificar o disco

Desligue a box, conecte somente o HD, ligue e identifique o disco:

```bash
lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINT
```

> **Cuidado:** nos comandos abaixo o HD é `/dev/sda`. Confirme pelo tamanho. `mmcblk` é a memória interna. **Tudo no HD será apagado.** Se houver arquivos nele, copie-os antes.

### 5.2 Formatar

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

### 5.3 Montagem automática

```bash
sudo mkdir -p /srv/arquivos
echo 'LABEL=dados /srv/arquivos ext4 defaults,nofail,noatime 0 2' | sudo tee -a /etc/fstab
sudo systemctl daemon-reload
sudo mount -a
findmnt /srv/arquivos
```

O último comando deve mostrar o HD. Se não mostrar, não continue. Depois dê a posse da pasta ao seu usuário:

```bash
sudo chown $USER:$USER /srv/arquivos
```

### 5.4 Verificar a velocidade USB

O HD deve estar conectado em **480 Mbps**. Se estiver em 12 Mbps, a cópia fica em cerca de 1 MB/s:

```bash
cat /sys/bus/usb/devices/*/speed
sudo dmesg | grep -i "error -71"
```

Se aparecer `12` para o HD ou erros `-71`, troque o cabo (curto e de boa qualidade) e a porta USB e reinicie. Nos testes, isso levou a cópia de 1 MB/s para 3 MB/s pelo Tailscale.

### 5.5 Trocar um pendrive pelo HD (quem já montou com pendrive)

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

## 6. Pasta compartilhada (Samba)

O Samba publica a pasta `/srv/arquivos` na rede com o nome `arquivos`. Sem esta etapa, a seção 1 não funciona.

```bash
sudo apt install -y samba
printf '\n[arquivos]\n path = /srv/arquivos\n read only = no\n valid users = %s\n veto files = /lost+found/\n' "$USER" | sudo tee -a /etc/samba/smb.conf
testparm -s
sudo smbpasswd -a $USER
sudo systemctl restart smbd
```

Se o instalador perguntar sobre WINS via DHCP, responda **Não**. Rode o `printf` **uma única vez**: repetir duplica o bloco `[arquivos]`.

O `smbpasswd` pede a senha que você usará para abrir a pasta no computador e no celular. Pode ser diferente da senha de login da box.

Teste no Windows digitando no Explorador `\\IP_DA_BOX\arquivos` (passo a passo na seção 1).

### Esconder a pasta pessoal do usuário

Por padrão, o Samba também publica a pasta pessoal de cada usuário (seu próprio nome), que fica na memória interna de 7 GB e não no HD. Isso confunde nos aplicativos de celular e convida a gravar no lugar errado. Para deixar só a pasta `arquivos`, comente a seção `[homes]`, com backup e conferindo antes de aplicar:

```bash
sudo cp /etc/samba/smb.conf /etc/samba/smb.conf.bak
sudo awk '/^\[homes\]/{h=1;print ";" $0;next} /^\[/{h=0} h&&NF&&!/^[[:space:]]*[;#]/{print ";" $0;next} {print}' /etc/samba/smb.conf | sudo tee /etc/samba/smb.conf.new >/dev/null
testparm -s /etc/samba/smb.conf.new 2>/dev/null | grep -E "^\["
```

O resultado deve listar `[global]` e `[arquivos]`, sem `[homes]`. Se `[arquivos]` não aparecer, pare. Se estiver certo:

```bash
sudo cp /etc/samba/smb.conf.new /etc/samba/smb.conf
sudo systemctl restart smbd
```

Para desfazer: `sudo cp /etc/samba/smb.conf.bak /etc/samba/smb.conf` e `sudo systemctl restart smbd`.

### Samba só com o HD montado

Se a box iniciar sem o HD, o Samba poderia gravar arquivos na memória interna sem aviso. Para impedir, faça o Samba depender da montagem:

```bash
sudo mkdir -p /etc/systemd/system/smbd.service.d
printf '[Unit]\nRequiresMountsFor=/srv/arquivos\n' | sudo tee /etc/systemd/system/smbd.service.d/montagem.conf
sudo systemctl daemon-reload
```

## 7. Acesso de fora de casa (Tailscale)

O Tailscale cria uma rede privada entre a box, o computador e o celular, sem abrir nenhuma porta no roteador.

### 7.1 Instalar na box

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

Abra o link mostrado, entre na sua conta e autorize a box. Depois anote o IP dela:

```bash
tailscale ip -4
```

### 7.2 Instalar nos outros aparelhos

1. Instale o Tailscale no computador e no celular ([tailscale.com/download](https://tailscale.com/download)), na **mesma conta**.
2. No [painel de administração](https://login.tailscale.com/admin/machines), na linha da box, escolha **Disable key expiry**. Sem isso, a box perde o acesso depois de alguns meses.
3. Ative a verificação em duas etapas na conta usada para entrar.

### 7.3 Usar

Com o IP `100.x.y.z` do Tailscale:

```
\\100.x.y.z\arquivos
ssh SEU_USUARIO@100.x.y.z
```

No celular, use as instruções da seção 1 com o IP `100.x.y.z`. Na primeira vez, confira o acesso **com dados móveis**, e não só no Wi-Fi de casa.

### 7.4 Conferir tudo

Reinicie a box e confira:

```bash
sudo reboot
```

Reconecte e rode:

```bash
systemctl is-active tailscaled smbd
findmnt /srv/arquivos
```

Esperado: `active` duas vezes e a linha do HD. Teste também se a box liga sozinha quando a energia volta.

**Estando fora de casa, nunca use** `sudo poweroff`, `sudo tailscale down` nem `sudo tailscale logout`: não há como religar a box ou reconectar à distância.

## 8. Manutenção: atualizações, painel e verificação do HD

Os arquivos `painel.py` e `verifica-usb.sh` estão no repositório do projeto: [github.com/Aravechiasa/tvbox-mxq-servidor](https://github.com/Aravechiasa/tvbox-mxq-servidor).

### 8.1 Atualizações de segurança automáticas

Com o kernel travado (seção 4.2), instale e ative:

```bash
apt-mark showhold
sudo apt update && sudo apt install -y unattended-upgrades
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' | sudo tee /etc/apt/apt.conf.d/20auto-upgrades
sudo unattended-upgrade --dry-run --debug 2>&1 | tail -n 20
systemctl list-timers 'apt-daily*' --no-pager
```

Cobrem os pacotes do Debian. Os pacotes do Armbian e o Tailscale ficam de fora, e a box não reinicia sozinha. Quando o painel indicar “Reinício pendente: sim”, reinicie em um momento sem cópia em andamento.

### 8.2 Painel do servidor

O `painel.py` cria uma página somente leitura com temperatura, processador, memória, discos, serviços, rede e pacotes travados. Mostra também, em tempo real:

- a **velocidade da conexão USB do HD** (480 Mbps é o normal, em vermelho se for outra);
- a leitura e a gravação do HD, em MB/s;
- a espera pelo disco e o tráfego de rede;
- a linha da última verificação feita na partida (item 8.3);
- uma faixa vermelha no topo quando o HD não está montado ou está em USB lento.

No computador, dentro da pasta onde baixou o arquivo (PowerShell **do computador**, não o que está logado na box):

```powershell
scp painel.py SEU_USUARIO@IP_DA_BOX:painel.py
```

Depois, na box:

```bash
sudo python3 painel.py --instalar
```

Acesse `http://IP_DA_BOX:8080`. Rodar o comando de novo atualiza o painel. A página **não pede senha**: não libere a porta 8080 no roteador.

### 8.3 Verificar o HD a cada partida

O `verifica-usb.sh` espera o HD ser montado e registra, em `/var/lib/verifica-usb.log`, a velocidade USB, a contagem de erros `-71` e a temperatura. O painel mostra a última linha. Copie o script para a box (como no painel) e, na box:

```bash
sudo cp verifica-usb.sh /usr/local/bin/verifica-usb.sh
sudo chmod +x /usr/local/bin/verifica-usb.sh
sudo tee /etc/systemd/system/verifica-usb.service >/dev/null <<'EOF'
[Unit]
Description=Verifica o HD USB na partida
After=multi-user.target

[Service]
Type=simple
ExecStart=/usr/local/bin/verifica-usb.sh

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable verifica-usb
```

### 8.4 Rotina do dia a dia

| Situação | O que fazer |
| --- | --- |
| Acessar a box | `ssh SEU_USUARIO@IP_DA_BOX` (de fora, com o IP do Tailscale) |
| Reiniciar | `sudo reboot` |
| Desligar (só em casa) | `sudo poweroff` |
| Ver a temperatura | `armbianmonitor -m` (Ctrl+C para sair) ou o painel |
| Conferir o HD montado | `findmnt /srv/arquivos` |

Não reinicie a box durante uma cópia: o arquivo incompleto pode ser removido na verificação do disco.

## 9. Montagem física: ventoinha e alimentação

Fechada na caixa e sem ventilação, a placa chegou a 69 a 71 °C. Com uma ventoinha na tampa, ficou em 46 a 47 °C copiando arquivos. Esta seção descreve a montagem usada no projeto; as fotos estão na pasta `fotos` do [repositório](https://github.com/Aravechiasa/tvbox-mxq-servidor).

| Situação | Temperatura da placa |
| --- | --- |
| Caixa fechada, sem ventoinha, apagando arquivo | 69 a 71 °C |
| Caixa aberta, copiando arquivo | cerca de 55 °C |
| Caixa fechada, com ventoinha, copiando arquivo | 46 a 47 °C |

Nos três casos a proteção térmica não foi acionada. Com a ventoinha, a cópia ficou em cerca de 4 MB/s. Depois de reduzir a rotação da ventoinha para diminuir o ruído, a placa ficou em cerca de 51 °C em repouso e chegou a 57 °C no pico de uma cópia grande, ainda sem acionar a proteção térmica. Se o pico passar de uns 65 °C, aumente um pouco a rotação. Em outra cópia, com a box ligada direto ao roteador e num dia muito quente, o painel mostrou um pico de 60 °C, ainda sem acionar a proteção térmica.

### Como foi montado

- A placa fica dentro da caixa original, com uma abertura recortada na tampa e uma ventoinha de computador por cima.
- Um interruptor liga e desliga todo o sistema.
- Uma fonte de **12 V, 3 A** alimenta a ventoinha de 12 V e a entrada de um conversor de tensão (*step-down*), que reduz para **5 V** e alimenta a placa.
- O HD externo é ligado a uma porta USB da box por um cabo curto.

### Cuidados (a montagem mexe na alimentação da placa)

- Ajuste o conversor para **5,0 V com um multímetro antes de ligá-lo à placa**: tensão alta queima a box.
- Use um conversor de pelo menos 3 A e confira a polaridade dos fios.
- Ligue **uma única fonte** por vez: nunca a original e o conversor juntos.
- Um capacitor de 470 a 1000 µF e um fusível na entrada ajudam na segurança.
- Uma ventoinha de 12 V fica na entrada de 12 V, junto com o conversor; nos 5 V da placa ela não giraria direito.
- Use o interruptor só quando não houver cópia em andamento: cortar a energia com o HD em uso pode corromper os dados.
- Puxar a tomada com a box ligada pode corromper os dados do HD.

## 10. Problemas comuns

| Problema | O que fazer |
| --- | --- |
| RKDevTool mostra `No Devices Found` | Outra porta USB, outro cabo, segurar o reset, reinstalar o driver |
| `Download image OK`, mas a box não inicia | Gravar novamente em **MASKROM** |
| `systemctl` não reconhecido | O comando foi digitado no Windows; conecte por SSH antes |
| `sudo` desabilitado no Windows | Mesmo motivo: `sudo` só vale na janela logada na box (`usuario@rk322x-box`) |
| `scp` dá erro de caminho `/home/...\Downloads` | O `scp` foi digitado na janela da box; use uma janela do PowerShell do computador |
| Aviso de permissão em `lost+found` | Normal em `ext4`; não apague (o `veto files` esconde) |
| Barra vertical (\` | \`) não aparece no teclado |
| A pasta não abre ou pede senha | Confirme o usuário e a senha **do Samba** (`smbpasswd`) |
| Pasta abre, mas não grava | `sudo chown $USER:$USER /srv/arquivos` e `sudo systemctl restart smbd` |
| Não consigo acessar de fora | Tailscale conectado nos dois aparelhos? Chave expirada? (veja 7.2) |

### Cópia lenta (cerca de 1 MB/s) ou HD travando

Confira a velocidade USB do HD (o painel mostra) ou, na box:

```bash
cat /sys/bus/usb/devices/*/speed
sudo dmesg | grep -i "error -71"
```

Se aparecer `12` para o HD em vez de `480`, ou erros `-71`, troque o cabo (curto, de boa qualidade) e a porta USB e reinicie.

### Depois de desligar de forma errada, a montagem demora

O `fsck` de um HD de 1 TB pode levar vários minutos na partida, e a pasta só aparece depois. É normal; aguarde. Por isso não reinicie a box durante uma cópia: o arquivo incompleto pode ser removido na verificação.

### LED apagado ou parado

A imagem genérica pode não acionar o LED desta placa, mesmo com tudo funcionando. Use o painel para saber se a box está ligada.

### O Samba mostra a pasta vazia depois de reiniciar

O HD pode não ter sido montado. Confira `findmnt /srv/arquivos` e a faixa vermelha do painel; se estiver vazio, aguarde o fim do `fsck` ou reinicie com o HD conectado antes de ligar a box.

### Aparece uma pasta com o nome do usuário, mas não o HD

É a pasta pessoal da box (memória interna), não o HD. Abra a pasta `arquivos` ou esconda a pessoal (seção 6).

### Tempo esgotado no celular ou no computador, fora de casa

O Tailscale não está conectado no aparelho, ou a box está sem rede. Confira o aplicativo Tailscale e, no computador, `tailscale status`. Se a box também não responde, confira a energia e o cabo de rede. Ligue a box direto ao roteador: um repetidor no caminho pode cair e deixar a box fora da rede.

## 11. Segurança e limites

- **Não é backup.** Um HD falha sem aviso: mantenha uma segunda cópia dos arquivos importantes em outro lugar.
- **Velocidade:** A rede cabeada desta box é de 100 Mbit/s, com limite de cerca de 10 MB/s. Pelo Tailscale, com a box ligada a um repetidor, medimos de 2,5 a 4 MB/s. Com a box ligada direto ao roteador, numa cópia de cerca de 3 GB pela rede local, a rede chegou a 10 MB/s, o limite da porta, com o HD em 480 Mbps e sem espera relevante pelo disco.
- **Portas:** não abra portas no roteador. O acesso de fora é feito só pelo Tailscale, e o painel (porta 8080) não tem senha.
- **Senhas:** use senhas fortes na box, no Samba e na conta do Tailscale (com verificação em duas etapas).
- **Fora de casa:** não use `sudo poweroff`, `sudo tailscale down` nem `sudo tailscale logout`.
- **Energia:** puxar a tomada com a box ligada, ou cortar a energia durante uma cópia, pode corromper os dados do HD.
- **Kernel travado:** os pacotes de kernel, dispositivo e boot não recebem atualizações; libere com `apt-mark unhold` só se souber o que está fazendo.
- **Fotos e prints:** antes de publicar, cubra o MAC, o número de série do HD, endereços de IP e senhas.

### Melhorias previstas

- Proteger o SSH com chave em vez de senha.
- Segunda cópia automática dos arquivos importantes em outro serviço.
- Caixa definitiva para a box e o HD, com ventilação.

## 12. Comandos do PowerShell

Há dois lugares para digitar comandos, e misturá-los é o erro mais comum. Olhe o início da linha:

| Janela | Início da linha | Para que serve |
| --- | --- | --- |
| **Computador** | `PS C:\Users\...>` | Enviar e baixar arquivos, testar a rede, mapear a unidade |
| **Dentro da box** | `SEU_USUARIO@rk322x-box:~$` | Comandos `sudo`, `systemctl`, `findmnt`, `apt` e o painel |

O `sudo` e o `systemctl` só funcionam dentro da box. Troque `SEU_USUARIO` e `IP_DA_BOX` pelos seus dados; de fora de casa, use o IP `100.x.y.z` do Tailscale.

### No computador (PS C:\\Users...>)

| O que fazer | Comando |
| --- | --- |
| Testar se a box responde | `ping IP_DA_BOX` |
| Testar se o compartilhamento está acessível | `Test-NetConnection IP_DA_BOX -Port 445` |
| Entrar na box | `ssh SEU_USUARIO@IP_DA_BOX` |
| Enviar um arquivo para a pasta do HD | `scp "$HOME\Downloads\arquivo.pdf" SEU_USUARIO@IP_DA_BOX:/srv/arquivos/` |
| Enviar uma pasta inteira | `scp -r "$HOME\Downloads\minha-pasta" SEU_USUARIO@IP_DA_BOX:/srv/arquivos/` |
| Baixar um arquivo do HD | `scp SEU_USUARIO@IP_DA_BOX:/srv/arquivos/arquivo.pdf "$HOME\Downloads"` |
| Enviar o painel para a box | `scp "$HOME\Downloads\tvbox\painel.py" SEU_USUARIO@IP_DA_BOX:painel.py` |
| Mapear a unidade Z: (pede a senha do Samba) | `net use Z: \\IP_DA_BOX\arquivos /user:SEU_USUARIO /persistent:yes` |
| Desfazer a unidade Z: | `net use Z: /delete` |
| Abrir a pasta no Explorador | `explorer \\IP_DA_BOX\arquivos` |
| Ver o Tailscale do computador | `tailscale status` |

Na primeira conexão por `ssh` ou `scp`, o PowerShell pergunta se confia no servidor: digite `yes` e tecle Enter. A senha pedida é a da conta da box, e ela não aparece enquanto você digita.

Para copiar arquivos grandes, prefira o Explorador na pasta de rede (seção 1), que mostra a barra de progresso e a velocidade.

### Dentro da box (SEU\_USUARIO@rk322x-box:\~$)

| O que fazer | Comando |
| --- | --- |
| Sair da box e voltar ao computador | `exit` |
| Ver se o HD está montado | `findmnt /srv/arquivos` |
| Ver o espaço livre do HD | `df -h /srv/arquivos` |
| Ver a temperatura | `armbianmonitor -m` (Ctrl+C para sair) |
| Ver se os serviços estão ativos | `systemctl is-active tailscaled smbd ssh` |
| Ver a velocidade USB do HD | `cat /sys/bus/usb/devices/*/speed` |
| Ver o IP da box | `ip a` |
| Ver o IP do Tailscale | `tailscale ip -4` |
| Ver a última verificação do HD na partida | `tail -n 3 /var/lib/verifica-usb.log` |
| Reiniciar o Samba | `sudo systemctl restart smbd` |
| Instalar ou atualizar o painel | `sudo python3 painel.py --instalar` |
| Reiniciar a box | `sudo reboot` |
| Desligar a box (**só em casa**) | `sudo poweroff` |

Se a janela da box foi fechada, abra uma nova janela do PowerShell no computador e entre de novo com `ssh SEU_USUARIO@IP_DA_BOX`.
