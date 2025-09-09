"""Setup script for MySQL Agentic AI System."""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="mysql-agent",
    version="1.0.0",
    author="MySQL Agent Team",
    author_email="team@mysqlagent.com",
    description="AI-powered system for natural language to MySQL query translation",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/mysql-agent",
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
        "Programming Language :: Python :: 3.12",
        "Topic :: Database",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=[
        "langchain",
        "langchain-community",
        "langchain-core",
        "langgraph",
        "pymysql",
        "sqlalchemy",
        "cryptography",
        "google-generativeai",
        "langchain-google-genai",
        "streamlit",
        "fastapi",
        "uvicorn",
        "pydantic",
        "python-dotenv",
        "pyyaml",
        "pandas",
        "numpy",
        "structlog",
    ],
    extras_require={
        "dev": [
            "pytest",
            "pytest-asyncio",
            "black",
            "flake8",
            "mypy",
        ],
    },
    entry_points={
        "console_scripts": [
            "mysql-agent-web=src.interfaces.streamlit_app:main",
            "mysql-agent-api=src.interfaces.fastapi_app:run_server",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["config/*.yaml", "*.md"],
    },
)
