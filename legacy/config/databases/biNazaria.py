from legacy.config.logger.logging import logger
import os
from dotenv import load_dotenv
from legacy.config.databases.connections.postgres_connection import PostgresDB
from legacy.factories.database_driver_factory import DatabaseDriverFactory

load_dotenv()

class BiNazaria():
    def __init__(self):
        self.name = 'biNazaria'
        self.driver = 'pgsql'
        self.host = os.getenv("DB_BIMKTNAZ_POSTGRES_HOST")
        self.port = os.getenv("DB_BIMKTNAZ_POSTGRES_PORT")
        self.database = os.getenv("DB_BINAZARIA_POSTGRES_DATABASE")
        self.username = os.getenv("DB_BIMKTNAZ_POSTGRES_USERNAME")
        self.password = os.getenv("DB_BIMKTNAZ_POSTGRES_PASSWORD")

    def getDriver(self):
        return DatabaseDriverFactory.getInstance(self.driver)

    def connection(self):
        driver = self.getDriver()
        try:

            return driver.connection(
                        self.database,
                        self.username,
                        self.password,
                        self.host,
                        self.port
                    )
        except Exception as e:
            logger.error("Erro ao tentar conectar ao driver {} no banco {}".format(self.driver, self.database))
            raise e
    