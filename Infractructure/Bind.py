from Infractructure.IBuildClass import IBuildClass
from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize


class Bind(IInitialize, IDisposable, IBuildClass):
    def __init__(self):
        self.__builds: list[IBuildClass] = []
        self.__initializes: list[IInitialize] = []
        self.__disposables: list[IDisposable] = []
        self.__kwargs_for_builds: dict[int, dict[str, object]] = {}

    def add(self, obj: object, **kwargs_for_builds):
        if isinstance(obj, IBuildClass):
            self.__builds.append(obj)
            self.__kwargs_for_builds[len(self.__kwargs_for_builds)] = kwargs_for_builds

        if isinstance(obj, IInitialize):
            self.__initializes.append(obj)

        if isinstance(obj, IDisposable):
            self.__disposables.append(obj)


    async def build(self, **kwargs):
        for index in range(0, len(self.__builds)):
            await self.__builds[index].build(**self.__kwargs_for_builds[index])

        self.__builds.clear()
        self.__kwargs_for_builds.clear()

    async def initialize(self):
        for initial in self.__initializes:
            await initial.initialize()
            # try:
            #     await initial.initialize()
            # except:
            #     print(f"Failed to initialize {initial.__class__.__name__}")

        self.__initializes.clear()

    async def disposable(self):
        for disposable in self.__disposables:
            await disposable.disposable()

        self.__disposables.clear()