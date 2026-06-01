from setuptools import setup, find_packages

setup(
    name="ecg-rpeak-benchmark",
    version="0.1.0",
    description="Benchmark of Pan-Tompkins, Hamilton, and Engzee R-peak detectors on MIT-BIH",
    author="Jiang Zijie",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    python_requires=">=3.10",
    install_requires=[
        "numpy>=1.24.0",
        "scipy>=1.10.0",
        "wfdb>=4.1.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "pandas>=2.0.0",
    ],
)
