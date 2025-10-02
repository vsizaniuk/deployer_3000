### Dbini tool (./dbini,  ./dbini.py and config.env)

The Dbini tool is designed to provide database initialization functionality. It can traverse repository tree and deploy (execute on target instance) all *.sql scripts it finds.

- ./dbini directory is a python package
- dbini.py is a top level script to call
- config.env is a config file

Tool works with the configuration file named `config.env` where following environment variables are defined:

- DB_REPO_DIR - repository root directory
- PROJECT_ENCODING - sql files encoding
- SKIP_SUBDIRS - list (; separated) of subdirectories to skip while traversing
- SKIP_FILES - list (; separated) of file names to skip while traversing
- MAX_RETRIES - maximum number of retries (in case of execution failure) per 1 file
- DATABASE_NAME - database name (could be overridden with cli argument -d)
- DATABASE_HOST 
- DATABASE_PORT 
- LOG_LEVEL - INFO and DEBUG available
- RUN_CONTEXT - value PROD leads to process fail in case of exceeding MAX_RETRIES for a file. Otherwise error report will be printed on screen and the process will finish normally.
- LOG_FILE - log file path
