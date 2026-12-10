terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

# Talks to the local Docker engine. On Windows, Docker Desktop must be running.
provider "docker" {}

variable "external_port" {
  description = "Port on your laptop that forwards to the API"
  type        = number
  default     = 8080
}

variable "image_tag" {
  description = "Tag of the churn-api image built with docker build"
  type        = string
  default     = "v1"
}

# The API image built in Chapter 8 (docker build -t churn-api:v1 .)
resource "docker_image" "churn_api" {
  name         = "churn-api:${var.image_tag}"
  keep_locally = true
}

# Run a container from that image
resource "docker_container" "churn_api" {
  name  = "churn-api-tf"
  image = docker_image.churn_api.image_id

  ports {
    internal = 8000
    external = var.external_port
  }

  restart = "unless-stopped"
}

output "api_docs_url" {
  value = "http://localhost:${var.external_port}/docs"
}
