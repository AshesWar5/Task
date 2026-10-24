from Services.DataBase.IDatabaseController import IDatabaseController
from Services.DataBase.IDatabaseFactory import IDatabaseFactory
from Services.DataBase.UnitOfWork import UnitOfWork

class DataBaseFactory(IDatabaseFactory):
    def __init__(self, database_controller: IDatabaseController):
        self.database_controller = database_controller

    def unit_of_work(self) -> UnitOfWork:
        # The session factory exists only after DatabaseController.initialize().
        return UnitOfWork(self.database_controller.session_factory)
