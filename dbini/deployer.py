import os
import logging
import json
from queue import Queue
from typing import Hashable

from . import (CLI_ARGS, REPO_DIR, SKIP_SUBDIRS, RUN_CONTEXT,
               SKIP_FILES, MAX_RETRIES, DB_NAME,
               DB_HOST, DB_PORT, LOG_LEVEL, PROJECT_ENCODING)

from .db_connectors import DBAccess, PostgreSQLAccess

logger = logging.getLogger(__name__)
logger.setLevel(LOG_LEVEL)


class Deployer:

    def __init__(self,
                 db_connector: DBAccess,
                 repo_path: str = REPO_DIR,
                 skip_subdirs: Hashable = SKIP_SUBDIRS,
                 skip_files: Hashable = SKIP_FILES,
                 files_to_run: Hashable = CLI_ARGS.files_to_run,
                 project_encoding: str = PROJECT_ENCODING,
                 run_context: str = RUN_CONTEXT):

        self.repo_path = repo_path
        self.skip_subdirs = skip_subdirs
        self.skip_files = skip_files
        self.db_connector = db_connector
        self.failed_queue = Queue()
        self.bag_files = []
        self.files_to_run = files_to_run
        self.encoding = project_encoding
        self.run_context = run_context

        self._cache_file = os.path.join(os.path.split(__file__)[0], '__dbini_cache__', '__cache__.json');
        if os.path.exists(self._cache_file):
            with open(self._cache_file, 'r') as f:
                _cache = f.read()
                self._cache = json.loads(_cache)
        else:
            self._cache = {'valid_order': []}

    @property
    def is_prod_run(self):
        return self.run_context == 'PROD'

    @property
    def valid_order(self):
        return self._cache['valid_order']

    @valid_order.setter
    def valid_order(self, value):
        self._cache['valid_order'] = value

    def save_cache(self):
        with open(self._cache_file, 'w') as f:
            f.write(json.dumps(self._cache))

    def get_current_run_files(self):
        res = []
        for (cur_dir, subdirs, f_names) in os.walk(self.repo_path, topdown=True):
            subdirs[:] = [d for d in subdirs if d not in self.skip_subdirs]

            if self.files_to_run:
                f_names[:] = [f for f in f_names if f in self.files_to_run]
            else:
                f_names[:] = [f for f in f_names if (f not in self.skip_files and f.endswith('.sql'))]

            res.extend([os.path.join(cur_dir, f_name) for f_name in f_names])

        return res

    def update_valid_order(self, current_run_files):
        cr_s, vo_set = set(current_run_files), set(self.valid_order)
        new_files = cr_s - vo_set
        dropped_files = vo_set - cr_s

        if dropped_files:
            logger.info(f'Those files were dropped: {chr(10).join(dropped_files)}')
        if new_files:
            logger.info(f'New files are {chr(10).join(new_files)}')

        if dropped_files:
            self.valid_order = [f for f in self.valid_order if f not in dropped_files]
        if new_files:
            self.valid_order.extend(new_files)

    def _process_first_walk(self):

        current_run_files = self.get_current_run_files()
        use_cache = bool(self.valid_order) and not self.files_to_run
        cur_dir = None

        if use_cache:
            self.update_valid_order(current_run_files)
            current_run_files = self.valid_order.copy()

        for file_path in current_run_files:
            if not cur_dir or cur_dir != os.path.split(file_path)[0]:
                cur_dir = os.path.split(file_path)[0]
                logger.info(f'Current dir is: {cur_dir}')

            logger.debug(f'Processing file: {file_path}')

            try:

                self.db_connector.execute_any_sql_file(file_path, encoding=self.encoding)
                if not use_cache:
                    self.valid_order.append(file_path)

            except Exception as e:

                logger.debug(f'Error occurred: {e}')
                logger.debug(f'Adding file to retry queue...')
                self.failed_queue.put((file_path, 0))  # retries cnt
                if use_cache:
                    self.valid_order.remove(file_path)

        logger.info(f'First dirtree walk is done, there are '
                    f'{self.failed_queue.qsize()} failed scripts to rerun.')

    def _process_failed_queue(self):
        if not self.failed_queue.empty():
            logger.info(f'Starting rerun procedure...')
            i = 0

            while not self.failed_queue.empty():

                i += 1
                if i % 100 == 0:
                    logger.info(f'Processing, files left to proceed: {self.failed_queue.qsize()}')

                try:

                    file_path, retries_cnt = self.failed_queue.get()
                    logger.debug(f'Retry attempt {retries_cnt} for file {file_path}...')
                    self.db_connector.execute_any_sql_file(file_path, encoding=self.encoding)

                    if not self.files_to_run:
                        self.valid_order.append(file_path)

                except Exception as e:

                    logger.debug(f'Error occurred: {e}')
                    retries_cnt += 1
                    if retries_cnt > MAX_RETRIES:
                        logger.debug(f'File {file_path} exceeded max retries count, excluding it from queue...')
                        self.bag_files.append(file_path)
                    else:
                        self.failed_queue.put((file_path, retries_cnt))

            logger.info(f'Finished working with undeployed files. {len(self.bag_files)} unrunnable files left.')

    def _process_bag_files(self):
        if self.bag_files:
            logger.info(f'Bag files report: ')

            for f in self.bag_files:
                try:

                    logger.info(f)
                    self.db_connector.execute_any_sql_file(f, encoding=self.encoding)

                except Exception as e:

                    if self.is_prod_run:
                        raise
                    else:
                        logger.info(f'Exception is: {e}')

            self._cache = {'valid_order': []}

    def deploy(self):

        logger.info(f'Starting deployment for repository {self.repo_path}')
        logger.info(f'Destination db is: {self.db_connector.db_name} at {self.db_connector.host}')

        self._process_first_walk()
        self._process_failed_queue()
        self._process_bag_files()

        if not self.files_to_run:
            self.save_cache()


postgre_deployer = Deployer(PostgreSQLAccess(
    user_name=CLI_ARGS.db_user_name,
    password=CLI_ARGS.db_pass,
    db_name=DB_NAME,
    host=DB_HOST,
    port=DB_PORT,
    autocommit=True
))
