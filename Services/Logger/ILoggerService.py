from Infractructure.IDisposable import IDisposable
from Infractructure.IInitialize import IInitialize
from Services.Logger.ILoggerLogVariants import ILoggerDebug, ILoggerLog, ILoggerError, ILoggerCritical, ILoggerWarning


class ILoggerService(IInitialize, IDisposable, ILoggerDebug, ILoggerLog, ILoggerError,
                     ILoggerCritical, ILoggerWarning):
    LEVELS = {
        "DEBUG": 10,
        "INFO": 20,
        "WARNING": 30,
        "ERROR": 40,
        "CRITICAL": 50
    }