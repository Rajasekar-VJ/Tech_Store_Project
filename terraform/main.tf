terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

variable "key_name" {
  type        = string
  description = "Existing EC2 key pair name in us-east-1"
  default     = "Rushvj"
}

variable "instance_type" {
  type        = string
  description = "EC2 instance type for TechHub app server"
  default     = "t3.micro"
}

# Automatically resolves the latest Ubuntu 24.04 LTS x86_64 AMI in us-east-1
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"] #
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"] #
  }
}

resource "aws_security_group" "techhub_sg" {
  name        = "techhub-us-east-1-sg"
  description = "Allow SSH and TechHub Flask port 5000"

  ingress {
    description = "SSH for Ansible"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] #
  }

  ingress {
    description = "TechHub app port"
    from_port   = 5000
    to_port     = 5000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"] #
  }

  egress {
    description = "Allow all outbound traffic"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"] #
  }

  tags = {
    Name    = "techhub-us-east-1-sg"
    Project = "TechHub"
  }
}

resource "aws_instance" "techhub_app" {
  ami                    = data.aws_ami.ubuntu.id #
  instance_type          = var.instance_type
  key_name               = var.key_name
  vpc_security_group_ids = [aws_security_group.techhub_sg.id]

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required" # IMDSv2
    http_put_response_hop_limit = 2
  }

  tags = {
    Name    = "techhub-app-server"
    Project = "TechHub"
  }
}

output "techhub_public_ip" {
  description = "Public IPv4 address of the TechHub EC2 instance"
  value       = aws_instance.techhub_app.public_ip
}

output "techhub_instance_id" {
  description = "EC2 instance ID"
  value       = aws_instance.techhub_app.id
}

output "resolved_ami_id" {
  description = "Ubuntu 24.04 AMI ID resolved in us-east-1"
  value       = data.aws_ami.ubuntu.id
}
