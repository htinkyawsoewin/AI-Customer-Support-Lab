output "resource_group_name" {
  description = "Name of the created resource group"
  value       = azurerm_resource_group.main.name
}

output "acr_login_server" {
  description = "Login server for the Azure Container Registry"
  value       = azurerm_container_registry.main.login_server
}

output "aks_cluster_name" {
  description = "Name of the AKS cluster"
  value       = azurerm_kubernetes_cluster.main.name
}

output "aks_fqdn" {
  description = "FQDN of the AKS cluster"
  value       = azurerm_kubernetes_cluster.main.fqdn
}

output "key_vault_name" {
  description = "Name of the Key Vault"
  value       = azurerm_key_vault.main.name
}

output "key_vault_uri" {
  description = "URI of the Key Vault"
  value       = azurerm_key_vault.main.vault_uri
}

output "storage_account_name" {
  description = "Name of the storage account"
  value       = azurerm_storage_account.main.name
}

output "application_insights_name" {
  description = "Name of Application Insights"
  value       = azurerm_application_insights.main.name
}

output "application_insights_instrumentation_key" {
  description = "Application Insights instrumentation key"
  value       = azurerm_application_insights.main.instrumentation_key
  sensitive   = true
}

output "machine_learning_workspace_name" {
  description = "Name of the Azure ML workspace"
  value       = azurerm_machine_learning_workspace.main.name
}

output "search_service_name" {
  description = "Name of the Azure AI Search service"
  value       = azurerm_search_service.main.name
}

output "search_service_url" {
  description = "URL of the Azure AI Search service"
  value       = "https://${azurerm_search_service.main.name}.search.windows.net"
}

output "openai_endpoint" {
  description = "Azure OpenAI endpoint"
  value       = azurerm_cognitive_account.openai.endpoint
}

output "openai_primary_key" {
  description = "Azure OpenAI primary key"
  value       = azurerm_cognitive_account.openai.primary_access_key
  sensitive   = true
}

output "openai_gpt4o_deployment" {
  value       = var.deploy_openai_models ? azurerm_cognitive_deployment.gpt4o[0].name : null
  description = "GPT-4o deployment name (null when models not deployed)"
}

output "openai_gpt4o_mini_deployment" {
  value       = var.deploy_openai_models ? azurerm_cognitive_deployment.gpt4o_mini[0].name : null
  description = "GPT-4o-mini deployment name (null when models not deployed)"
}

# Output connection information for applications
output "connection_info" {
  description = "Connection information for applications"
  value = {
    acr_login_server       = azurerm_container_registry.main.login_server
    key_vault_uri          = azurerm_key_vault.main.vault_uri
    storage_account        = azurerm_storage_account.main.name
    search_service_url     = "https://${azurerm_search_service.main.name}.search.windows.net"
    openai_endpoint             = azurerm_cognitive_account.openai.endpoint
    openai_gpt4o_deployment     = var.deploy_openai_models ? azurerm_cognitive_deployment.gpt4o[0].name : null
    openai_gpt4o_mini_deployment= var.deploy_openai_models ? azurerm_cognitive_deployment.gpt4o_mini[0].name : null
  
    app_insights_name      = azurerm_application_insights.main.name
    ml_workspace_name      = azurerm_machine_learning_workspace.main.name
  }
  sensitive = false
}

output "acr_name" {
  value = azurerm_container_registry.main.name
}