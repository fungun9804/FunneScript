import math

class FsBase:
    """Базовый класс для всех узлов AST"""
    def __init__(self, _eval: callable):
        self._eval = _eval
    
    def __repr__(self):
        attrs = []
        for attr in getattr(self, '__match_args__', []):
            value = getattr(self, attr, None)
            attrs.append(f"{attr}={repr(value)}")
        return f"{self.__class__.__name__}({', '.join(attrs)})"


# ================ Базовые типы данных ================

class FsNumber(FsBase):
    __match_args__ = ("value",)
    
    def __init__(self, value):
        super().__init__(
            _eval=lambda x, node: node.value
        )
        self.value = value


class FsString(FsBase):
    __match_args__ = ("value",)
    
    def __init__(self, value):
        super().__init__(
            _eval=lambda x, node: node.value
        )
        self.value = value


class FsBoolean(FsBase):
    __match_args__ = ("value",)
    
    def __init__(self, value):
        super().__init__(
            _eval=lambda x, node: node.value
        )
        self.value = bool(value)


class FsNil(FsBase):
    __match_args__ = ()
    
    def __init__(self):
        super().__init__(
            _eval=lambda x, node: None
        )


# ================ Переменные и операции ================

class FsVariable(FsBase):
    __match_args__ = ("name",)
    
    def __init__(self, name):
        def _eval(x, node):
            # Поиск в цепочке областей видимости
            env = x.env
            while env:
                if node.name in env and node.name != '__parent__':
                    return env[node.name]
                env = env.get('__parent__', None)
            raise NameError(f"Пельменная '{node.name}' не найдена")
        
        super().__init__(_eval)
        self.name = name


class FsBinOp(FsBase):
    __match_args__ = ("left", "op", "right")
    
    def __init__(self, left, op, right):
        def _eval(x, node):
            _left = x.eval(node.left)
            _right = x.eval(node.right)
            
            operators = {
                # Арифметические операции
                '+': lambda a, b: a + b,
                '-': lambda a, b: a - b,
                '*': lambda a, b: a * b,
                '/': lambda a, b: 
                    a / b if b != 0 else self._raise_zero_division(),
                '%': lambda a, b: a % b if isinstance(a, (int, float)) and isinstance(b, (int, float)) else None,
                '^': lambda a, b: a ** b,
                
                # Операции сравнения
                '==': lambda a, b: a == b,
                '!=': lambda a, b: a != b,
                '<': lambda a, b: a < b,
                '<=': lambda a, b: a <= b,
                '>': lambda a, b: a > b,
                '>=': lambda a, b: a >= b,
                
                # Логические операции
                'AND': lambda a, b: bool(a) and bool(b),
                'OR': lambda a, b: bool(a) or bool(b),
            }
            
            if node.op in operators:
                try:
                    result = operators[node.op](_left, _right)
                    if result is None:
                        raise TypeError(f"Нельзя применить '{node.op}' к {type(_left).__name__} и {type(_right).__name__}")
                    return result
                except FsRaiseException:
                    raise  # Пробрасываем дальше
                except TypeError as e:
                    if str(e).startswith("Нельзя применить"):
                        raise
                    else:
                        raise TypeError(f"Нельзя применить '{node.op}' к {type(_left).__name__} и {type(_right).__name__}")
                except Exception as e:
                    raise FsRaiseException(str(e))
            else:
                raise ValueError(f"Неизвестный оператор: {node.op}")
        
        super().__init__(_eval)
        self.left = left
        self.op = op
        self.right = right
    
    @staticmethod
    def _raise_zero_division():
        """Бросает исключение деления на ноль"""
        raise FsRaiseException("ZeroDivisionError: division by zero")


class FsUnaryOp(FsBase):
    __match_args__ = ("op", "expr")
    
    def __init__(self, op, expr):
        def _eval(x, node):
            _expr = x.eval(node.expr)
            
            operators = {
                'NOT': lambda a: not bool(a),
                '-': lambda a: -a if isinstance(a, (int, float)) else None,
                '+': lambda a: +a if isinstance(a, (int, float)) else None,
            }
            
            if node.op in operators:
                try:
                    return operators[node.op](_expr)
                except TypeError:
                    raise TypeError(f"Нельзя применить '{node.op}' к {type(_expr).__name__}")
            else:
                raise ValueError(f"Неизвестный унарный оператор: {node.op}")
        
        super().__init__(_eval)
        self.op = op
        self.expr = expr


# ================ Присваивание и вывод ================

class FsAssign(FsBase):
    __match_args__ = ("name", "expr")
    
    def __init__(self, name, expr):
        def _eval(x, node):
            value = x.eval(node.expr)
            x.env[node.name] = value
            return value
        
        super().__init__(_eval)
        self.name = name
        self.expr = expr


class FsPrint(FsBase):
    __match_args__ = ("expr",)
    
    def __init__(self, expr):
        def _eval(x, node):
            value = x.eval(node.expr)
            print(value)
            return value
        
        super().__init__(_eval)
        self.expr = expr


# ================ Структуры управления ================

class FsProgram(FsBase):
    __match_args__ = ("statements",)
    
    def __init__(self, statements):
        def _eval(x, node):
            result = None
            for stmt in node.statements:
                result = x.eval(stmt)
            return result
        
        super().__init__(_eval)
        self.statements = statements


class FsWhile(FsBase):
    __match_args__ = ("condition", "body")
    
    def __init__(self, condition, body):
        def _eval(x, node):
            result = None
            while x.eval(node.condition):
                result = x.eval(node.body)
            return result
        
        super().__init__(_eval)
        self.condition = condition
        self.body = body


class FsIf(FsBase):
    __match_args__ = ("condition", "then_branch", "else_branch")
    
    def __init__(self, condition, then_branch, else_branch=None):
        def _eval(x, node):
            if x.eval(node.condition):
                return x.eval(node.then_branch)
            elif node.else_branch:
                return x.eval(node.else_branch)
            return None
        
        super().__init__(_eval)
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch


# ================ Функции ================

class FsFunctionDef(FsBase):
    __match_args__ = ("name", "params", "body")
    
    def __init__(self, name, params, body):
        def _eval(x, node):
            # Регистрируем функцию
            x.functions[node.name] = {
                'params': node.params,
                'body': node.body,
                'closure_env': x.env  # Замыкание
            }
            return None
        
        super().__init__(_eval)
        self.name = name
        self.params = params
        self.body = body


class FsFunctionCall(FsBase):
    __match_args__ = ("name", "args")
    
    def __init__(self, name, args):
        def _eval(x, node):
            # Проверяем встроенные функции
            if node.name in x.builtins:
                evaluated_args = [x.eval(arg) for arg in node.args]
                return x.builtins[node.name](evaluated_args)
            
            # Проверяем пользовательские функции
            if node.name not in x.functions:
                raise NameError(f"Функция '{node.name}' не определена")
            
            func = x.functions[node.name]
            
            # Проверка количества аргументов
            if len(node.args) != len(func['params']):
                raise TypeError(f"Функция '{node.name}' ожидает {len(func['params'])} аргументов, получено {len(node.args)}")
            
            # Сохраняем старую среду
            old_env = x.env
            
            # Создаём новую среду с замыканием
            x.env = {'__parent__': func['closure_env']}
            
            # Добавляем аргументы
            for param_name, arg_expr in zip(func['params'], node.args):
                x.env[param_name] = x.eval(arg_expr)
            
            # Выполняем тело функции
            result = None
            try:
                result = x.eval(func['body'])
            except FsReturnException as ret:
                result = ret.value
            finally:
                # Восстанавливаем среду
                x.env = old_env
            
            return result
        
        super().__init__(_eval)
        self.name = name
        self.args = args


class FsReturn(FsBase):
    __match_args__ = ("expr",)
    
    def __init__(self, expr):
        def _eval(x, node):
            value = x.eval(node.expr) if node.expr else None
            raise FsReturnException(value)
        
        super().__init__(_eval)
        self.expr = expr


class FsReturnException(Exception):
    def __init__(self, value):
        self.value = value


# ================ Массивы ================

class FsArrayLiteral(FsBase):
    __match_args__ = ("elements",)
    
    def __init__(self, elements):
        def _eval(x, node):
            return [x.eval(elem) for elem in node.elements]
        
        super().__init__(_eval)
        self.elements = elements


class FsArrayAccess(FsBase):
    __match_args__ = ("array_expr", "index_expr")
    
    def __init__(self, array_expr, index_expr):
        def _eval(x, node):
            array = x.eval(node.array_expr)
            index = x.eval(node.index_expr)
            
            # Если это словарь (объект), используем доступ по ключу
            if isinstance(array, dict):
                if index not in array:
                    raise KeyError(f"Ключ '{index}' не найден в объекте")
                return array[index]
            
            # Иначе работаем как с массивом
            elif isinstance(array, list):
                if not isinstance(index, int):
                    raise TypeError(f"Индекс должен быть целым числом, получен {type(index).__name__}")
                
                try:
                    return array[index]
                except IndexError:
                    raise IndexError(f"Индекс {index} выходит за границы массива (длина: {len(array)})")
            
            else:
                raise TypeError(f"Ожидался массив или объект, получен {type(array).__name__}")
        
        super().__init__(_eval)
        self.array_expr = array_expr
        self.index_expr = index_expr


class FsArrayAssign(FsBase):
    __match_args__ = ("array_expr", "index_expr", "value_expr")
    
    def __init__(self, array_expr, index_expr, value_expr):
        def _eval(x, node):
            array = x.eval(node.array_expr)
            index = x.eval(node.index_expr)
            value = x.eval(node.value_expr)
            
            # Если это словарь (объект)
            if isinstance(array, dict):
                array[index] = value
                return value
            
            # Иначе работаем как с массивом
            elif isinstance(array, list):
                if not isinstance(index, int):
                    raise TypeError(f"Индекс должен быть целым числом, получен {type(index).__name__}")
                
                try:
                    array[index] = value
                    return value
                except IndexError:
                    raise IndexError(f"Индекс {index} выходит за границы массива (длина: {len(array)})")
            
            else:
                raise TypeError(f"Ожидался массив или объект, получен {type(array).__name__}")
        
        super().__init__(_eval)
        self.array_expr = array_expr
        self.index_expr = index_expr
        self.value_expr = value_expr

class FsObjectLiteral(FsBase):
    __match_args__ = ("elements",)
    
    def __init__(self, elements):
        def _eval(x, node):
            # Создаём словарь Python
            result = {}
            for key, value_expr in node.elements.items():
                result[key] = x.eval(value_expr)
            return result
        
        super().__init__(_eval)
        self.elements = elements
        
class FsTryCatch(FsBase):
    __match_args__ = ("try_block", "catch_blocks", "finally_block")
    
    def __init__(self, try_block, catch_blocks, finally_block=None):
        def _eval(x, node):
            try:
                # Выполняем try блок
                result = x.eval(node.try_block)
                
                # Если есть finally, выполняем его
                if node.finally_block:
                    x.eval(node.finally_block)
                
                return result
                
            except FsRaiseException as e:
                error_msg = str(e.value)
                
                # Ищем подходящий catch блок
                for catch_block in node.catch_blocks:
                    error_type = catch_block.error_type
                    error_var = catch_block.error_var
                    
                    # Проверяем тип ошибки
                    if error_type is not None:
                        # Если указан конкретный тип, проверяем
                        if error_type in error_msg:
                            # Создаем переменную с ошибкой
                            if error_var:
                                x.env[error_var] = e.value
                            
                            # Выполняем catch блок
                            result = x.eval(catch_block.body)
                            
                            # Finally если есть
                            if node.finally_block:
                                x.eval(node.finally_block)
                            
                            return result
                    elif error_var is not None:
                        # Catch-all блок (без типа)
                        x.env[error_var] = e.value
                        result = x.eval(catch_block.body)
                        
                        if node.finally_block:
                            x.eval(node.finally_block)
                        return result
                
                # Не нашли подходящий catch - пробрасываем дальше
                if node.finally_block:
                    x.eval(node.finally_block)
                raise
                
            except Exception as e:
                # Ловим любые Python исключения
                for catch_block in node.catch_blocks:
                    if catch_block.error_var is not None and catch_block.error_type is None:
                        x.env[catch_block.error_var] = str(e)
                        result = x.eval(catch_block.body)
                        
                        if node.finally_block:
                            x.eval(node.finally_block)
                        return result
                
                if node.finally_block:
                    x.eval(node.finally_block)
                raise
        
        super().__init__(_eval)
        self.try_block = try_block
        self.catch_blocks = catch_blocks
        self.finally_block = finally_block

class FsCatchBlock(FsBase):
    __match_args__ = ("error_type", "error_var", "body")
    
    def __init__(self, error_type, error_var, body):
        super().__init__(_eval=lambda x, node: None)  # Не вызывается напрямую
        self.error_type = error_type  # Например: "FileNotFoundError"
        self.error_var = error_var    # Например: "err"
        self.body = body


class FsRaise(FsBase):
    __match_args__ = ("expr",)
    
    def __init__(self, expr=None):
        def _eval(x, node):
            if node.expr:
                value = x.eval(node.expr)
                raise FsRaiseException(value)
            else:
                # Повторно вызываем последнюю ошибку
                raise FsRaiseException(getattr(x, '_last_error', None))
        
        super().__init__(_eval)
        self.expr = expr


class FsRaiseException(Exception):
    def __init__(self, value):
        self.value = value
        super().__init__(str(value))

# ================ Импорт ================

class FsImport(FsBase):
    __match_args__ = ("filename",)
    
    def __init__(self, filename):
        def _eval(x, node):
            try:
                # Пробуем добавить расширение .fs если его нет
                if not node.filename.endswith('.fs'):
                    filename = node.filename + '.fs'
                else:
                    filename = node.filename
                
                with open(filename, 'r', encoding='utf-8') as f:
                    code = f.read()
                
                # Используем импортер для выполнения кода
                from importer import Importer
                importer = Importer(x)
                importer.import_code(code, filename)
                
            except FileNotFoundError:
                raise FileNotFoundError(f"Файл '{node.filename}' не найден")
        
        super().__init__(_eval)
        self.filename = filename


# ================ Утилиты для отображения AST ================

def print_ast(node, indent=0):
    spaces = ' ' * indent
    
    match node:
        case FsNumber(value):
            print(f"{spaces}Number({value})")
        case FsString(value):
            print(f"{spaces}String('{value}')")
        case FsBoolean(value):
            print(f"{spaces}Boolean({value})")
        case FsNil():
            print(f"{spaces}Nil")
        case FsVariable(name):
            print(f"{spaces}Variable({name})")
        case FsBinOp(left, op, right):
            print(f"{spaces}BinOp({op})")
            print_ast(left, indent + 2)
            print_ast(right, indent + 2)
        case FsUnaryOp(op, expr):
            print(f"{spaces}UnaryOp({op})")
            print_ast(expr, indent + 2)
        case FsAssign(name, expr):
            print(f"{spaces}Assign({name})")
            print_ast(expr, indent + 2)
        case FsPrint(expr):
            print(f"{spaces}Print")
            print_ast(expr, indent + 2)
        case FsProgram(statements):
            print(f"{spaces}Program")
            for stmt in statements:
                print_ast(stmt, indent + 2)
        case FsWhile(condition, body):
            print(f"{spaces}While")
            print_ast(condition, indent + 2)
            print(f"{spaces}  Body:")
            print_ast(body, indent + 4)
        case FsIf(condition, then_branch, else_branch):
            print(f"{spaces}If")
            print_ast(condition, indent + 2)
            print(f"{spaces}  Then:")
            print_ast(then_branch, indent + 4)
            if else_branch:
                print(f"{spaces}  Else:")
                print_ast(else_branch, indent + 4)
        case FsFunctionDef(name, params, body):
            print(f"{spaces}FunctionDef({name})")
            print(f"{spaces}  Params: {params}")
            print(f"{spaces}  Body:")
            print_ast(body, indent + 4)
        case FsFunctionCall(name, args):
            print(f"{spaces}FunctionCall({name})")
            for i, arg in enumerate(args):
                print(f"{spaces}  Arg[{i}]:")
                print_ast(arg, indent + 4)
        case FsReturn(expr):
            print(f"{spaces}Return")
            if expr:
                print_ast(expr, indent + 2)
        case FsArrayLiteral(elements):
            print(f"{spaces}ArrayLiteral[")
            for i, elem in enumerate(elements):
                print(f"{spaces}  [{i}]:")
                print_ast(elem, indent + 4)
            print(f"{spaces}]")
        case FsArrayAccess(array_expr, index_expr):
            print(f"{spaces}ArrayAccess")
            print(f"{spaces}  Array:")
            print_ast(array_expr, indent + 4)
            print(f"{spaces}  Index:")
            print_ast(index_expr, indent + 4)
        case FsArrayAssign(array_expr, index_expr, value_expr):
            print(f"{spaces}ArrayAssign")
            print(f"{spaces}  Array:")
            print_ast(array_expr, indent + 4)
            print(f"{spaces}  Index:")
            print_ast(index_expr, indent + 4)
            print(f"{spaces}  Value:")
            print_ast(value_expr, indent + 4)
        case FsImport(filename):
            print(f"{spaces}Import('{filename}')")
        case FsObjectLiteral(elements):
            print(f"{spaces}ObjectLiteral{{")
            for key, value in elements.items():
                print(f"{spaces}  {key}:")
                print_ast(value, indent + 4)
            print(f"{spaces}}}")
        case FsTryCatch(try_block, catch_blocks, finally_block):
            print(f"{spaces}TryCatch")
            print(f"{spaces}  Try:")
            print_ast(try_block, indent + 4)
            
            for i, catch in enumerate(catch_blocks):
                print(f"{spaces}  Catch[{i}]:")
                if catch.error_type:
                    print(f"{spaces}    Type: {catch.error_type}")
                if catch.error_var:
                    print(f"{spaces}    Var: {catch.error_var}")
                print_ast(catch.body, indent + 6)
            
            if finally_block:
                print(f"{spaces}  Finally:")
                print_ast(finally_block, indent + 4)
        
        case FsRaise(expr):
            print(f"{spaces}Raise")
            if expr:
                print_ast(expr, indent + 2)
        case _:
            print(f"{spaces}Неизвестный узел: {type(node).__name__}")