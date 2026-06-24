from legacy.config.databases.biMktNaz import BiMktNaz
from legacy.config.databases.PBS_NAZARIA_DADOS import PbsNazariaDados
from legacy.config.databases.Senior import Senior
from legacy.config.databases.biSenior import BiSenior
from legacy.config.databases.biNazaria import BiNazaria
from legacy.config.databases.newBiMktNaz import NewBiMktNaz
from legacy.config.databases.fake_database import FakeDatabaseDriver
from enum import Enum


class Database(Enum):
    PBSNAZARIADADOS = 'PbsNazariaDados'
    BIMKTNAZ = 'biMktNaz'
    NEWBIMKTNAZ = 'NewBiMktNaz'
    SENIOR = 'Senior'
    BISENIOR = 'biSenior'
    BINAZARIA = 'biNazaria'
    FAKEDATABASE = 'FakeDatabase'

class DatabaseFactory:
    @staticmethod
    def getInstance(database_type):
        databases_classes = {
            Database.PBSNAZARIADADOS.value: PbsNazariaDados,
            Database.BIMKTNAZ.value: BiMktNaz,
            Database.NEWBIMKTNAZ.value: NewBiMktNaz,
            Database.SENIOR.value: Senior,
            Database.BISENIOR.value: BiSenior,
            Database.BINAZARIA.value: BiNazaria,
            Database.FAKEDATABASE.value: FakeDatabaseDriver
        }

        if isinstance(database_type, Database):
            if database_type.value in databases_classes:
                return databases_classes[database_type.value]()

        raise ValueError("Banco de dados não encontrado!")


__all__ = ['Database', 'DatabaseFactory']
