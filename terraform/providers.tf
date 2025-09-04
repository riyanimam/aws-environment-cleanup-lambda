terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 4.0"
    }
  }
  required_version = ">= 1.0.0"
}

provider "aws" {
  alias  = "us_east_1"
  region = "us-east-1"
}

provider "aws" {
  alias  = "us_west_2"
  region = "us-west-2"
}

# Variables
variable "environment" {
  type    = string
  default = "prod"
}

variable "regions" {
  type    = list(string)
  default = ["us-east-1", "us-west-2"]
}

locals {
  providers = {
    us-east-1 = aws.us_east_1
    us-west-2 = aws.us_west_2
  }
}
