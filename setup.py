from setuptools import setup

setup(
    name='dbini',
    version='0.0.1',
    description='Utility to create a database from scratch from source repository code',
    author='Vladimir Sizaniuk',
    author_email='vsizaniuk@gmail.com',
    python_requires=">=3.8",
    packages=['dbini',],
    install_requires=[
        'psycopg[binary,pool]',
        'python-dotenv',
        'oracledb',
    ],

    entry_points={
        'console_scripts': [
            'dbini = main:main',
        ]
    }
)