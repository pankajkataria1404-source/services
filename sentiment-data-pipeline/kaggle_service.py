"""
Service for downloading data from Kaggle
"""
import os
import json
import subprocess
import requests
import zipfile
from pathlib import Path
from typing import Optional
from config import settings
import logging

logger = logging.getLogger(__name__)

# Try to use Python API, fallback to HTTP API, then CLI
USE_PYTHON_API = False
USE_HTTP_API = True  # Use direct HTTP API as primary method

try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    USE_PYTHON_API = True
    logger.info("Kaggle Python API available")
except ImportError:
    logger.warning("Kaggle Python API not available, will use HTTP API or CLI")


class KaggleService:
    """Service for interacting with Kaggle API"""
    
    def __init__(self):
        self.data_dir = Path(settings.KAGGLE_DATA_DIR)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self._setup_kaggle_credentials()
        self.api = None
        if USE_PYTHON_API:
            try:
                self.api = KaggleApi()
                self.api.authenticate()
                logger.info("Kaggle Python API initialized")
            except Exception as e:
                logger.warning(f"Failed to initialize Kaggle Python API: {e}")
                self.api = None
    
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
    
    def _download_via_http(self, dataset: str, output_path: Path, unzip: bool = True) -> Path:
        """Download dataset using Kaggle HTTP API directly"""
        username = settings.KAGGLE_USERNAME
        key = settings.KAGGLE_KEY
        
        if not username or not key:
            raise Exception("Kaggle credentials (KAGGLE_USERNAME and KAGGLE_KEY) are required")
        
        # Parse dataset name
        if '/' in dataset:
            owner, dataset_name = dataset.split('/', 1)
        else:
            raise Exception(f"Dataset name must be in format 'username/dataset-name', got: {dataset}")
        
        # Kaggle API endpoint
        api_url = f"https://www.kaggle.com/api/v1/datasets/download/{owner}/{dataset_name}"
        
        logger.info(f"Downloading dataset via HTTP API: {dataset}")
        
        # Download with authentication
        response = requests.get(
            api_url,
            auth=(username, key),
            stream=True,
            timeout=300
        )
        
        if response.status_code != 200:
            raise Exception(f"Failed to download dataset: HTTP {response.status_code} - {response.text}")
        
        # Save zip file
        zip_path = output_path / f"{dataset_name}.zip"
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        logger.info(f"Downloaded zip file: {zip_path}")
        
        # Unzip if requested
        if unzip:
            logger.info(f"Extracting zip file...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(output_path)
            zip_path.unlink()  # Remove zip file after extraction
            logger.info(f"Extracted to: {output_path}")
        
        # Check for dataset subdirectory
        dataset_dir = output_path / dataset_name
        if dataset_dir.exists():
            return dataset_dir
        
        return output_path
    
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
        
        dataset_name = dataset
        logger.info(f"Downloading dataset: {dataset_name}")
        
        # Method 1: Try Python API if available
        if self.api:
            try:
                logger.info(f"Using Kaggle Python API to download: {dataset_name}")
                self.api.dataset_download_files(
                    dataset=dataset_name,
                    path=str(output_path),
                    unzip=unzip
                )
                logger.info(f"Dataset downloaded successfully to {output_path}")
                
                dataset_dir = output_path / dataset_name.split('/')[-1]
                if dataset_dir.exists():
                    return dataset_dir
                return output_path
            except Exception as e:
                logger.warning(f"Python API download failed: {e}, trying HTTP API")
        
        # Method 2: Use HTTP API (primary fallback - doesn't require kaggle package)
        if USE_HTTP_API:
            try:
                return self._download_via_http(dataset_name, output_path, unzip)
            except Exception as e:
                logger.warning(f"HTTP API download failed: {e}, trying CLI")
        
        # Method 3: Fallback to CLI (may not work due to kaggle package issues)
        try:
            logger.info(f"Using Kaggle CLI to download: {dataset_name}")
            cmd = ["kaggle", "datasets", "download", "-d", dataset_name, "-p", str(output_path)]
            
            if unzip:
                cmd.append("--unzip")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True,
                timeout=600
            )
            
            logger.info(f"Dataset downloaded successfully to {output_path}")
            
            dataset_dir = output_path / dataset_name.split('/')[-1]
            if dataset_dir.exists():
                return dataset_dir
            
            return output_path
            
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr or e.stdout or str(e)
            logger.error(f"CLI download failed: {error_msg}")
            raise Exception(f"Kaggle download failed: {error_msg}")
        except FileNotFoundError:
            raise Exception("Kaggle CLI not found and HTTP API failed. Please check credentials.")
        except Exception as e:
            raise Exception(f"Kaggle download failed: {str(e)}")
    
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
