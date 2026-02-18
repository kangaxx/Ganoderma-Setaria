from setuptools import setup, find_packages

setup(
    name="ganoderma-setaria",
    version="1.0.0",
    description="Private web browser with automation and server communication",
    author="Ganoderma Team",
    packages=find_packages(),
    install_requires=[
        "selenium>=4.15.0",
        "webdriver-manager>=4.0.1",
        "PyQt5>=5.15.10",
        "PyQtWebEngine>=5.15.6",
        "requests>=2.31.0",
        "urllib3>=2.1.0",
        "cryptography>=41.0.7",
        "pycryptodome>=3.19.0",
        "pyautogui>=0.9.54",
        "pynput>=1.7.6",
        "python-dotenv>=1.0.0",
        "pyyaml>=6.0.1",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "ganoderma=ganoderma.main:main",
        ],
    },
)
