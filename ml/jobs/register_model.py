# from azure.ai.ml import MLClient
# from azure.identity import DefaultAzureCredential
# from azure.ai.ml.entities import Model
# import os
# import logging
# import joblib

# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# class ModelRegistration:
#     def __init__(self):
#         self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
#         self.resource_group = os.getenv("AZURE_RESOURCE_GROUP", "rg-ai-chatbot-dev")
#         self.workspace_name = os.getenv("AZURE_ML_WORKSPACE", "aml-chatbot-dev")
        
#         self.ml_client = self.initialize_ml_client()
    
#     def initialize_ml_client(self):
#         """Initialize Azure ML client"""
#         try:
#             credential = DefaultAzureCredential()
#             ml_client = MLClient(
#                 credential=credential,
#                 subscription_id=self.subscription_id,
#                 resource_group_name=self.resource_group,
#                 workspace_name=self.workspace_name
#             )
#             logger.info("Azure ML client initialized successfully")
#             return ml_client
#         except Exception as e:
#             logger.error(f"Failed to initialize ML client: {e}")
#             return None
    
#     def register_intent_model(self, model_path="outputs/intent_model.joblib"):
#         """Register intent classification model"""
#         try:
#             if not os.path.exists(model_path):
#                 raise FileNotFoundError(f"Model file not found: {model_path}")
            
#             # Load model to get metadata
#             model_data = joblib.load(model_path)
#             classes = model_data.get('classes', [])
            
#             # Create model entity
#             model = Model(
#                 path=model_path,
#                 name="intent-classifier",
#                 description="Intent classification model for customer support chatbot",
#                 tags={
#                     "model_type": "sklearn",
#                     "task": "classification",
#                     "classes": ",".join(classes),
#                     "framework": "scikit-learn"
#                 }
#             )
            
#             if self.ml_client:
#                 registered_model = self.ml_client.models.create_or_update(model)
#                 logger.info(f"Model registered: {registered_model.name} v{registered_model.version}")
                
#                 return {
#                     "name": registered_model.name,
#                     "version": registered_model.version,
#                     "id": registered_model.id
#                 }
#             else:
#                 logger.warning("ML client not available, skipping registration")
#                 return {"status": "skipped", "reason": "ML client not available"}
                
#         except Exception as e:
#             logger.error(f"Model registration failed: {e}")
#             raise
    
#     def register_embedding_model(self, model_info):
#         """Register embedding model metadata"""
#         try:
#             # Register embedding model configuration
#             embedding_model = Model(
#                 name="document-embeddings",
#                 description="Document embedding model configuration for RAG",
#                 tags={
#                     "model_type": "embedding",
#                     "endpoint": model_info.get("endpoint", ""),
#                     "dimensions": str(model_info.get("dimensions", 1536))
#                 }
#             )
            
#             if self.ml_client:
#                 registered_model = self.ml_client.models.create_or_update(embedding_model)
#                 logger.info(f"Embedding model registered: {registered_model.name} v{registered_model.version}")
                
#                 return {
#                     "name": registered_model.name,
#                     "version": registered_model.version
#                 }
#             else:
#                 return {"status": "skipped"}
                
#         except Exception as e:
#             logger.error(f"Embedding model registration failed: {e}")
#             raise

# def main():
#     """Main registration function"""
#     registrar = ModelRegistration()
    
#     # Register intent classification model
#     intent_result = registrar.register_intent_model()
#     print(f"Intent model registration: {intent_result}")
    
#     # Register embedding model configuration
#     embedding_info = {
#         "endpoint": os.getenv("AZURE_OPENAI_EMBEDDING_ENDPOINT", ""),
#         "dimensions": 1536
#     }
#     embedding_result = registrar.register_embedding_model(embedding_info)
#     print(f"Embedding model registration: {embedding_result}")

# if __name__ == "__main__":
#     main()