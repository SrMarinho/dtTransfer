from legacy.config.logger.logging import logger
import os
from dotenv import load_dotenv
from legacy.config.databases.connections.oracle_connection import OracleDB
from legacy.factories.database_driver_factory import DatabaseDriverFactory

load_dotenv()

class Senior():
    def __init__(self):
        self.name = 'Senior'
        self.driver = 'oracle'
        self.serviceName = os.getenv("DB_SENIOR_ORACLE_SERVICE_NAME")
        self.host = os.getenv("DB_SENIOR_ORACLE_HOST")
        self.port = os.getenv("DB_SENIOR_ORACLE_PORT")
        self.username = os.getenv("DB_SENIOR_ORACLE_USER")
        self.password = os.getenv("DB_SENIOR_ORACLE_PASSWORD")
    def connection(self):
        driver = DatabaseDriverFactory.getInstance(self.driver)

        try:
            return driver.connection(
                        self.serviceName,
                        self.username,
                        self.password,
                        self.host,
                        self.port
                    )
        except Exception as e:
            logger.error(f"Erro ao tentar conectar ao driver {self.driver} no banco {self.database} - {e}")
            raise e
