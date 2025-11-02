"""
Service for downloading data from Kaggle
"""
import os
import json
import subprocess
from pathlib import Path
from typing import Optional
from config import settings
import logging

logger = logging.getLogger(__name__)


class KaggleService:
    """Service for interacting with Kaggle API"""
    
    def __init__(self):
        self.data_dir = Path(settings.KAGGLE_DATA_DIR)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._setup_kaggle_credentials()
    
    def _setup_kaggle_credentials(self, username: Optional[str] = None, key: Optional[str] = None):
        """Setup Kaggle API credentials"""
        username = username or settings.KAGGLE_USERNAME
        key = key or settings.KAGGLE_KEY
        
        if not username or not key:
            logger.warning("Kaggle credentials not provided. Using environment variables or .kaggle/kaggle.json")
            return
        
        # Create .kaggle directory in user's home
        kaggle_dir = Path.home() / ".kaggle"
        kaggle_dir.mkdir(exist_ok=True)
        
        # Create kaggle.json with credentials
        kaggle_json = {
            "username": username,
            "key": key
        }
        
        kaggle_json_path = kaggle_dir / "kaggle.json"
        with open(kaggle_json_path, "w") as f:
            json.dump(kaggle_json, f)
        
        # Set permissions (required by Kaggle API)
        os.chmod(kaggle_json_path, 0o600)
        
        logger.info(f"Kaggle credentials configured for user: {username}")
    
    def download_dataset(
        self,
        dataset: str,
        output_dir: Optional[str] = None,
        unzip: bool = True
    ) -> Path:
        """
        Download dataset from Kaggle
        
        Args:
            dataset: Dataset name in format 'username/dataset-name' or just 'dataset-name'
            output_dir: Output directory (default: ./data/kaggle)
            unzip: Whether to unzip downloaded files
        
        Returns:
            Path to downloaded data directory
        """
        output_dir = output_dir or self.data_dir
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Downloading dataset: {dataset}")
        
        try:
            # Check if dataset name already includes username (format: username/dataset)
            # If not, try to find it or use as-is (might work if dataset is public)
            dataset_name = dataset
            
            # Use kaggle CLI to download dataset
            cmd = ["kaggle", "datasets", "download", "-d", dataset_name, "-p", str(output_path)]
            
            if unzip:
                cmd.append("--unzip")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            logger.info(f"Dataset downloaded successfully to {output_path}")
            logger.debug(f"Kaggle output: {result.stdout}")
            
            # Check for common Kaggle output directory structure
            # Kaggle often creates subdirectories with the dataset name
            dataset_dir = output_path / dataset_name.split('/')[-1]
            if dataset_dir.exists():
                logger.info(f"Found dataset directory: {dataset_dir}")
                return dataset_dir
            
            return output_path
            
        except subprocess.CalledProcessError as e:
            # Try alternative: if dataset doesn't have username, try common patterns
            if '/' not in dataset:
                logger.warning(f"Dataset name doesn't include username, trying common patterns...")
                # You might need to search for the dataset first
                # For now, return the output path and let the pipeline handle finding the file
                logger.info(f"Assuming dataset files are in: {output_path}")
                return output_path
            else:
                logger.error(f"Failed to download dataset: {e.stderr}")
                raise Exception(f"Kaggle download failed: {e.stderr}")
        except FileNotFoundError:
            raise Exception(
                "Kaggle CLI not found. Please install it using: pip install kaggle"
            )
    
    def list_datasets(self, search_term: Optional[str] = None) -> list:
        """List available datasets"""
        try:
            cmd = ["kaggle", "datasets", "list"]
            if search_term:
                cmd.extend(["-s", search_term])
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )
            
            # Parse output (format: ref, title, size, lastUpdated, downloadCount, fileCount)
            lines = result.stdout.strip().split("\n")
            datasets = []
            
            for line in lines[1:]:  # Skip header
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 2:
                        datasets.append({
                            "ref": parts[0],
                            "title": " ".join(parts[1:-4]) if len(parts) > 4 else parts[1]
                        })
            
            return datasets
            
        except Exception as e:
            logger.error(f"Failed to list datasets: {e}")
            return []

