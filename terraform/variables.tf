# ==============================================================================
# Terraform Variables - Capacity Connect Infrastructure
# ==============================================================================

variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "Target AWS Region for compute and networking deployment"
}

variable "key_name" {
  type        = string
  default     = "capacity_connect_key"
  description = "Name of the existing AWS EC2 Key Pair for SSH remote access"
}

variable "master_instance_type" {
  type        = string
  default     = "t3.micro"
  description = "EC2 Instance type for Puppet Master (PuppetServer JVM requires >= 2GB RAM)"
}

variable "agent_instance_type" {
  type        = string
  default     = "t3.micro"
  description = "EC2 Instance type for Puppet Agent & LMS Production node (Free Tier eligible)"
}
