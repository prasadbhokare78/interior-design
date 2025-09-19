# Configuration settings for the FastAPI application
import os
from dotenv import load_dotenv

def load_env(env):
    env_path = os.path.join(os.path.dirname(__file__), 'env_files', env, '.env')
    if os.path.exists(env_path):
        load_dotenv(env_path)
        print(f"Loaded {env} environment configuration")
    else:
        print(f"Warning: .env file for {env} not found. Using default environment variables.")

# Load environment (default to 'dev' if not provided)
current_env = os.getenv('ENV', 'dev')
load_env(current_env)



class Configuration:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
    AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY")
    SECRET_KEY = os.getenv("SECRET_KEY")
    AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY")
    FRONTEND_URL = os.getenv("FRONTEND_URL")
    HF_INFERENCE_KEY = os.getenv("HF_INFERENCE_KEY")
    FAL_KEY = os.getenv("FAL_KEY")
    AWS_REGION = os.getenv("AWS_REGION")
    ALGORITHM = os.getenv("ALGORITHM")