#!/usr/bin/env python3
"""
Test runner script for ETL Pipeline

This script runs all tests for the ETL pipeline project.
"""

import sys
import os
import subprocess
import unittest

# Add project root to path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

def run_tests():
    """Run all tests for the project."""
    print("Running ETL Pipeline tests...")
    
    # Discover and run tests
    loader = unittest.TestLoader()
    start_dir = os.path.join(project_root, 'tests')
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

def run_linting():
    """Run code linting checks."""
    print("Running code linting...")
    
    try:
        # Run flake8
        subprocess.run([
            sys.executable, '-m', 'flake8', 
            'Building_an_ETL_pipeline.py',
            'Building_an_ETL_pipeline_improved.py',
            'tests/'
        ], check=True)
        print("✓ Linting passed")
        return True
    except subprocess.CalledProcessError:
        print("✗ Linting failed")
        return False

def run_type_checking():
    """Run type checking with mypy."""
    print("Running type checking...")
    
    try:
        subprocess.run([
            sys.executable, '-m', 'mypy',
            'Building_an_ETL_pipeline_improved.py',
            '--ignore-missing-imports'
        ], check=True)
        print("✓ Type checking passed")
        return True
    except subprocess.CalledProcessError:
        print("✗ Type checking failed")
        return False

def main():
    """Main function to run all checks."""
    print("=" * 50)
    print("ETL Pipeline Test Suite")
    print("=" * 50)
    
    success = True
    
    # Run linting
    if not run_linting():
        success = False
    
    # Run type checking
    if not run_type_checking():
        success = False
    
    # Run unit tests
    if not run_tests():
        success = False
    
    print("=" * 50)
    if success:
        print("✓ All checks passed!")
        sys.exit(0)
    else:
        print("✗ Some checks failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 