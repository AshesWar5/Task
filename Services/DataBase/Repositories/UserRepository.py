from Services.DataBase.Models.UserModel import UserModel
from Services.DataBase.Repositories.RepositoryAbstract import RepositoryAbstract


class UserRepository(RepositoryAbstract[UserModel]):
    model = UserModel
