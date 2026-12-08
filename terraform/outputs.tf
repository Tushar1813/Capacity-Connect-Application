# ==============================================================================
# Terraform Outputs - Provisioned Compute Nodes & Endpoints
# ==============================================================================

output "puppet_master_public_ip" {
  value       = aws_instance.puppet_master.public_ip
  description = "Public IPv4 address of the Puppet Master server"
}

output "puppet_master_private_ip" {
  value       = aws_instance.puppet_master.private_ip
  description = "Private IP of Puppet Master (used by Puppet Agent for catalog polling)"
}

output "puppet_agent_public_ip" {
  value       = aws_instance.puppet_agent.public_ip
  description = "Public IPv4 address of the Puppet Agent / Production LMS server"
}

output "puppet_master_ssh_command" {
  value       = "ssh -i ${var.key_name}.pem ubuntu@${aws_instance.puppet_master.public_ip}"
  description = "Terminal command to SSH into Puppet Master"
}

output "puppet_agent_ssh_command" {
  value       = "ssh -i ${var.key_name}.pem ubuntu@${aws_instance.puppet_agent.public_ip}"
  description = "Terminal command to SSH into Puppet Agent"
}

output "web_portal_url" {
  value       = "http://${aws_instance.puppet_agent.public_ip}/"
  description = "Production URL for Capacity Connect Portal via Nginx reverse proxy"
}
