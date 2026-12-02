from setuptools import setup, find_packages

setup(
    name="health_ai",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.20.0",
        "openai>=1.0.0",
        "openai-agents>=0.1.0",  # OpenAI Voice Agent SDK
        "python-dotenv>=0.19.0",  # For loading environment variables from .env file
    ],
    entry_points={
        "console_scripts": [
            "health-ai=health_ai.__main__:main",
        ],
    },
    author="Health AI Team",
    author_email="info@healthai.example.com",
    description="Voice-Assisted Healthcare Intake Assistant",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Healthcare Industry",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
    ],
)
