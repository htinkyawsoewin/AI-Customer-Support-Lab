# infra/main.tf - CYCLE-FREE VERSION
terraform {
  required_version = ">= 1.13.2"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"   # latest as of Sept 2025
    }
    azuread = {
      source  = "hashicorp/azuread"
      version = "~> 3.0"   # latest major release
    }
    azapi   = { 
      source = "azure/azapi",
      version = "~> 1.13" }
  }
}

provider "azurerm" {
  features {
    # resource_group {
    #   prevent_deletion_if_contains_resources = false
    # }
    # key_vault {
    #   purge_soft_delete_on_destroy    = true
    #   recover_soft_deleted_key_vaults = true
    # }
  }

  # subscription_id = "80562be1-7b35-4f96-8fa1-e6ddfc694f7a"
  subscription_id = var.subscription_id
}

provider "azapi" {}

provider "azuread" {}

data "azurerm_client_config" "current" {}

# Create Resource Group
resource "azurerm_resource_group" "main" {
  name     = "${var.resource_group_name}-${var.dev_itreation}"
  location = var.location
  tags     = var.tags
}

# Create Virtual Network
resource "azurerm_virtual_network" "main" {
  name                = "${var.prefix}-vnet"
  address_space       = ["10.10.0.0/16"]
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  tags                = var.tags
}

# AKS Subnet: 10.10.1.0/24
resource "azurerm_subnet" "aks" {
  name                 = "${var.prefix}-aks-subnet-${var.dev_itreation}"
  resource_group_name  = azurerm_resource_group.main.name
  virtual_network_name = azurerm_virtual_network.main.name
  address_prefixes     = ["10.10.1.0/24"]
}

# Create Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "main" {
  name                = "${var.prefix}-law"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  sku                 = "PerGB2018"
  retention_in_days   = 30
  tags                = var.tags
}

# Create Azure Container Registry (STANDALONE - NO DEPENDENCIES)
resource "azurerm_container_registry" "main" {
  name                = "${var.acr_name}"
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  sku                 = "Standard"
  admin_enabled       = false

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}

# Create AKS cluster with ATTACH_ACR = false (BREAKS THE CYCLE)
resource "azurerm_kubernetes_cluster" "main" {
  name                = "${var.aks_name}"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  dns_prefix          = "${var.aks_name}-dns"

  default_node_pool {
    name           = "system"
    vm_size        = var.aks_vm_size
    vnet_subnet_id = azurerm_subnet.aks.id
    type           = "VirtualMachineScaleSets"

    # Autoscaling: set min/max ONLY (do not set node_count)
    auto_scaling_enabled = true
    min_count = 1
    max_count = 3
    

    upgrade_settings {
      max_surge = "1"
    }
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin    = "azure"
    network_policy    = "azure"   # recommended with Azure CNI
    load_balancer_sku = "standard"

  }

  oms_agent {
    log_analytics_workspace_id = azurerm_log_analytics_workspace.main.id
  }

  azure_policy_enabled       = true
  oidc_issuer_enabled        = true
  workload_identity_enabled  = true

  tags = var.tags
}


# SOLUTION: Use separate role assignment AFTER both resources exist
# This completely eliminates the circular dependency
resource "azurerm_role_assignment" "aks_acr_pull" {
  principal_id         = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id
  role_definition_name = "AcrPull"
  scope               = azurerm_container_registry.main.id
  
  # Explicit dependency ensures proper creation order
  depends_on = [
    azurerm_kubernetes_cluster.main,
    azurerm_container_registry.main
  ]
}

# Alternative solution using azurerm_container_registry_scope_map if needed
resource "azurerm_container_registry_scope_map" "aks" {
  name                    = "aks-scope-map"
  container_registry_name = azurerm_container_registry.main.name
  resource_group_name     = azurerm_resource_group.main.name
  actions = [
    "repositories/*/content/read",
    "repositories/*/content/write"
  ]
  
  depends_on = [
    azurerm_container_registry.main,
    azurerm_kubernetes_cluster.main
  ]
}

# Create Application Insights
resource "azurerm_application_insights" "main" {
  name                = "${var.prefix}-appinsights"
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  workspace_id        = azurerm_log_analytics_workspace.main.id
  application_type    = "web"
  tags                = var.tags
}

# Create Key Vault
resource "azurerm_key_vault" "main" {
  name                       = "${var.key_vault_name}"
  location                   = azurerm_resource_group.main.location
  resource_group_name        = azurerm_resource_group.main.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  soft_delete_retention_days = 7
  purge_protection_enabled   = false

  access_policy {
    tenant_id = data.azurerm_client_config.current.tenant_id
    object_id = data.azurerm_client_config.current.object_id

    key_permissions = [
      "Get", "List", "Update", "Create", "Import", "Delete", "Recover", "Backup", "Restore"
    ]
    secret_permissions = [
      "Get", "List", "Set", "Delete", "Recover", "Backup", "Restore"
    ]
    storage_permissions = [
      "Get", "List", "Update", "Delete"
    ]
  }

  tags = var.tags
}

# Separate Key Vault access policy for AKS (avoids cycle)
resource "azurerm_key_vault_access_policy" "aks" {
  key_vault_id = azurerm_key_vault.main.id
  tenant_id    = data.azurerm_client_config.current.tenant_id
  object_id    = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id

  secret_permissions = [
    "Get", "List"
  ]

  depends_on = [
    azurerm_kubernetes_cluster.main,
    azurerm_key_vault.main
  ]
}

# Create Storage Account
resource "azurerm_storage_account" "main" {
  name                     = "${var.storage_account_name}"
  resource_group_name      = azurerm_resource_group.main.name
  location                 = azurerm_resource_group.main.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  min_tls_version          = "TLS1_2"

  blob_properties {
    versioning_enabled = true
    delete_retention_policy {
      days = 7
    }
  }

  tags = var.tags
}

# Create Storage Containers
resource "azurerm_storage_container" "documents" {
  name                  = "documents"
  storage_account_name  = azurerm_storage_account.main.name
  container_access_type = "private"
}

resource "azurerm_storage_container" "models" {
  name                  = "models"
  storage_account_name  = azurerm_storage_account.main.name
  container_access_type = "private"
}

# Create Azure Machine Learning Workspace
resource "azurerm_machine_learning_workspace" "main" {
  name                          = "${var.prefix}-aml-${var.dev_itreation}"
  location                      = azurerm_resource_group.main.location
  resource_group_name           = azurerm_resource_group.main.name
  application_insights_id       = azurerm_application_insights.main.id
  key_vault_id                  = azurerm_key_vault.main.id
  storage_account_id            = azurerm_storage_account.main.id
  container_registry_id         = azurerm_container_registry.main.id
  public_network_access_enabled = true

  identity {
    type = "SystemAssigned"
  }

  tags = var.tags
}

# Create Azure AI Search Service
resource "azurerm_search_service" "main" {
  name                          = "${var.search_service_name}"
  resource_group_name           = azurerm_resource_group.main.name
  location                      = azurerm_resource_group.main.location
  sku                          = var.search_sku
  replica_count                = 1
  partition_count              = 1
  public_network_access_enabled = true
  tags                         = var.tags
}

# Create Azure OpenAI Account

# Discover & purge any soft-deleted Azure OpenAI account with the same name (idempotent)
# Discover & purge any soft‑deleted OpenAI account (idempotent)
resource "null_resource" "purge_openai_softdeleted" {
  provisioner "local-exec" {
    # Use PowerShell on Windows
    interpreter = ["PowerShell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"]

    # Define the PowerShell script as a heredoc.  Do NOT break quoted strings across lines.
    command = <<-PS
      param(
        [string]$sub  = "${data.azurerm_client_config.current.subscription_id}",
        [string]$rg   = "${azurerm_resource_group.main.name}",
        [string]$name = "${var.prefix}-openai",
        [string]$hint = "${var.openai_location}"
      )

      az account set --subscription $sub | Out-Null

      # Build a de-duplicated list of regions to probe
      $checked = New-Object 'System.Collections.Generic.HashSet[string]'
      $regions = @($hint,
        'australiaeast','eastus','eastus2','southcentralus','swedencentral',
        'francecentral','canadacentral','uksouth','northeurope','westeurope',
        'switzerlandnorth','germanywestcentral','norwayeast','japaneast','koreacentral'
      ) | Where-Object { $_ -and ($checked.Add($_.ToLower())) }

      $found = $false
      foreach ($loc in $regions) {
        try {
          $deleted = az rest --method GET --uri "/subscriptions/$sub/providers/Microsoft.CognitiveServices/locations/$loc/deletedAccounts?api-version=2023-05-01" | ConvertFrom-Json
        } catch {
          continue
        }

        if ($deleted -and $deleted.value) {
          foreach ($acc in $deleted.value) {
            if (($acc.properties.resourceGroup -eq $rg) -and ($acc.name -eq $name)) {
              Write-Host "Found soft-deleted account '$name' in region '$loc'. Purging..."
              az rest --method POST --uri "/subscriptions/$sub/providers/Microsoft.CognitiveServices/locations/$loc/deletedAccounts/$rg/$name/purge?api-version=2023-05-01" | Out-Null
              $found = $true
              break
            }
          }
        }
        if ($found) { break }
      }

      if (-not $found) {
        Write-Host "No soft-deleted account named '$name' found in probed regions. Nothing to purge."
      }
      PS
  }

  depends_on = [azurerm_resource_group.main]
}


resource "azurerm_cognitive_account" "openai" {
  name                = "${var.prefix}-openai-${var.dev_itreation}"
  location            = var.openai_location
  resource_group_name = azurerm_resource_group.main.name
  kind                = "OpenAI"
  sku_name            = "S0"
  tags                = var.tags

  # depends_on = [azapi_resource_action.purge_soft_deleted_openai]

  depends_on = [null_resource.purge_openai_softdeleted]
}


# Purge a soft-deleted Cognitive Services account if it exists (idempotent)


variable "deploy_openai_models" {
  type    = bool
  default = false
  description = "Set true after quota is approved."
}

# Deploy GPT-4o model
resource "azurerm_cognitive_deployment" "gpt4o" {
  count                = var.deploy_openai_models ? 1 : 0
  name                 = "gpt-4o"
  cognitive_account_id = azurerm_cognitive_account.openai.id

  model {
    format  = "OpenAI"
    name    = "gpt-4o"
    version = "2024-11-20"
  }

  sku {
    name     = "GlobalStandard"
    capacity = 1
  }
}


# Deploy GPT-4o-mini model
resource "azurerm_cognitive_deployment" "gpt4o_mini" {
  count                = var.deploy_openai_models ? 1 : 0
  name                 = "gpt-4o-mini"
  cognitive_account_id = azurerm_cognitive_account.openai.id

  model {
    format  = "OpenAI"
    name    = "gpt-4o-mini"
    version = "2024-07-18"
  }

  sku {
    name     = "GlobalStandard"
    capacity = 1
  }
}

# Deploy text embedding model
resource "azurerm_cognitive_deployment" "embedding" {
  name                 = "text-embedding-ada-002"
  cognitive_account_id = azurerm_cognitive_account.openai.id

    model {
    format  = "OpenAI"
    name    = "text-embedding-3-small"
    version = "1"
  }


    sku {
    name     = "Standard"
    capacity = 1
  }

}

# Store secrets in Key Vault (all separate resources to avoid cycles)

# Normalized names for counted deployments (null when not deployed)
locals {
  gpt4o_name      = try(one(azurerm_cognitive_deployment.gpt4o[*].name), null)
  gpt4o_mini_name = try(one(azurerm_cognitive_deployment.gpt4o_mini[*].name), null)
  embedding_name  = try(one(azurerm_cognitive_deployment.embedding[*].name), null)
}
resource "azurerm_key_vault_secret" "storage_connection_string" {
  name         = "storage-connection-string"
  value        = azurerm_storage_account.main.primary_connection_string
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_key_vault.main]
}

resource "azurerm_key_vault_secret" "search_admin_key" {
  name         = "azure-search-key"
  value        = azurerm_search_service.main.primary_key
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_key_vault.main]
}

resource "azurerm_key_vault_secret" "openai_key" {
  name         = "azure-openai-key"
  value        = azurerm_cognitive_account.openai.primary_access_key
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_key_vault.main]
}

resource "azurerm_key_vault_secret" "openai_endpoint" {
  name         = "azure-openai-endpoint"
  value        = azurerm_cognitive_account.openai.endpoint
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_key_vault.main]
}

resource "azurerm_key_vault_secret" "openai_deployment_gpt4o" {
  count        = var.deploy_openai_models ? 1 : 0
  name         = "azure-openai-deployment-gpt4o"
  value        = local.gpt4o_name
  key_vault_id = azurerm_key_vault.main.id
}

resource "azurerm_key_vault_secret" "openai_deployment_gpt4o_mini" {
  count        = var.deploy_openai_models ? 1 : 0
  name         = "azure-openai-deployment-gpt4o-mini"
  value        = local.gpt4o_mini_name
  key_vault_id = azurerm_key_vault.main.id
}

# Create Azure Monitor Action Group
resource "azurerm_monitor_action_group" "main" {
  name                = "${var.prefix}-action-group"
  resource_group_name = azurerm_resource_group.main.name
  short_name          = "chatbot-ag"

  email_receiver {
    name          = "admin-email"
    email_address = var.admin_email
  }

  tags = var.tags
}

# Metric alerts
resource "azurerm_monitor_metric_alert" "high_response_time" {
  name                = "${var.prefix}-high-response-time"
  resource_group_name = azurerm_resource_group.main.name
  scopes              = [azurerm_application_insights.main.id]
  description         = "Alert when average response time is high"
  severity            = 2
  frequency           = "PT5M"
  window_size         = "PT15M"

  criteria {
    metric_namespace = "microsoft.insights/components"
    metric_name      = "requests/duration"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 5000
  }

  action {
    action_group_id = azurerm_monitor_action_group.main.id
  }

  tags = var.tags
}

# Budget alert
resource "azurerm_consumption_budget_resource_group" "main" {
  name              = "${var.prefix}-budget"
  resource_group_id = azurerm_resource_group.main.id
  amount            = 120
  time_grain        = "Monthly"

  time_period {
    # First day of this month at 00:00:00Z
    start_date = "${formatdate("YYYY-MM-01", timestamp())}T00:00:00Z"

    # ~1 year later, first of that month at 00:00:00Z
    end_date   = "${formatdate("YYYY-MM-01", timeadd(timestamp(), "8760h"))}T00:00:00Z"
  }

  notification {
    enabled        = true
    operator       = "GreaterThan"
    threshold      = 80
    threshold_type = "Actual"
    contact_emails = [var.admin_email]
  }

  notification {
    enabled        = true
    operator       = "GreaterThan"
    threshold      = 100
    threshold_type = "Actual"
    contact_emails = [var.admin_email]
  }
}


# Alternative approach using null_resource for role assignment
# Use this if the above still causes issues

