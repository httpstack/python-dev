class Logger:
    def __init__(self, level: str = 'INFO', file: str = '/app/logs/app.log'):
        self.level = level
        self.file = file

    def log(self, message: str, level: str = 'INFO'):
        if self._should_log(level):
            with open(self.file, 'a') as log_file:
                log_file.write(f'[{level}] {message}\n')

    def _should_log(self, level: str) -> bool:
        levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        return levels.index(level) >= levels.index(self.level)