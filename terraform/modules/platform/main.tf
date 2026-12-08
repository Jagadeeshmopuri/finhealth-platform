variable "env" { type = string }
variable "location" { type = string }
variable "node_count" { type = number }
variable "vm_size" { type = string }

resource "azurerm_resource_group" "rg" {
  name     = "rg-finhealth-${var.env}"
  location = var.location
}

resource "azurerm_kubernetes_cluster" "aks" {
  name                = "aks-finhealth-${var.env}"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  dns_prefix          = "finhealth-${var.env}"

  default_node_pool {
    name       = "system"
    node_count = var.node_count
    vm_size    = var.vm_size
  }

  identity {
    type = "SystemAssigned"
  }
}

output "cluster_name" {
  value = azurerm_kubernetes_cluster.aks.name
}
