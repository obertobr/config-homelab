# config-homelab

Configuração do servidor doméstico usando Ansible. A ideia é manter tudo no Git e rodar direto no próprio servidor: quando quiser mudar alguma coisa ou subir o sistema do zero no Debian, basta clonar o repositório e executar o playbook.

## Como uso

O Ansible roda localmente no servidor, então não preciso de outra máquina gerenciando ele. Tudo fica centralizado em [inventory/group_vars/all/vars.yml](inventory/group_vars/all/vars.yml) e as senhas/tokens em [inventory/group_vars/all/vault.yml](inventory/group_vars/all/vault.yml) (criptografado com Ansible Vault).

Na máquina nova (Debian com `git` e `ansible` instalados):

```bash
git clone https://github.com/obertobr/config-homelab.git
cd config-homelab
ansible-galaxy collection install -r requirements.yml
ansible-playbook playbooks/site.yml --ask-vault-pass -K
```

Durante a execução:
- **Disco de dados**: procura uma partição com `LABEL=homelab-disk` e monta em `/mnt/disk`. Se não encontrar (disco novo), lista os discos livres e pergunta qual preparar.
- **Tailscale**: se a máquina ainda não estiver autenticada na conta, pausa e mostra o link de login no terminal para autorizar pelo navegador.

Quando quero atualizar alguma configuração depois, edito no Git, dou `git pull` no servidor e rodo o `ansible-playbook` novamente.

## O que está configurado

**Armazenamento e mídia**
- **Samba**: compartilhamentos `geral`, `canal`, `midia` e pastas pessoais em `/mnt/disk`, com `obertobr` tendo acesso às pastas de todos e os demais isolados entre si.
- **MiniDLNA**: compartilha `/mnt/disk/midia` na rede local usando o usuário `media` (somente leitura).
- **Jellyfin**: rodando em Docker usando `/mnt/disk/midia` com monitoramento automático de novos arquivos.
- **Echo Tunes**: skill privada da Alexa e Web Player do YouTube Music em Docker (`8080` público para `/alexa` e `/stream/`, `8081` privado para o player).

**Arquivos, automação e Docker**
- **FileBrowser Quantum**: acesso web aos arquivos em `/mnt/disk`, preso em `127.0.0.1:8085` atrás do Nginx.
- **Home Assistant**: rodando em Docker (`network_mode: host`, porta `8123`).
- **Portainer CE**: gerenciamento de containers na porta `9000`.

**Monitoramento e logs**
- **Beszel (Hub + Agent)**: monitoramento leve de CPU, RAM, rede, containers e saúde S.M.A.R.T. dos discos físicos, preso em `127.0.0.1:8090` com alertas enviados por e-mail via SMTP do Gmail.
- **Cockpit**: diagnóstico do sistema, serviços e discos na porta `9090` (`cockpit-storaged` + `lm-sensors`, sobe sob demanda).
- **GoAccess**: relatório web dos acessos do Nginx disponível em `/logs/`.

**Rede e acesso remoto**
- **Nginx + Avahi (mDNS)**: proxy reverso para os domínios locais (`*.local`, ex.: `jellyfin.local`, `files.local`, `painel.local`) e para os subdomínios públicos (`hl.obertobr.space` e `*-hl.obertobr.space`).
- **Cloudflare Tunnel**: expõe o painel e os serviços web externos sem abrir portas no roteador.
- **Tailscale**: acesso privado para SSH/SMB/serviços internos, Subnet Router para alcançar dispositivos da rede local (como Moonlight) e Exit Node.

**Sistema, segurança e backup**
- **Tuning**: bloqueio de suspensão/hibernação, `zram` (`zstd`), fallback de swapfile, limites no `journald` e `fstrim.timer`.
- **Backup**: rotina diária compactando `/opt/homelab`, `smb.conf` e `minidlna.conf` em `/mnt/disk/.backups` (mantém os últimos 7).
- **Segurança**: UFW (liberando apenas as portas declaradas em `vars.yml` e a interface `tailscale0`), Fail2ban no SSH, `unattended-upgrades` e SSH configurado apenas com chave pública (`authorized_keys` gerenciado no `vars.yml`, sem login por senha).

## Sistema de login (Tinyauth e painel `/usuarios/`)

Os serviços expostos no domínio público passam pelo **Tinyauth** em `hl.obertobr.space/login`. O Nginx valida cada requisição via `auth_request` no serviço local `homelab-admin` (`127.0.0.1:8095`), que confere se o usuário logado tem permissão naquele serviço e faz a entrada automática sem pedir uma segunda senha no **FileBrowser** (cada usuário entra na sua conta e só vê as pastas que tem acesso), **Beszel**, **Portainer** e **Jellyfin**.

Exceções propositais:
- **Home Assistant** (`home-hl`): fica fora do Tinyauth para o app do celular funcionar direto.
- **Echo Tunes** (`music-hl`): apenas as rotas `/alexa`, `/stream/` e `/healthz` ficam sem Tinyauth para a Alexa e o áudio funcionarem; o player (`/`) segue protegido por login.
- **Cockpit** (`cockpit-hl`): continua usando a autenticação própria do Linux depois do Tinyauth.
- **Na rede local** (`http://homelab.local/`): o portal também usa login único do `homelab-admin` com SSO automático para `files.local`, `painel.local`, `docker.local`, `cockpit.local` e `logs.local` (além do painel `/usuarios/`), deixando apenas **Jellyfin** (`jellyfin.local`) e **Home Assistant** (`home.local`) sem essa camada localmente para os aplicativos de TV/celular conectarem direto.

Em `https://hl.obertobr.space/usuarios/` (restrito ao usuário `obertobr`) dá para criar, editar ou remover usuários extras sem mexer no Git (eles ficam salvos em `/etc/homelab/extra_users.json`), além de ajustar os serviços permitidos para os usuários padrão (`pai` e `amigos`). O botão sincroniza Linux, Samba, Tinyauth e as permissões de pasta no FileBrowser; quando uma conta é removida, a pasta pessoal só é apagada automaticamente se estiver vazia — se tiver arquivos, aparece listada na página para exclusão manual.
