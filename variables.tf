variable "ssh_public_key_file" {
  description = "Path to the SSH public key to be added to the authorized_keys"
  type        = string
}

variable "ssh_private_key_file" {
  description = "Path to the SSH private key for SSH connection"
  type = string
}

variable "image_source_path" {
  description = "Path to the cloud image"
  type        = string
  default     = "~/Downloads/noble-server-cloudimg-amd64.img"
}

variable "vm_memory" {
  description = "The amount of memory for the VM in MB"
  type        = number
  default     = 512
}

variable "vm_vcpu" {
  description = "The number of vCPUs for the VM"
  type        = number
  default     = 1
}

variable "network_name" {
  description = "The name of the network to attach the VM to"
  type        = string
  default     = "default"
}

variable "net_domain" {
  description = "The network domain"
  type = string
  default = "local"
}

variable "net_address" {
  description = "The network address and its prefix"
  type = string
  default = "10.10.20.0/24"
}

variable "vms" {
  description = "Map of VMs to provision"
  type = map(object({
    vcpu = number
    memory = number
  }))
  default = {
    "app"   = {vcpu = 1, memory = 1024}
    "nginx" = {vcpu = 1, memory = 512}
    "db"    = {vcpu = 1, memory = 1024}
  }
}