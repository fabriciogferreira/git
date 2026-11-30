# Setup do host

O host (Hyprland, fone no Fifine, monitor DP-1) ficou sem screenshot e com volume irregular. Este arquivo é o mapa do que foi instalado e configurado para isso.

Overlay de sessão: `~/git/.config/` → `~/.config` (quando aplicado). O áudio do Fifine fica só nesta máquina (`~/.config/easyeffects/`).

## Docker no jarvis (host-cards)

**Problema.** Host-card / `workvm-sandbox` precisam de `/var/run/docker.sock` (`0660 root:docker`). Se o usuário sai do grupo `docker` (`gpasswd -d …` ou install script) e reinicia, `open`/`ensure` falham — às vezes com sintoma falso de “imagem ausente”, porque `docker image inspect` só devolve permission denied.

**Como ficou.** Conferir e restaurar:

```bash
getent group docker          # deve listar fabricio
id -nG                       # deve incluir docker (após re-login)
sudo usermod -aG docker "$USER"
# novo login gráfico (ou reboot); newgrp docker só cobre o shell atual
docker info                  # Server: ok
```

Se `/etc/group` já tem o usuário mas `id -nG` ainda não: a sessão nasceu antes do `usermod`. **Re-login gráfico** (ou reboot / reiniciar o Cursor sob sessão nova) — user systemd **não** consegue `SupplementaryGroups=docker` (EPERM). A bridge herda os grupos da sessão; sem re-login ela também fica sem o sock.

Sock oculto **só no Shell do agent** (footer SANDBOXING) é outro caso — ver workflow-policy **Silent sandbox** / bridge. Aqui o sock existe e o `id` sem `docker` é host real.

## GPUs NVIDIA no jarvis (3060s no host, não vfio)

**Problema.** As duas RTX 3060 (`01:00.0` PCIe 5.0, `08:00.0`) iam para `vfio-pci` no boot (`ids=10de:2504,10de:228e` no initramfs/UKI). Só a RTX 5060 (`09:00.0`, quando presente) ficava no `nvidia`. Comentar `/etc/modprobe.d/vfio.conf` sem `limine-mkinitcpio` **não** bastava — o UKI antigo ainda aplicava os IDs.

**Política.** 3060s **livres no host** (OpenCode / Ollama: `CUDA_VISIBLE_DEVICES=0,1` + `OLLAMA_SCHED_SPREAD`). Sem passthrough de GPU para guests de programação (não usamos mais).

Se alguma 3060 ainda aparecer em `vfio-pci`: limpar `ids=` em `/etc/modprobe.d/vfio.conf`, `limine-mkinitcpio`, reboot; backups antigos podem existir em `/var/lib/workvm/vfio-stash/`.

## Máquina

| Peça | O que é |
| --- | --- |
| Sessão | Hyprland (Wayland), PipeWire 1.6.9, WirePlumber 0.5.18 |
| Monitor real | `DP-1`, 1920×1080 @ 144 Hz (HKM CTR24E-BL01) |
| Saída de vídeo extra | `HDMI-A-5`, 640×480, sem EDID. Desligada |
| Fone | Saída analógica do microfone USB Fifine K690 |
| Volume do fone | 40% no sink do Fifine. Fica depois dos efeitos |

## Pacotes

| Pacote | Versão | Para quê |
| --- | --- | --- |
| `flameshot` | 14.0.0-1 | Screenshot. PrtSc abre `flameshot gui` |
| `xdg-desktop-portal` | 1.22.1-2 | Portal de screenshot. Sem um impl de Access ele não exporta a interface |
| `xdg-desktop-portal-hyprland` | 1.4.1-2 | Captura no Hyprland. Por baixo chama o `grim` |
| `xdg-desktop-portal-gtk` | 1.15.3-1 | Diálogo de permissão (Access). O portal do Hyprland não tem isso |
| `grim` | 1.5.0-2 | Captura que o portal do Hyprland usa. O Flameshot 14 não lê chave de grim no ini |
| `easyeffects` | 8.3.0-1 | Nivelar volume no fone |

Flameshot e os três portais + `grim` + EasyEffects estão no host. O Flameshot 14 não lê `useGrimAdapter` / `disabledGrimWarning`. O portal do Hyprland continua precisando do `grim`.

## Screenshot

**Problema.** No Wayland o compositor não entrega a tela sem portal. Sem o backend GTK o portal 1.22 sobe e não publica Screenshot: o Flameshot espera 30 s e aborta. Com a permissão dada, a captura ainda travava porque o `grim` da tela inteira inclui o `HDMI-A-5`.

**Como ficou.**

- PrtSc, sem modificador, executa `flameshot gui`. Bind em `.config/hypr/hyprland.lua` (live e overlay).
- Window rule `flameshot-multi-display-fix`: classe `flameshot`, monitor `DP-1`, origem `0 0`, tamanho `(monitor_w*1) (monitor_h)`, sem borda, sem arredondamento, flutuante e fixa. O fator é 1 porque só o DP-1 está em 1920×1080. A fórmula `monitor_w*N` da wiki vale para monitores da mesma resolução.
- `HDMI-A-5` desligado no mesmo `hyprland.lua`.
- O live ainda fixa o DP-1 em `1920x1080@144`. O overlay do meta-repo deixa o monitor em `preferred` / `auto` e só desliga o HDMI virtual.
- Não há `~/.config/flameshot/flameshot.ini`. As chaves `disabledGrimWarning` e `useGrimAdapter` são do Flameshot 12.

Depois de instalar o portal GTK, na primeira captura o diálogo pede permissão. Aceitar grava o “yes” em `~/.local/share/flatpak/db/screenshot`.

## Áudio

**Problema.** Trechos baixos e altos demais no fone. O EasyEffects já estava no caminho (Chrome → compressor → autogain → limiter → Fifine), mas a cadeia era quase ganho 1.

O que impedia o nivelamento:

- Autogain com silêncio em −18 dB, igual ao alvo. Abaixo disso o ganho não mexe.
- Compressor com makeup ~0. Só abaixava um pouco o que passava de −20 dB.
- Limiter com *gain boost* ligado, empurrando o som para o teto em vez de só limitar.
- A referência de volume olhava 3 s. Mexer no volume do vídeo mudava o fone na hora e a correção demorava.

**Como ficou.** Saída do EasyEffects: `alsa_output.usb-Fifine_Microphones_Fifine_K690_Microphone_REV1.0-00.analog-stereo`. O HDMI do monitor não recebe esse áudio.

Ordem: compressor → autogain → limiter.

| Efeito | Ajuste |
| --- | --- |
| Compressor | Limiar −30 dB, razão 4:1, ataque 15 ms, release 250 ms, knee −12 dB, makeup +8 dB. Modo downward |
| Autogain | Alvo −18 LUFS, silêncio −50 dB, referência momentary (400 ms), histórico 6 s |
| Limiter | Teto −1,5 dB, lookahead 5 ms, release 20 ms, *gain boost* desligado |

O volume do vídeo entra antes dessa cadeia. Um ruído 20 dB mais baixo (−45 dB contra −25 dB) saiu no fone a −20,8 dB e −21,0 dB. O slider do vídeo, depois de uma fração de segundo, não deve mudar o nível do fone. O volume do sink Fifine (40%) fica depois dos efeitos e continua sendo o volume do fone. Sussurro e grito no mesmo vídeo ainda se distinguem.

Config viva: `~/.config/easyeffects/db/` (`easyeffectsrc`, `compressorrc`, `autogainrc`, `limiterrc`). Não entra no overlay do meta-repo.

## Astah UML (distrobox)

**Problema.** Astah UML 12 exige Adoptium Temurin **25.0.3+** e **recusa JDK 26+**. O host é Omarchy/Arch; o instalador oficial é `.deb` (Debian). Java no host não é desejável só por causa do Astah.

**Como ficou.** Pacote `distrobox` 1.8.2.5 já no host (podman). Container Ubuntu 24.04 chamado `astah`, com Temurin-25.0.3+9 e o `.deb` instalados **dentro** do box. No host: launcher `~/.local/bin/astah-uml` e entrada de menu `astah* UML (on astah)`.

### Artefatos

| Onde | O quê |
| --- | --- |
| Host | `distrobox` 1.8.2.5-1 (pacman), runtime podman |
| Container | nome `astah`, imagem `ubuntu:24.04` |
| JDK no box | `/usr/lib/jvm/temurin-25` — Temurin-25.0.3+9 (LTS) |
| Astah no box | pacote `astah-uml` 12.0.0.4fa570.0 → `/usr/lib/astah_uml/`, bin `/usr/bin/astah-uml` |
| Launcher Astah | `PATH=/usr/lib/jvm/temurin-25/bin:${PATH}` no topo de `/usr/lib/astah_uml/astah-uml` |
| Host app | `~/.local/bin/astah-uml` (via `distrobox-export --bin`) |
| Host menu | `~/.local/share/applications/astah-astah_uml.desktop` |
| Ícone host | `~/.local/share/icons/astah_uml.png` |
| `.deb` fonte | `/home/fabricio/Downloads/astah-uml_12.0.0.4fa570-0_all.deb` (~161 MiB) |

### Criar / recriar o box

DNS: o stub do host (`127.0.0.53`) quebra `apt` no primeiro boot do distrobox. Passar DNS público no create:

```bash
distrobox create --name astah --image ubuntu:24.04 --yes \
  --additional-flags "--dns=1.1.1.1 --dns=8.8.8.8"
distrobox enter astah -- true   # completa o init
```

### Java (Temurin-25.0.3+9) no box

```bash
distrobox enter astah -- bash -lc '
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -qq
sudo apt-get install -y -qq ca-certificates curl tar gzip \
  libgtk-3-0 libxtst6 libxi6 libxrender1 libxext6 libx11-6 \
  libfreetype6 fontconfig desktop-file-utils

JDK_DIR=/usr/lib/jvm/temurin-25
sudo mkdir -p /usr/lib/jvm
cd /tmp
curl -fsSL -o temurin25.tar.gz \
  "https://api.adoptium.net/v3/binary/version/jdk-25.0.3%2B9/linux/x64/jdk/hotspot/normal/eclipse?project=jdk"
tar -xf temurin25.tar.gz
sudo rm -rf "$JDK_DIR"
sudo mv jdk-25.0.3+9 "$JDK_DIR"
rm -f temurin25.tar.gz

sudo update-alternatives --install /usr/bin/java java "$JDK_DIR/bin/java" 100
sudo update-alternatives --install /usr/bin/javac javac "$JDK_DIR/bin/javac" 100
sudo update-alternatives --set java "$JDK_DIR/bin/java"
sudo update-alternatives --set javac "$JDK_DIR/bin/javac"
java -version   # OpenJDK … Temurin-25.0.3+9
'
```

Não há `javaws` neste JDK — pule o passo do guia antigo.

### Astah UML (`.deb`)

O home do host já é montado no box. Aceitar o EULA do pré-install (`yes`/`no`):

```bash
distrobox enter astah -- bash -lc '
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
DEB="$HOME/Downloads/astah-uml_12.0.0.4fa570-0_all.deb"
stat "$DEB"
yes | sudo dpkg -i "$DEB"
sudo apt-get install -f -y
'
```

Se `dpkg` reclamar de dependência mesmo com Java ok: `sudo dpkg -i --force-depends "$DEB"` (equivalente ao `--nodeps` do RPM no guia).

### Runtime Java só do Astah

```bash
distrobox enter astah -- sudo sed -i \
  "/^#!\/bin\/sh/a\\
# Separate Java runtime for Astah (Adoptium Temurin-25.0.3+9)\\
PATH=/usr/lib/jvm/temurin-25/bin:\${PATH}" \
  /usr/lib/astah_uml/astah-uml
```

(Só uma vez; o arquivo já contém essas linhas nesta máquina.)

### Disponibilizar no host

```bash
distrobox enter astah -- bash -lc '
distrobox-export --app astah_uml
distrobox-export --bin /usr/bin/astah-uml --export-path "$HOME/.local/bin"
'
# Ícone legível no menu do Hyprland/Omarchy
podman cp astah:/usr/lib/astah_uml/astah_uml.png ~/.local/share/icons/astah_uml.png
sed -i "s|^Icon=.*|Icon=$HOME/.local/share/icons/astah_uml.png|" \
  ~/.local/share/applications/astah-astah_uml.desktop
```

### Uso

```bash
astah-uml                          # host → entra no box
# ou menu: "astah* UML (on astah)"
distrobox enter astah              # shell no Ubuntu do Astah
```

O `.desktop` genérico `Astah` (terminal entering distrobox) também aparece no menu — é o atalho do próprio distrobox para o container, não o app UML.

### UI toda branca (Hyprland / Wayland)

**Problema.** O app abre, mas a janela fica branca (Swing/FlatLaf no XWayland + WM tiling; às vezes escala Java ≠ 1 e pipeline OpenGL).

**Como ficou** no launcher `/usr/lib/astah_uml/astah-uml` (dentro do box):

```sh
export _JAVA_AWT_WM_NONREPARENTING=1
export GDK_BACKEND=x11
unset WAYLAND_DISPLAY
JAVA_OPTS="$JAVA_OPTS -Dsun.java2d.uiScale=1"
JAVA_OPTS="$JAVA_OPTS -Dsun.java2d.opengl=false"
```

Fontes extras no box: `fonts-liberation` `fonts-dejavu` `fonts-noto-core`. Fechar o Astah e abrir de novo com `astah-uml`.

Se ainda branco: experimentar `JAVA_OPTS` com `-Dsun.java2d.xrender=false` no mesmo launcher, ou rule Hyprland `windowrulev2 = float, class:^(com-change_vision-jude)` (classe exata via `hyprctl clients`).
