from dbini.deployer import postgre_deployer

postgre_deployer.db_connector.execute_any_sql('create database sar')
postgre_deployer.db_connector.execute_any_sql_file('./create.sql')
