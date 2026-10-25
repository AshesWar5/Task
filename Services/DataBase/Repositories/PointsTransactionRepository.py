from Services.DataBase.Models.PointsTransactionModel import PointsTransactionModel
from Services.DataBase.Repositories.RepositoryAbstract import RepositoryAbstract


class PointsTransactionRepository(RepositoryAbstract[PointsTransactionModel]):
    model = PointsTransactionModel
