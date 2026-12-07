ssh_public_key_file = "~/.ssh/id_ed25519.pub"
ssh_private_key_file = "~/.ssh/id_ed25519"
image_source_path = "~/Config_codigo/Trabalho-1/ubuntu-26.04-minimal-cloudimg-amd64.img"

vms = {
    "app"   = {vcpu = 1, memory = 1024}
    "nginx" = {vcpu = 1, memory = 512}
    "db"    = {vcpu = 1, memory = 1024}
}
