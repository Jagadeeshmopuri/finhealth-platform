terraform {
  required_version = ">= 1.5.0"
  backend "azurerm" {
    resource_group_name  = "rg-tfstate-prod"
    storage_account_name = "sttfstatefinhealth"
    container_name       = "tfstate"
    key                  = "finhealth-prod.tfstate"
  }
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

module "finhealth_prod" {
  source     = "../../modules/platform"
  env        = "prod"
  location   = "centralindia"
  node_count = 3
  vm_size    = "Standard_D2s_v3"
}
