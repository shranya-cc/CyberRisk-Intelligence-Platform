"""
azure_uploader.py
CyberRisk Intelligence Platform
Handles uploading models and reports to Azure Blob Storage.
"""

import os
from datetime import datetime
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient

# Load environment variables from .env file
load_dotenv()

# Container names
MODEL_CONTAINER   = "models"
REPORTS_CONTAINER = "reports"

def get_client():
    """Create and return a BlobServiceClient using connection string from .env"""
    conn_str = os.getenv("AZURE_CONNECTION_STRING")
    if not conn_str:
        raise ValueError("AZURE_CONNECTION_STRING not found in .env file!")
    return BlobServiceClient.from_connection_string(conn_str)

def create_containers():
    """Create blob containers if they don't exist"""
    client = get_client()
    for container in [MODEL_CONTAINER, REPORTS_CONTAINER]:
        try:
            client.create_container(container)
            print(f"✅ Container '{container}' created!")
        except Exception:
            print(f"ℹ️  Container '{container}' already exists.")

def upload_file(local_path: str, container: str, blob_name: str = None):
    """
    Upload a single file to Azure Blob Storage.
    
    Args:
        local_path: Path to local file
        container:  Target container name
        blob_name:  Name in blob storage (defaults to filename)
    """
    if not os.path.exists(local_path):
        print(f"❌ File not found: {local_path}")
        return False

    if blob_name is None:
        blob_name = os.path.basename(local_path)

    try:
        client     = get_client()
        blob_client = client.get_blob_client(container=container, blob=blob_name)
        with open(local_path, "rb") as f:
            blob_client.upload_blob(f, overwrite=True)
        print(f"✅ Uploaded: {blob_name} → {container}/")
        return True
    except Exception as e:
        print(f"❌ Upload failed for {blob_name}: {e}")
        return False

def upload_models(models_dir: str):
    """Upload all model files from models/ directory"""
    print("\n📦 Uploading models to Azure Blob Storage...")
    files = [
        "isolation_forest.joblib",
        "xgboost_risk_scorer.joblib",
        "scaler.joblib",
        "selected_features.json"
    ]
    success = 0
    for f in files:
        path = os.path.join(models_dir, f)
        if upload_file(path, MODEL_CONTAINER):
            success += 1
    print(f"\n✅ {success}/{len(files)} model files uploaded successfully!")

def upload_report(report_path: str):
    """Upload a generated PDF report to Azure Blob Storage"""
    print("\n📄 Uploading report to Azure Blob Storage...")
    filename  = os.path.basename(report_path)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    blob_name = f"cyberrisk_report_{timestamp}.pdf"
    if upload_file(report_path, REPORTS_CONTAINER, blob_name):
        print(f"✅ Report available at: {REPORTS_CONTAINER}/{blob_name}")
        return blob_name
    return None

def list_blobs(container: str):
    """List all files in a container"""
    try:
        client    = get_client()
        container_client = client.get_container_client(container)
        blobs     = list(container_client.list_blobs())
        if blobs:
            print(f"\n📁 Files in '{container}' container:")
            for blob in blobs:
                size_kb = blob.size / 1024
                print(f"   • {blob.name} ({size_kb:.1f} KB)")
        else:
            print(f"ℹ️  Container '{container}' is empty.")
        return blobs
    except Exception as e:
        print(f"❌ Could not list blobs: {e}")
        return []

if __name__ == "__main__":
    print("🌸 CyberRisk Intelligence Platform — Azure Uploader")
    print("=" * 52)

    # Setup containers
    create_containers()

    # Upload models
    base       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(base, "models")
    upload_models(models_dir)

    # List what's in Azure
    print()
    list_blobs(MODEL_CONTAINER)
    list_blobs(REPORTS_CONTAINER)

    print("\n🌸 Azure upload complete!")