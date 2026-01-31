"""
Setup script for GitHub Repository Analyzer
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="github-repo-analyzer",
    version="1.0.0",
    author="StarkBot",
    author_email="starkbot@example.com",
    description="AI-powered GitHub repository analysis and insights",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/github-repo-analyzer",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Quality Assurance",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.25.0",
        "click>=7.0",
        "flask>=1.1.0",
        "radon>=4.0.0",
        "bandit>=1.7.0",
        "tabulate>=0.8.0",
        "urllib3>=1.26.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
            "black>=21.0.0",
            "flake8>=3.8.0",
            "mypy>=0.800",
        ],
        "test": [
            "pytest>=6.0.0",
            "pytest-cov>=2.10.0",
            "responses>=0.12.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "github-analyzer=analyzer.cli:main",
            "github-repo-analyzer=analyzer.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "analyzer": ["templates/*"],
    },
    keywords="github repository analysis code quality security complexity",
    project_urls={
        "Bug Reports": "https://github.com/your-username/github-repo-analyzer/issues",
        "Source": "https://github.com/your-username/github-repo-analyzer",
        "Documentation": "https://github.com/your-username/github-repo-analyzer#readme",
    },
)