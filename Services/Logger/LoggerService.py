import inspect
import os
from datetime import datetime

from Services.Logger.ILoggerService import ILoggerService


class LoggerService(ILoggerService):
    def __init__(self, log_file="logger.txt", level="INFO"):
        self.log_file = log_file
        self.level = level.upper()

    async def initialize(self):
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w+"):
                pass

    async def disposable(self):
        pass

    def debug(self, message):
        self.__write_log("DEBUG", message)

    def info(self, message):
        self.__write_log("INFO", message)

    def warning(self, message):
        self.__write_log("WARNING", message)

    def error(self, message):
        self.__write_log("ERROR", message)

    def critical(self, message, *args):
        self.__write_log("CRITICAL", message)
        raise Exception(*args)

    def __get_caller_info(self):
        # Получаем стек вызова
        frame = inspect.currentframe()
        outer_frames = inspect.getouterframes(frame)

        # Данные о вызывающей функции
        caller_frame = outer_frames[2]
        module_name = caller_frame.frame.f_globals["__name__"]
        file_name = caller_frame.filename
        line_number = caller_frame.lineno
        function_name = caller_frame.function

        return module_name, file_name, line_number, function_name

    def __write_log(self, level, message):
        module_name, file_name, line_number, function_name = self.__get_caller_info()
        with open(self.log_file, 'a') as log:
            message = f"{datetime.now()} - {level} - {message} " \
                      f"[{module_name} -> {function_name}() in {file_name}:{line_number}]\n"
            log.write(message)
            print(message)
