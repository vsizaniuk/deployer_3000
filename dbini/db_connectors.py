import psycopg
from psycopg.rows import dict_row

import oracledb

from enum import Enum
from abc import ABC, abstractmethod


class RDBMSTypes(Enum):
    postgresql = (1, ';')
    oracle = (2, ';')
    mssql = (3, 'GO')

    @property
    def sql_sep(self):
        return self.value[1]


class DBAccess(ABC):

    @abstractmethod
    def __init__(self):
        self.conn = None
        self.rdbms_type: RDBMSTypes = None
        self.db_name = None
        ...

    def __str__(self):
        return f'DB driver for database {self.db_name} (rdbms is {self.rdbms_type})'

    @property
    def connected(self):
        return bool(self.conn)

    @property
    def sql_sep(self):
        return self.rdbms_type.sql_sep

    @abstractmethod
    def execute_any_sql(self, sql, *params, commit=True, dict_rows=True):
        ...

    def execute_any_sql_file(self, file_path, encoding='utf8'):
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read().replace('%', '%%')
            self.execute_any_sql(content)

    def close_conn(self):
        if self.conn:
            self.conn.close()
            self.conn = None


class PostgreSQLAccess(DBAccess):

    def __init__(self,
                 user_name: str,
                 password: str,
                 db_name: str,
                 host: str,
                 port=5432,
                 autocommit=False):
        self.rdbms_type = RDBMSTypes.postgresql
        self.user_name = user_name
        self.password = password
        self.db_name = db_name
        self.host = host
        self.port = port
        self.conn: psycopg.Connection = None
        self.autocommit = autocommit

    @property
    def conn_str(self):
        return 'host={} port={} dbname={} user={} password={}'.format(self.host,
                                                                      self.port,
                                                                      self.db_name,
                                                                      self.user_name,
                                                                      self.password)

    def connect(self):
        if not self.conn:
            self.conn = psycopg.connect(self.conn_str, autocommit=self.autocommit)

    def execute_any_sql(self, sql, *params, commit=True, dict_rows=True):
        if not self.connected:
            self.connect()

        with self.conn.cursor(row_factory=dict_row if dict_rows else None) as cur:
            cur.execute(sql, params)

        if commit:
            self.conn.commit()


class OracleSQLAccess(DBAccess):

    def __init__(self,
                 user_name: str,
                 password: str,
                 db_name: str,  # service_name
                 host: str,
                 port=1521):
        self.rdbms_type = RDBMSTypes.oracle
        self.user_name = user_name
        self.password = password
        self.db_name = db_name
        self.host = host
        self.port = port
        self.conn: oracledb.Connection = None

    @staticmethod
    def set_row_factory(cursor: oracledb.Cursor):
        columns = [col[0] for col in cursor.description]
        cursor.rowfactory = lambda *args: dict(zip(columns, args))
        return cursor

    @property
    def conn_str(self):
        return oracledb.ConnectParams(host=self.host, port=self.port, service_name=self.db_name)

    def connect(self):
        if not self.connected:
            self.conn = oracledb.connect(user=self.user_name,
                                         password=self.password,
                                         params=self.conn_str)

    def execute_any_sql(self, sql: str, *params, commit=True, dict_rows=True):
        if not self.connected:
            self.connect()

        with self.conn.cursor() as cur:
            cur.execute(sql, params)

        if commit:
            self.conn.commit()
