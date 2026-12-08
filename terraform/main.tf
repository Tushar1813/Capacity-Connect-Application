# ==============================================================================
# Terraform Infrastructure as Code (IaC) - Capacity Connect Portal
# Subject: INT333 DevOps Advance Configuration Management
# Evaluator / Student: Tushar Thakur (Reg: 12321168)
#
# Architecture:
# - AWS Provider with VPC, Internet Gateway, Subnet, and Route Tables
# - Security Group with Ports: 22 (SSH), 80 (HTTP), 8000 (Gunicorn), 8140 (Puppet)
# - 2 EC2 Compute Nodes:
#     1. Puppet Master Node (puppetmaster.capacityconnect.internal)
#     2. Puppet Agent / Production Node (puppetagent.capacityconnect.internal)
# ==============================================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# 1. Fetch Latest Official Ubuntu 22.04 LTS AMI
data "aws_ami" "ubuntu" {
  most_recent = true
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }
  owners = ["099720109477"] # Canonical official owner ID
}

# 2. Virtual Private Cloud (VPC)
resource "aws_vpc" "capacity_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name        = "capacity-connect-vpc"
    Project     = "CapacityConnect"
    Environment = "Academic-DevOps"
    Course      = "INT333"
  }
}

# 3. Internet Gateway
resource "aws_internet_gateway" "capacity_igw" {
  vpc_id = aws_vpc.capacity_vpc.id

  tags = {
    Name = "capacity-connect-igw"
  }
}

# 4. Public Subnet
resource "aws_subnet" "public_subnet" {
  vpc_id                  = aws_vpc.capacity_vpc.id
  cidr_block              = "10.0.1.0/24"
  map_public_ip_on_launch = true
  availability_zone       = "${var.aws_region}a"

  tags = {
    Name = "capacity-connect-public-subnet"
  }
}

# 5. Route Table & Internet Gateway Association
resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.capacity_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.capacity_igw.id
  }

  tags = {
    Name = "capacity-connect-public-rt"
  }
}

resource "aws_route_table_association" "public_assoc" {
  subnet_id      = aws_subnet.public_subnet.id
  route_table_id = aws_route_table.public_rt.id
}

# 6. Security Group (Ports 22, 80, 8000, 8140)
resource "aws_security_group" "devops_sg" {
  name        = "capacity-connect-devops-sg"
  description = "Permits SSH, HTTP, Gunicorn, and Puppet Master-Agent traffic"
  vpc_id      = aws_vpc.capacity_vpc.id

  # Port 22: Secure Shell (SSH)
  ingress {
    description = "SSH Administration"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Port 80: HTTP Production Nginx Proxy
  ingress {
    description = "HTTP Public Web Traffic"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Port 8000: Django Gunicorn WSGI Testing
  ingress {
    description = "Gunicorn WSGI Direct Port"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Port 8140: Puppet Master Certificate & Catalog Exchange (restricted to internal VPC)
  ingress {
    description = "Puppet Master Server Port (VPC Internal)"
    from_port   = 8140
    to_port     = 8140
    protocol    = "tcp"
    cidr_blocks = [aws_vpc.capacity_vpc.cidr_block]
  }

  # Outbound Rule: Unrestricted Egress for Package Repositories
  egress {
    description = "Allow all outbound internet traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "capacity-connect-security-group"
  }
}

# 7. EC2 Node 1: Puppet Master Server (Auto-Bootstrapped + Autosign for VPC Agent)
resource "aws_instance" "puppet_master" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.master_instance_type
  subnet_id                   = aws_subnet.public_subnet.id
  vpc_security_group_ids      = [aws_security_group.devops_sg.id]
  key_name                    = var.key_name
  user_data_replace_on_change = true

  user_data = <<-EOF
              #!/bin/bash
              set -euxo pipefail
              exec > >(tee /var/log/user-data.log) 2>&1

              export DEBIAN_FRONTEND=noninteractive

              hostnamectl set-hostname puppetmaster.capacityconnect.internal
              grep -q "puppetmaster.capacityconnect.internal" /etc/hosts || echo "127.0.0.1 puppetmaster.capacityconnect.internal puppet" >> /etc/hosts

              # Add 2GB swap so PuppetServer JVM boots reliably on t3.micro (1GB RAM)
              if [ ! -f /swapfile ]; then
                fallocate -l 2G /swapfile
                chmod 600 /swapfile
                mkswap /swapfile
                swapon /swapfile
                echo '/swapfile none swap sw 0 0' >> /etc/fstab
              fi

              # Install Puppet 8 Server
              apt-get update -y
              apt-get install -y wget curl gnupg ca-certificates
              wget -q https://apt.puppet.com/puppet8-release-jammy.deb -O /tmp/puppet8-release-jammy.deb
              dpkg -i /tmp/puppet8-release-jammy.deb
              rm -f /tmp/puppet8-release-jammy.deb
              apt-get update -y
              apt-get install -y puppetserver

              # Tune JVM heap for t3.micro
              if [ -f /etc/default/puppetserver ]; then
                sed -i 's/-Xms[0-9]*[gm]/-Xms512m/g; s/-Xmx[0-9]*[gm]/-Xmx512m/g' /etc/default/puppetserver
              fi

              # Configure Puppet Master identity & automatic CSR signing for the VPC agent
              cat << 'PUPPETCONF' > /etc/puppetlabs/puppet/puppet.conf
              [main]
              certname = puppetmaster.capacityconnect.internal
              server = puppetmaster.capacityconnect.internal

              [server]
              dns_alt_names = puppet,puppetmaster,puppetmaster.capacityconnect.internal
              PUPPETCONF

              echo "puppetagent.capacityconnect.internal" > /etc/puppetlabs/puppet/autosign.conf
              chmod 644 /etc/puppetlabs/puppet/autosign.conf

              # Install site.pp manifest directly from repo
              mkdir -p /etc/puppetlabs/code/environments/production/manifests
              echo "${base64encode(file("${path.module}/../puppet/site.pp"))}" | base64 -d > /etc/puppetlabs/code/environments/production/manifests/site.pp

              systemctl daemon-reload
              systemctl enable --now puppetserver
              EOF

  tags = {
    Name        = "CapacityConnect-Puppet-Master"
    Role        = "Puppet-Master"
    Project     = "CapacityConnect"
    Environment = "Academic-DevOps"
  }
}

# 8. EC2 Node 2: Puppet Agent / Production LMS Server (Auto-Connects on Port 8140)
resource "aws_instance" "puppet_agent" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.agent_instance_type
  subnet_id                   = aws_subnet.public_subnet.id
  vpc_security_group_ids      = [aws_security_group.devops_sg.id]
  key_name                    = var.key_name
  user_data_replace_on_change = true

  user_data = <<-EOF
              #!/bin/bash
              set -euxo pipefail
              exec > >(tee /var/log/user-data.log) 2>&1

              export DEBIAN_FRONTEND=noninteractive

              hostnamectl set-hostname puppetagent.capacityconnect.internal
              grep -q "puppetmaster.capacityconnect.internal" /etc/hosts || echo "${aws_instance.puppet_master.private_ip} puppetmaster.capacityconnect.internal puppet" >> /etc/hosts
              grep -q "puppetagent.capacityconnect.internal" /etc/hosts || echo "127.0.0.1 puppetagent.capacityconnect.internal" >> /etc/hosts

              # Add 1GB swap for smooth Python package installation on t3.micro
              if [ ! -f /swapfile ]; then
                fallocate -l 1G /swapfile
                chmod 600 /swapfile
                mkswap /swapfile
                swapon /swapfile
                echo '/swapfile none swap sw 0 0' >> /etc/fstab
              fi

              # Install Puppet 8 Agent
              apt-get update -y
              apt-get install -y wget curl gnupg ca-certificates netcat-openbsd
              wget -q https://apt.puppet.com/puppet8-release-jammy.deb -O /tmp/puppet8-release-jammy.deb
              dpkg -i /tmp/puppet8-release-jammy.deb
              rm -f /tmp/puppet8-release-jammy.deb
              apt-get update -y
              apt-get install -y puppet-agent

              cat << 'PUPPETCONF' > /etc/puppetlabs/puppet/puppet.conf
              [main]
              certname = puppetagent.capacityconnect.internal
              server = puppetmaster.capacityconnect.internal

              [agent]
              runinterval = 30m
              PUPPETCONF

              # Wait for Puppet Master port 8140 to become reachable inside VPC
              for i in $(seq 1 60); do
                if nc -z ${aws_instance.puppet_master.private_ip} 8140; then
                  echo "Puppet Master port 8140 is open!"
                  break
                fi
                sleep 10
              done

              # Retry Puppet catalog run until Puppet Server finishes JVM startup and autosigns CSR
              for attempt in $(seq 1 20); do
                set +e
                /opt/puppetlabs/bin/puppet agent -t
                rc=$?
                set -e
                if [ "$rc" -eq 0 ] || [ "$rc" -eq 2 ]; then
                  echo "Puppet Agent converged cleanly (exit code $rc)!"
                  break
                fi
                echo "Catalog attempt $attempt exited $rc; retrying in 15s..."
                sleep 15
              done

              # Keep Puppet Agent daemon running continuously to prevent drift
              systemctl enable --now puppet
              EOF

  tags = {
    Name        = "CapacityConnect-Puppet-Agent-Production"
    Role        = "Puppet-Agent-LMS"
    Project     = "CapacityConnect"
    Environment = "Academic-DevOps"
  }
}
