#!/usr/bin/env python3
"""
AgentSentinel Setup
===================
Self-Healing Agent Connection System for BCH

Install:
    pip install -e .

Author: Team Brain (Opus - Architect)
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="agentsentinel",
    version="2.0.0",
    author="Team Brain",
    author_email="logan@metaphy.io",
    description="Self-Healing Agent Connection System for BCH",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/DonkRonk17/AgentSentinel",

    py_modules=[
        "agent_sentinel",
        "poke_agent",
        "clio_sentinel",
        "poke_clio",
    ],

    python_requires=">=3.8",

    install_requires=[
        "websockets>=10.0",
    ],

    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
        ],
        "throttle": [
            "asyncio-throttle>=1.0.0",
        ],
    },

    entry_points={
        "console_scripts": [
            "agent-sentinel=agent_sentinel:main",
            "poke-agent=poke_agent:main",
        ],
    },

    classifiers=[
        "Development Status :: 4 - Beta",
        "Environment :: Console",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Communications",
        "Topic :: System :: Monitoring",
        "Topic :: System :: Networking",
    ],

    keywords=[
        "websocket",
        "agent",
        "sentinel",
        "bch",
        "monitoring",
        "auto-reconnect",
        "heartbeat",
    ],

    project_urls={
        "Bug Reports": "https://github.com/DonkRonk17/AgentSentinel/issues",
        "Source": "https://github.com/DonkRonk17/AgentSentinel",
        "Documentation": "https://github.com/DonkRonk17/AgentSentinel#readme",
    },
)
