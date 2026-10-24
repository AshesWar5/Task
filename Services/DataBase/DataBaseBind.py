from Infractructure.Bind import Bind
from Services.DataBase.DatabaseConfig import DatabaseConfig
from Services.DataBase.DatabaseController import DatabaseController
from Services.DataBase.DataBaseFactory import DataBaseFactory
from Services.DataBase.DatabaseLocalMemoryService import DatabaseLocalMemoryService
from Services.DataBase.DatabaseLocalService import DatabaseLocalService
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.DataBase.IDatabaseLocalService import IDatabaseLocalService


class DataBaseBind(Bind):
    def __init__(self, config: DatabaseConfig):
        Bind.__init__(self)
        controller = DatabaseController(config)

        self.factory: IDatabaseFactory = DataBaseFactory(controller)

        #Initialize and Disposable managed by main.py.
        if config.use_redis is True:
            self.database_local: IDatabaseLocalService = DatabaseLocalService(config)
        else:
            self.database_local: IDatabaseLocalService = DatabaseLocalMemoryService()

        self.add(self.database_local)
        self.add(controller)