# ml/pipelines/train_intent_classifier.py
import os
import json
import pandas as pd
import numpy as np
import joblib
from datetime import datetime
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix
import mlflow
import mlflow.sklearn
from azure.ai.ml import MLClient
from azure.identity import DefaultAzureCredential
from azure.ai.ml.entities import Model, Environment, BuildContext
import argparse
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntentClassifierTrainer:
    def __init__(self, workspace_config):
        """Initialize the trainer with Azure ML workspace configuration"""
        self.ml_client = MLClient(
            credential=DefaultAzureCredential(),
            subscription_id=workspace_config['subscription_id'],
            resource_group_name=workspace_config['resource_group'],
            workspace_name=workspace_config['workspace_name']
        )
        
        # Initialize MLflow
        mlflow.set_tracking_uri(self.ml_client.workspaces.get(
            workspace_config['workspace_name']).mlflow_tracking_uri)
        mlflow.set_experiment("intent-classifier-training")
    
    def prepare_data(self, data_path):
        """Load and prepare training data"""
        logger.info(f"Loading data from {data_path}")
        
        # Load CSV with FAQ data
        df = pd.read_csv(data_path)
        
        # Expected columns: 'text' and 'intent'
        if 'text' not in df.columns or 'intent' not in df.columns:
            raise ValueError("Data must have 'text' and 'intent' columns")
        
        # Clean data
        df['text'] = df['text'].str.lower().str.strip()
        df = df.dropna(subset=['text', 'intent'])
        
        # Print intent distribution
        intent_counts = df['intent'].value_counts()
        logger.info(f"Intent distribution:\n{intent_counts}")
        
        return df
    
    def create_pipeline(self, model_type='logistic'):
        """Create sklearn pipeline for intent classification"""
        
        # TF-IDF Vectorizer with optimized parameters
        vectorizer = TfidfVectorizer(
            max_features=20000,
            ngram_range=(1, 3),  # Unigrams, bigrams, and trigrams
            min_df=2,
            max_df=0.95,
            sublinear_tf=True,
            use_idf=True
        )
        
        # Select classifier
        if model_type == 'logistic':
            classifier = LogisticRegression(
                max_iter=500,
                multi_class='multinomial',
                solver='lbfgs',
                class_weight='balanced',
                random_state=42
            )
        elif model_type == 'random_forest':
            classifier = RandomForestClassifier(
                n_estimators=100,
                max_depth=20,
                min_samples_split=5,
                class_weight='balanced',
                random_state=42
            )
        else:
            raise ValueError(f"Unknown model type: {model_type}")
        
        # Create pipeline
        pipeline = Pipeline([
            ('tfidf', vectorizer),
            ('classifier', classifier)
        ])
        
        return pipeline
    
    def train_model(self, df, model_type='logistic'):
        """Train the intent classifier"""
        with mlflow.start_run():
            # Log parameters
            mlflow.log_param("model_type", model_type)
            mlflow.log_param("data_size", len(df))
            mlflow.log_param("num_intents", df['intent'].nunique())
            
            # Split data
            X = df['text'].values
            y = df['intent'].values
            
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            logger.info(f"Training set size: {len(X_train)}")
            logger.info(f"Test set size: {len(X_test)}")
            
            # Create and train pipeline
            pipeline = self.create_pipeline(model_type)
            
            # Cross-validation
            cv_scores = cross_val_score(pipeline, X_train, y_train, cv=5)
            mlflow.log_metric("cv_mean_accuracy", cv_scores.mean())
            mlflow.log_metric("cv_std_accuracy", cv_scores.std())
            
            # Train on full training set
            pipeline.fit(X_train, y_train)
            
            # Evaluate on test set
            train_score = pipeline.score(X_train, y_train)
            test_score = pipeline.score(X_test, y_test)
            
            mlflow.log_metric("train_accuracy", train_score)
            mlflow.log_metric("test_accuracy", test_score)
            
            logger.info(f"Train accuracy: {train_score:.3f}")
            logger.info(f"Test accuracy: {test_score:.3f}")
            
            # Get predictions for detailed metrics
            y_pred = pipeline.predict(X_test)
            
            # Classification report
            report = classification_report(y_test, y_pred, output_dict=True)
            
            # Log per-class metrics
            for intent, metrics in report.items():
                if isinstance(metrics, dict):
                    for metric_name, value in metrics.items():
                        mlflow.log_metric(f"{intent}_{metric_name}", value)
            
            # Save confusion matrix
            cm = confusion_matrix(y_test, y_pred)
            np.save("confusion_matrix.npy", cm)
            mlflow.log_artifact("confusion_matrix.npy")
            
            # Save model
            mlflow.sklearn.log_model(pipeline, "model")
            
            # Also save as joblib for direct use
            model_path = "outputs/intent_classifier.joblib"
            os.makedirs("outputs", exist_ok=True)
            joblib.dump(pipeline, model_path)
            
            # Save label mapping
            label_mapping = {label: idx for idx, label in enumerate(pipeline.classes_)}
            with open("outputs/label_mapping.json", "w") as f:
                json.dump(label_mapping, f)
            
            mlflow.log_artifact("outputs/label_mapping.json")
            
            return pipeline, model_path
    
    def register_model(self, model_path, model_name="intent-classifier"):
        """Register the model in Azure ML"""
        try:
            # Create model object
            model = Model(
                path=model_path,
                name=model_name,
                description="Intent classifier for customer support chatbot",
                type="custom_model",
                tags={
                    "framework": "scikit-learn",
                    "task": "classification",
                    "created_date": datetime.now().isoformat()
                }
            )
            
            # Register model
            registered_model = self.ml_client.models.create_or_update(model)
            
            logger.info(f"Model registered: {registered_model.name} v{registered_model.version}")
            
            return registered_model
            
        except Exception as e:
            logger.error(f"Error registering model: {str(e)}")
            raise
    
    def create_batch_inference_pipeline(self, model_name, model_version):
        """Create a batch inference pipeline for the model"""
        # This would contain code to create an Azure ML pipeline
        # for batch inference - simplified here
        pass

def main():
    parser = argparse.ArgumentParser(description="Train intent classifier")
    parser.add_argument("--data-path", type=str, default="data/seed-faqs.csv",
                       help="Path to training data CSV")
    parser.add_argument("--model-type", type=str, default="logistic",
                       choices=["logistic", "random_forest"],
                       help="Type of model to train")
    parser.add_argument("--subscription-id", type=str, required=True,
                       help="Azure subscription ID")
    parser.add_argument("--resource-group", type=str, required=True,
                       help="Azure resource group name")
    parser.add_argument("--workspace-name", type=str, required=True,
                       help="Azure ML workspace name")
    parser.add_argument("--register", action="store_true",
                       help="Register model after training")
    
    args = parser.parse_args()
    
    # Configure workspace
    workspace_config = {
        "subscription_id": args.subscription_id,
        "resource_group": args.resource_group,
        "workspace_name": args.workspace_name
    }
    
    # Initialize trainer
    trainer = IntentClassifierTrainer(workspace_config)
    
    # Prepare data
    df = trainer.prepare_data(args.data_path)
    
    # Train model
    model, model_path = trainer.train_model(df, args.model_type)
    
    # Register model if requested
    if args.register:
        trainer.register_model(model_path)
    
    logger.info("Training completed successfully")

if __name__ == "__main__":
    main()