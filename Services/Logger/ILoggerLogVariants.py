from abc import abstractmethod


class ILoggerDebug:
    @abstractmethod
    def debug(self, message: object):
        raise NotImplementedError


class ILoggerLog:
    @abstractmethod
    def info(self, message: object):
        raise NotImplementedError


class ILoggerError:
    @abstractmethod
    def error(self, message: object):
        raise NotImplementedError


class ILoggerCritical:
    @abstractmethod
    def critical(self, message: object, *args):
        raise NotImplementedError


class ILoggerWarning:
    @abstractmethod
    def warning(self, message: object):
        raise NotImplementedError