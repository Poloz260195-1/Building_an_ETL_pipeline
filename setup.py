from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="building-an-etl-pipeline",
    version="1.0.0",
    author="Алексей Полозов",
    author_email="aleksej.polozov.bel8894@example.com",
    description="ETL-пайплайн для обработки данных пользователей с использованием Apache Airflow и ClickHouse",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/building-an-etl-pipeline",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
    },
    entry_points={
        "console_scripts": [
            "etl-pipeline=Building_an_ETL_pipeline.Building_an_ETL_pipeline:main",
        ],
    },
) 