from lexer import lex
from parser import Parser

class Importer:
    def __init__(self, interpreter):
        self.interpreter = interpreter
        self.imported_files = set()
    
    def import_code(self, code, filename):
        """Импортирует и выполняет код из файла"""
        if filename in self.imported_files:
            return  # Уже импортирован, избегаем циклических импортов
        
        self.imported_files.add(filename)
        
        try:
            # Лексический и синтаксический анализ
            tokens = list(lex(code))
            parser = Parser(tokens)
            ast = parser.parse()
            
            # Сохраняем текущее состояние
            old_env = self.interpreter.env
            old_functions = self.interpreter.functions.copy()
            
            # Создаем новую область видимости для импорта
            self.interpreter.env = {'__parent__': old_env}
            self.interpreter.functions = old_functions.copy()
            
            # Выполняем импортированный код
            result = self.interpreter.eval(ast)
            
            # Восстанавливаем состояние, но оставляем новые определения
            self.interpreter.env = old_env
            
            return result
            
        except Exception as e:
            raise ImportError(f"Ошибка при импорте файла '{filename}': {e}")