terraform {
  required_version = ">= 1.5.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {}
}

module "finhealth_dev" {
  source     = "../../modules/platform"
  env        = "dev"
  location   = "centralindia"
  node_count = 1
  vm_size    = "Standard_B2s"
}
