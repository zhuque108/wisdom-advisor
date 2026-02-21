from setuptools import setup, find_packages

setup(
    name="wisdom-advisor",
    version="0.1.0",
    description="Personal AI Think Tank for Decision-Making Support",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(),
    install_requires=[
        "openai>=1.12.0",
        "anthropic>=0.18.0",
        "memos>=0.1.0",
        "rich>=13.7.0",
        "questionary>=2.0.0",
        "typer>=0.9.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "loguru>=0.7.2",
    ],
    extras_require={
        "chinese": [
            "dashscope>=1.14.0",
            "zhipuai>=2.0.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "wisdom=cli.main:app",
        ]
    },
    python_requires=">=3.8",
)
