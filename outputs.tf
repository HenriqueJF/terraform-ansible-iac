output "ip_address" {
  value = {
    for k, v in libvirt_domain.domain-ubuntu : k => v.network_interface[0].addresses[0]
  }
}

output "url_aplicacao" {
  description = "A aplicacao e acessada pelo Nginx na porta 80"
  value       = "http://${libvirt_domain.domain-ubuntu["nginx"].network_interface[0].addresses[0]}/"
}
