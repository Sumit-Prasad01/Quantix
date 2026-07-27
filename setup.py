from setuptools import find_packages, setup

with open("requirements.txt", "r") as f:
    requirements = f.read().splitlines()


setup(
    name="Quantix",
    version="0.1",
    author="Sumit Prasad",
    packages=find_packages(),
    install_requires=requirements,
)
