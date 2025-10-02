import os
import sys
import logging

from dotenv import load_dotenv
from optparse import OptionParser

load_dotenv('config.env')

REPO_DIR = os.environ.get('DB_REPO_DIR')
SKIP_SUBDIRS = set(os.environ.get('SKIP_SUBDIRS').split(';'))
SKIP_FILES = set(os.environ.get('SKIP_FILES').split(';'))
MAX_RETRIES = int(os.environ.get('MAX_RETRIES'))
DB_HOST = os.environ.get('DATABASE_HOST')
DB_PORT = os.environ.get('DATABASE_PORT')
DB_NAME = os.environ.get('DATABASE_NAME')
LOG_LEVEL = os.environ.get('LOG_LEVEL')
LOG_FILE = os.environ.get('LOG_FILE')
PROJECT_ENCODING = os.environ.get('PROJECT_ENCODING') or 'utf8'
RUN_CONTEXT = os.environ.get('RUN_CONTEXT')


logger = logging.getLogger(__name__)
log_level = LOG_LEVEL
logger.setLevel(log_level)
log_file = open(LOG_FILE, 'w') if LOG_FILE else sys.stdout
log_handler = logging.StreamHandler(stream=log_file)
log_handler.setLevel(log_level)
app_log_formatter = logging.Formatter(
    '{levelname}> dtm:{asctime}; pid:{process}; m:{module}; line:{lineno}; mess:{message}',
    style='{'
)
log_handler.setFormatter(app_log_formatter)
logger.addHandler(log_handler)

parser = OptionParser()

parser.add_option('-n', '--dbusername', type='string', dest='db_user_name')
parser.add_option('-p', '--dbpassword', type='string', dest='db_pass')
parser.add_option('-d', '--dbname', type='string', dest='db_name')
parser.add_option('--include_files', type='string', dest='files_to_run')

CLI_ARGS, args = parser.parse_args()

if CLI_ARGS.files_to_run:
    CLI_ARGS.files_to_run = set(CLI_ARGS.files_to_run.split(';'))

if CLI_ARGS.db_name:
    DB_NAME = CLI_ARGS.db_name
