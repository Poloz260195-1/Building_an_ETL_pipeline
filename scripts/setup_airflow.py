#!/usr/bin/env python3
"""
Airflow Setup Script for ETL Pipeline

This script helps set up Apache Airflow for the ETL pipeline project.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install project dependencies."""
    print("Installing dependencies...")
    try:
        subprocess.run([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ], check=True)
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        sys.exit(1)

def setup_airflow_home():
    """Set up Airflow home directory."""
    airflow_home = os.path.join(os.getcwd(), 'airflow')
    
    if not os.path.exists(airflow_home):
        os.makedirs(airflow_home)
        print(f"✓ Created Airflow home directory: {airflow_home}")
    else:
        print(f"✓ Airflow home directory already exists: {airflow_home}")
    
    # Set environment variable
    os.environ['AIRFLOW_HOME'] = airflow_home
    return airflow_home

def initialize_airflow_db():
    """Initialize Airflow database."""
    print("Initializing Airflow database...")
    try:
        subprocess.run(['airflow', 'db', 'init'], check=True)
        print("✓ Airflow database initialized")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to initialize Airflow database: {e}")
        sys.exit(1)

def create_airflow_user():
    """Create Airflow admin user."""
    print("Creating Airflow admin user...")
    try:
        subprocess.run([
            'airflow', 'users', 'create',
            '--username', 'admin',
            '--firstname', 'Admin',
            '--lastname', 'User',
            '--role', 'Admin',
            '--email', 'admin@example.com',
            '--password', 'admin'
        ], check=True)
        print("✓ Airflow admin user created")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to create Airflow user: {e}")
        sys.exit(1)

def setup_dags_directory(airflow_home):
    """Set up DAGs directory and copy DAG files."""
    dags_dir = os.path.join(airflow_home, 'dags')
    
    if not os.path.exists(dags_dir):
        os.makedirs(dags_dir)
        print(f"✓ Created DAGs directory: {dags_dir}")
    
    # Copy DAG files
    dag_files = [
        'Building_an_ETL_pipeline.py',
        'Building_an_ETL_pipeline_improved.py'
    ]
    
    for dag_file in dag_files:
        if os.path.exists(dag_file):
            shutil.copy2(dag_file, dags_dir)
            print(f"✓ Copied {dag_file} to DAGs directory")
        else:
            print(f"⚠ Warning: {dag_file} not found")

def create_env_file():
    """Create .env file from example if it doesn't exist."""
    if not os.path.exists('.env') and os.path.exists('env.example'):
        shutil.copy2('env.example', '.env')
        print("✓ Created .env file from env.example")
        print("⚠ Please edit .env file with your actual configuration")
    elif os.path.exists('.env'):
        print("✓ .env file already exists")
    else:
        print("⚠ No env.example file found")

def print_next_steps():
    """Print next steps for the user."""
    print("\n" + "=" * 50)
    print("SETUP COMPLETE!")
    print("=" * 50)
    print("\nNext steps:")
    print("1. Edit .env file with your configuration")
    print("2. Start Airflow webserver:")
    print("   airflow webserver --port 8080")
    print("3. In another terminal, start the scheduler:")
    print("   airflow scheduler")
    print("4. Open http://localhost:8080 in your browser")
    print("5. Login with admin/admin")
    print("6. Enable your DAG in the Airflow UI")
    print("\nFor more information, see DEPLOYMENT.md")

def main():
    """Main setup function."""
    print("=" * 50)
    print("ETL Pipeline Airflow Setup")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Set up Airflow
    airflow_home = setup_airflow_home()
    
    # Initialize database
    initialize_airflow_db()
    
    # Create admin user
    create_airflow_user()
    
    # Set up DAGs
    setup_dags_directory(airflow_home)
    
    # Create environment file
    create_env_file()
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main() 