# ml/jobs/deploy_model.py
import os
import json
import logging
from azure.ai.ml import MLClient
from azure.identity import DefaultAzureCredential
from azure.ai.ml.entities import (
    ManagedOnlineEndpoint,
    ManagedOnlineDeployment,
    Model,
    Environment,
    CodeConfiguration
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelDeployer:
    def __init__(self, workspace_config):
        self.ml_client = MLClient(
            credential=DefaultAzureCredential(),
            subscription_id=workspace_config['subscription_id'],
            resource_group_name=workspace_config['resource_group'],
            workspace_name=workspace_config['workspace_name']
        )
    
    def create_endpoint(self, endpoint_name):
        """Create an online endpoint"""
        endpoint = ManagedOnlineEndpoint(
            name=endpoint_name,
            description="Intent classifier endpoint for chatbot",
            auth_mode="key",
            tags={"purpose": "intent-classification"}
        )
        
        endpoint = self.ml_client.online_endpoints.begin_create_or_update(endpoint).result()
        logger.info(f"Endpoint {endpoint_name} created")
        return endpoint
    
    def deploy_model(self, model_name, model_version, endpoint_name):
        """Deploy model to endpoint"""
        
        # Get the model
        model = self.ml_client.models.get(name=model_name, version=model_version)
        
        # Create environment
        env = Environment(
            name="intent-classifier-env",
            description="Environment for intent classifier",
            conda_file="ml/environments/conda.yaml",
            image="mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu20.04:latest"
        )
        
        # Create deployment
        deployment = ManagedOnlineDeployment(
            name="blue",
            endpoint_name=endpoint_name,
            model=model,
            environment=env,
            code_configuration=CodeConfiguration(
                code="ml/scoring",
                scoring_script="score.py"
            ),
            instance_type="Standard_DS3_v2",
            instance_count=1,
            request_settings={
                "request_timeout_ms": 3000,
                "max_concurrent_requests_per_instance": 10
            }
        )
        
        deployment = self.ml_client.online_deployments.begin_create_or_update(deployment).result()
        
        # Update traffic to 100% for new deployment
        endpoint = self.ml_client.online_endpoints.get(endpoint_name)
        endpoint.traffic = {"blue": 100}
        self.ml_client.online_endpoints.begin_create_or_update(endpoint).result()
        
        logger.info(f"Model deployed to {endpoint_name}")
        return deployment

