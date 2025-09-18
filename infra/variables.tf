# infra/variables.tf
variable "subscription_id" {
  description = "Subscription id"
  type        = string
  default     = "subscription_id"
}

variable "prefix" {
  description = "Prefix for all resource names"
  type        = string
  default     = "chatbot1"
}

variable "resource_group_name" {
  description = "Name of the resource group"
  type        = string
}

variable "location" {
  description = "Azure region for resources"
  type        = string
  default     = "Australia East"
}

variable "openai_location" {
  description = "Azure region for OpenAI (limited availability)"
  type        = string
  # default     = "East US"
  default     = "Australia East"
}

variable "acr_name" {
  description = "Name of the Azure Container Registry"
  type        = string
}

variable "aks_name" {
  description = "Name of the AKS cluster"
  type        = string
}

variable "aks_node_count" {
  description = "Number of nodes in the AKS cluster"
  type        = number
  default     = 2
}

variable "dev_itreation" {
  description = "Number of nodes in the AKS cluster"
  type        = string
  default     = "v2"
}

variable "aks_vm_size" {
  description = "VM size for AKS nodes"
  type        = string
  default     = "Standard_DS3_v2"
}

variable "key_vault_name" {
  description = "Name of the Key Vault"
  type        = string
}

variable "storage_account_name" {
  description = "Name of the storage account"
  type        = string
}

variable "search_service_name" {
  description = "Name of the Azure AI Search service"
  type        = string
}

variable "search_sku" {
  description = "SKU for the Azure AI Search service"
  type        = string
  default     = "standard"
  
  validation {
    condition     = contains(["free", "basic", "standard", "standard2", "standard3"], var.search_sku)
    error_message = "Search SKU must be one of: free, basic, standard, standard2, standard3."
  }
}

variable "admin_email" {
  description = "Admin email for alerts and notifications"
  type        = string
}

variable "tags" {
  description = "Tags to apply to all resources"
  type        = map(string)
  default = {
    Environment = "Development"
    Project     = "AI-Chatbot"
    ManagedBy   = "Terraform"
  }
}