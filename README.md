# Provisionamento e Configuração Automatizada (Terraform + Ansible)

Projeto da disciplina **Gerência de Configuração e Infraestrutura como Código (TSIN36E)** - UTFPR Toledo.
Construído sobre o projeto de exemplo do professor (Terraform + libvirt + cloud-init).

**Day 0** (Terraform): rede isolada + 3 VMs. **Day 1** (Ansible, executado no próprio host): PostgreSQL, aplicação Flask e proxy Nginx. Nenhum acesso manual via SSH às VMs.

```
Navegador ──:80──> [nginx] ──:8080──> [app: Flask+gunicorn/systemd] ──:5432──> [db: PostgreSQL]
        rede isolada libvirt (NAT) 10.10.20.0/24, DHCP + DNS gerenciados pelo libvirt
```

## Estrutura

| Arquivo | Função |
|---|---|
| `providers.tf` | Providers `libvirt` 0.8.3, `null` e `local` |
| `variables.tf` / `terraform.tfvars` | Entradas: chaves SSH, imagem, rede `10.10.20.0/24`, mapa `vms` (app, nginx, db) |
| `main.tf` | Rede, volumes (base + disco por VM), cloud-init, domínios (`for_each`) e geração do inventário |
| `cloud_init.yaml` / `network_config.cfg` | Usuário `ansible`, chave SSH, hostname, DHCP |
| `inventory.tftpl` | Template do inventário, preenchido com os IPs reais |
| `outputs.tf` | IPs das VMs e URL da aplicação |
| `playbooks/inventory.ini` | **Gerado pelo Terraform** (grupos `appserver`, `proxyserver`, `dbserver`) |
| `playbooks/ansible.cfg` | Configuração do Ansible (host key checking desligado) |
| `playbooks/group_vars/all.yaml` | Variáveis do banco e da aplicação |
| `playbooks/site.yaml` | Playbook: esperar VMs → PostgreSQL → app → Nginx → teste |
| `playbooks/templates/` | `app.py`, unit systemd, env da aplicação, config do Nginx |

## Pré-requisitos

```bash
sudo apt install -y qemu-kvm libvirt-daemon-system libvirt-clients bridge-utils virt-manager cloud-image-utils ansible
# erro de permissão ao subir a VM: /etc/libvirt/qemu.conf -> security_driver = "none"
sudo systemctl restart libvirtd
export LIBVIRT_DEFAULT_URI="qemu:///system"
```
Terraform instalado, imagem cloud Ubuntu baixada (ajuste `image_source_path` no `terraform.tfvars`) e chave SSH em `~/.ssh/id_ed25519`.
Se usar só `ansible-core`: `ansible-galaxy collection install community.postgresql`.

## Execução

```bash
# Day 0
terraform init           # baixa os providers (atualiza o lock file com o provider "local")
terraform apply          # cria rede + 3 VMs e gera playbooks/inventory.ini
terraform apply          # 2ª vez: "No changes" (idempotência)

# Day 1
cd playbooks
ansible all -m ping
ansible-playbook site.yaml   # 1ª vez: vários "changed"
ansible-playbook site.yaml   # 2ª vez: changed=0 em todos os hosts

# Teste
cd .. && terraform output url_aplicacao
curl http://<ip-nginx>/
curl -X POST -d "text=teste" http://<ip-nginx>/notes
curl http://<ip-nginx>/api/notes
```

Remover tudo: `terraform destroy`.

## Observações
- Ambiente de laboratório: o cloud-init mantém senhas de exemplo (como no exemplo do professor). Não use assim em produção.
- `group_vars/all.yaml` tem senha de exemplo do banco; em produção use `ansible-vault`.
- Se a interface de rede da VM não for `ens3`, ajuste `network_config.cfg`.
