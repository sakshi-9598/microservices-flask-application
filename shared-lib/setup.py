from setuptools import setup, find_packages

setup(
    name="shared-lib",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "flask",
        "redis",
        "python-dotenv",
        "PyJWT",
        "requests",
        "flask-sqlalchemy"
    ],
)
