#!/usr/bin/env python3
"""
Setup script for Amazon Bedrock Guardrails Implementation Guide
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="amazon-bedrock-guardrails-guide",
    version="1.0.0",
    author="Amazon Bedrock Guardrails Team",
    author_email="bedrock-guardrails@example.com",
    description="A comprehensive implementation guide for Amazon Bedrock Guardrails",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/amazon-bedrock-guardrails-guide",
    project_urls={
        "Bug Tracker": "https://github.com/your-username/amazon-bedrock-guardrails-guide/issues",
        "Documentation": "https://github.com/your-username/amazon-bedrock-guardrails-guide/docs",
        "Source Code": "https://github.com/your-username/amazon-bedrock-guardrails-guide",
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "docs": [
            "mkdocs>=1.5.0",
            "mkdocs-material>=9.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "bedrock-guardrails=insurance_ai:main",
        ],
    },
    keywords="amazon bedrock guardrails ai safety contextual grounding automated reasoning",
    zip_safe=False,
)
