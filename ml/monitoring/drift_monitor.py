# ml/monitoring/drift_monitor.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from azure.ai.ml import MLClient
from azure.identity import DefaultAzureCredential
from azure.ai.ml.entities import DataDriftMonitor, DataDriftSignal
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DriftMonitor:
    def __init__(self, workspace_config):
        self.ml_client = MLClient(
            credential=DefaultAzureCredential(),
            subscription_id=workspace_config['subscription_id'],
            resource_group_name=workspace_config['resource_group'],
            workspace_name=workspace_config['workspace_name']
        )
    
    def create_drift_monitor(self, endpoint_name):
        """Create a data drift monitor for the endpoint"""
        
        monitor = DataDriftMonitor(
            name=f"{endpoint_name}-drift-monitor",
            description="Monitor data drift for intent classifier",
            endpoint_name=endpoint_name,
            features=["text_length", "num_words", "intent_distribution"],
            alert_enabled=True,
            alert_threshold=0.3,
            frequency="daily"
        )
        
        created_monitor = self.ml_client.data_drift_monitors.create_or_update(monitor)
        logger.info(f"Drift monitor created: {created_monitor.name}")
        return created_monitor
    
    def analyze_drift(self, baseline_data, current_data):
        """Analyze drift between baseline and current data"""
        
        # Calculate basic statistics
        baseline_stats = self._calculate_stats(baseline_data)
        current_stats = self._calculate_stats(current_data)
        
        # Calculate drift scores
        drift_scores = {}
        for feature in baseline_stats.keys():
            if feature in current_stats:
                drift_scores[feature] = self._calculate_drift_score(
                    baseline_stats[feature],
                    current_stats[feature]
                )
        
        return drift_scores
    
    def _calculate_stats(self, data):
        """Calculate statistics for data"""
        stats = {}
        
        if 'text' in data.columns:
            stats['text_length'] = {
                'mean': data['text'].str.len().mean(),
                'std': data['text'].str.len().std()
            }
            stats['num_words'] = {
                'mean': data['text'].str.split().str.len().mean(),
                'std': data['text'].str.split().str.len().std()
            }
        
        if 'intent' in data.columns:
            stats['intent_distribution'] = data['intent'].value_counts(normalize=True).to_dict()
        
        return stats
    
    def _calculate_drift_score(self, baseline_stat, current_stat):
        """Calculate drift score between two statistics"""
        if isinstance(baseline_stat, dict) and 'mean' in baseline_stat:
            # Numerical comparison
            baseline_mean = baseline_stat['mean']
            current_mean = current_stat['mean']
            
            if baseline_mean == 0:
                return 0 if current_mean == 0 else 1
            
            return abs(current_mean - baseline_mean) / baseline_mean
        
        elif isinstance(baseline_stat, dict):
            # Distribution comparison (simplified)
            total_diff = 0
            for key in set(baseline_stat.keys()) | set(current_stat.keys()):
                baseline_val = baseline_stat.get(key, 0)
                current_val = current_stat.get(key, 0)
                total_diff += abs(baseline_val - current_val)
            
            return total_diff / 2  # Normalized difference
        
        return 0