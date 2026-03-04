from setuptools import setup, find_packages # type: ignore


def get_license():
    with open("LICENSE", "r") as f:
        return f.read()

def get_version():
    with open("noen/version.txt", "r") as f:
        return f.read().strip()

def get_requirements():
    with open("requirements.txt", "r") as f:
        return f.readlines()


setup(
    name='Noen',
    version=get_version(),
    install_requires=get_requirements(),
    packages=find_packages(),
    license=get_license(),
    long_description="If you're here, you know what this is.",
)