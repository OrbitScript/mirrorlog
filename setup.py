from setuptools import setup, find_packages

with open("README.md", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="mirrorlog",
    version="1.0.0",
    author="OrbitScript",
    description="Functions that narrate themselves.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/OrbitScript/mirrorlog",
    packages=find_packages(),
    python_requires=">=3.7",
    install_requires=[],  # zero dependencies
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Software Development :: Libraries",
        "Topic :: Software Development :: Debuggers",
    ],
    keywords=["logging", "debugging", "decorator", "observability", "fun"],
)
