terraform {
  required_version = ">= 1.5.0, < 2.0.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "3.6.2"
    }
  }
}

provider "docker" {}

variable "image_id" {
  description = "The image ID printed by docker image inspect after the build."
  type        = string
}

variable "host_port" {
  description = "Loopback port used for the local HTTP service."
  type        = number
  default     = 8080

  validation {
    condition     = var.host_port >= 1 && var.host_port <= 65535 && floor(var.host_port) == var.host_port
    error_message = "Use a whole-number TCP port between 1 and 65535."
  }
}

resource "docker_network" "app" {
  name   = "study-planner-net"
  driver = "bridge"
}

resource "docker_container" "app" {
  name  = "study-planner"
  image = var.image_id

  networks_advanced {
    name = docker_network.app.name
  }

  ports {
    internal = 8080
    external = var.host_port
    ip       = "127.0.0.1"
  }
}

output "app_url" {
  description = "Study Planner address on the Docker host."
  value       = "http://127.0.0.1:${var.host_port}"
}

output "container_id" {
  description = "Docker container ID created by Terraform."
  value       = docker_container.app.id
}
