import math
import random
import time
from exstlib import register_extended_stdlib

class Interpreter:
    def __init__(self, debug=False):
        # Основные структуры данных
        self.env = {
            '__parent__': None,
            'PI': math.pi,          # Было 'ПИ'
            'E': math.e,            # Было 'Е'
            'TRUE': True,           # Было 'ИСТИНА'
            'FALSE': False,         # Было 'ЛОЖЬ'
            'NULL': None,           # Было 'НЕТ'
        }
        self.functions = {}
        self.call_stack = []
        self.debug = debug
        self.step_count = 0
        self.imports = set()  # Для предотвращения циклических импортов
        
        # Встроенные функции
        self.builtins = self._init_builtins()
        
        register_extended_stdlib(self)
    
    def _init_builtins(self):
        return {
            # Математические функции
            'square': lambda args: args[0] ** 2,
            'sqrt': lambda args: math.sqrt(args[0]),
            'abs': lambda args: abs(args[0]),
            'round': lambda args: round(args[0]) if len(args) == 1 else round(args[0], int(args[1])),
            'random': lambda args: random.random() if len(args) == 0 else random.randint(int(args[0]), int(args[1])),
            
            # Строковые функции
            'len': lambda args: len(args[0]),
            'type': lambda args: type(args[0]).__name__,
            'num': lambda args: float(args[0]) if isinstance(args[0], str) else args[0],
            'str': lambda args: str(args[0]),
            'upper': lambda args: args[0].upper() if isinstance(args[0], str) else None,
            'lower': lambda args: args[0].lower() if isinstance(args[0], str) else None,
            'split': lambda args: args[0].split(args[1]) if len(args) == 2 and isinstance(args[0], str) else None,
            'join': lambda args: args[1].join(map(str, args[0])) if len(args) == 2 and isinstance(args[0], list) else None,
            'substring': lambda args: args[0][int(args[1]):int(args[2])] if len(args) == 3 and isinstance(args[0], str) else None,
            'replace': lambda args: args[0].replace(args[1], args[2]) if len(args) == 3 and isinstance(args[0], str) else None,
            
            # Массивные функции
            'sum': lambda args: sum(args) if all(isinstance(x, (int, float)) for x in args) else None,
            'range': lambda args: list(range(int(args[0]), int(args[1]))) if len(args) == 2 else list(range(int(args[0]))) if len(args) == 1 else None,
            'len_arr': lambda args: len(args[0]) if isinstance(args[0], list) else None,
            'append': lambda args: (args[0].append(args[1]), args[0])[1] if len(args) == 2 and isinstance(args[0], list) else None,
            'pop': lambda args: args[0].pop(int(args[1])) if len(args) == 2 and isinstance(args[0], list) else None,
            'find': lambda args: args[0].index(args[1]) if len(args) == 2 and isinstance(args[0], list) else -1,
            'sort': lambda args: sorted(args[0]) if len(args) == 1 and isinstance(args[0], list) else None,
            'reverse': lambda args: list(reversed(args[0])) if len(args) == 1 and isinstance(args[0], list) else None,
            
            # Ввод-вывод
            'input': lambda args: input(args[0] if len(args) > 0 else ''),
            'input_num': lambda args: float(input(args[0] if len(args) > 0 else '')),
            
            # Системные
            'clear': lambda args: print('\n' * 100) if not args else None,
            'sleep': lambda args: time.sleep(args[0]) if len(args) == 1 else None,
        }
        
    def eval(self, node):
        """Выполняет узел AST"""
        self.step_count += 1
        
        if self.debug:
            print(f"[Шаг {self.step_count}] Выполняю: {type(node).__name__}")
            if hasattr(node, '__match_args__'):
                for attr in node.__match_args__:
                    value = getattr(node, attr, None)
                    print(f"  {attr}: {value}")
        
        if node is None:
            return None
            
        if hasattr(node, '_eval'):
            return node._eval(self, node)
        else:
            raise TypeError(f"Неизвестный тип узла: {type(node).__name__}")
    
    def run(self, program_node):
        """Запускает выполнение программы"""
        try:
            print(f"\nЗАПУСКАЕМ FUNNESCRIPT...")
            result = self.eval(program_node)
            
            print(f"\n FUNNESCRIPT выполнен успешно!")
            print(f"   Шагов выполнено: {self.step_count}")
            print(f"   Пельменных определено: {len(self.env) - 4}")  # минус встроенные
            
            # Выводим только пользовательские переменные
            user_vars = {k: v for k, v in self.env.items() 
                        if k not in ['ПИ', 'Е', 'ИСТИНА', 'ЛОЖЬ', 'НЕТ', '__parent__']}
            if user_vars:
                print(f"Пельменные:")
                for name, value in user_vars.items():
                    print(f"   {name} = {repr(value)}")
            
            if self.functions:
                print(f"Определённые функции: {list(self.functions.keys())}")
            
            return result
            
        except Exception as e:
            print(f"\nОшибка в FUNNESCRIPT:")
            print(f"   Тип: {type(e).__name__}")
            print(f"   Сообщение: {e}")
            
            if self.call_stack:
                print(f"   Стек вызовов:")
                for i, func_name in enumerate(reversed(self.call_stack[-5:])):  # Последние 5 вызовов
                    print(f"   {' ' * i}↳ {func_name}")
            
            if self.debug:
                import traceback
                traceback.print_exc()
            
            raise
    
    def get_env_chain(self):
        """Возвращает цепочку областей видимости"""
        envs = []
        current = self.env
        while current:
            envs.append(current)
            current = current.get('__parent__', None)
        return envs