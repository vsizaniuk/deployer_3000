from dbini.deployer import postgre_deployer

postgre_deployer.db_connector.execute_any_sql('alter user service nosuperuser')