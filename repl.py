from lexer import lex
from parser import Parser
from interpreter import Interpreter

class FunneREPL:
    def __init__(self, debug=False):
        self.interpreter = Interpreter(debug=debug)
        self.multiline_mode = False
        self.buffer = []
    
    def run(self):
        print("=" * 50)
        print("ДОБРО ПОЖАЛОВАТЬ В FUNNESCRIPT REPL!")
        print("=" * 50)
        print("Команды:")
        print("  .помощь  - показать справку")
        print("  .среда   - показать переменные")
        print("  .функции - показать функции")
        print("  .очистить - очистить экран")
        print("  .выход   - выйти из REPL")
        print("=" * 50)
        
        while True:
            try:
                if not self.multiline_mode:
                    prompt = ">>> "
                else:
                    prompt = "... "
                
                line = input(prompt).strip()
                
                # Обработка специальных команд
                if line.startswith('.'):
                    self._handle_command(line[1:])
                    continue
                
                # Многострочный режим
                if line.endswith('\\'):
                    self.multiline_mode = True
                    self.buffer.append(line[:-1])
                    continue
                
                if self.multiline_mode:
                    self.buffer.append(line)
                    code = '\n'.join(self.buffer)
                    
                    # Проверяем, завершена ли конструкция
                    if not self._is_complete(code):
                        continue
                    
                    self.multiline_mode = False
                    self.buffer = []
                else:
                    code = line
                
                # Добавляем FUNNE если его нет
                from keywords import get_keywords
                keywords = get_keywords()
                program_start = keywords['PROGRAM_START']

                # Добавляем PROGRAM_START если его нет
                if not code.strip().upper().startswith(program_start.upper()):
                    code = f"{program_start}\n{code}"
                
                # Выполняем код
                try:
                    tokens = list(lex(code))
                    parser = Parser(tokens)
                    ast = parser.parse()
                    result = self.interpreter.eval(ast)
                    
                    if result is not None:
                        print(f"↳ {repr(result)}")
                        
                except SyntaxError as e:
                    print(f"Синтаксическая ошибка: {e}")
                except Exception as e:
                    print(f"Ошибка выполнения: {type(e).__name__}: {e}")
                
            except KeyboardInterrupt:
                print("\nПрервано пользователем")
                self.multiline_mode = False
                self.buffer = []
            except EOFError:
                print("\nГудбай, АМЕРИКА ОООООООООООО!")
                break
    
    def _handle_command(self, command):
        """Обрабатывает специальные команды REPL"""
        # Сохраняем оригинальную команду для разбора аргументов
        original_command = command
        command = command.lower().strip()
        
        if command == 'помощь' or command == 'help':
            print("\nСправка по командам REPL:")
            print("  .помощь    - эта справка")
            print("  .среда     - показать все переменные")
            print("  .функции   - показать все функции")
            print("  .очистить  - очистить экран")
            print("  .выход     - выйти из REPL")
            print("  .история   - показать историю команд")
            print("  .отладка   - переключить режим отладки")
            print("  .тема      - управление темами ключевых слов")
            print("  .загрузить_тему <файл> - загрузить тему из JSON файла")
        
        elif command == 'среда' or command == 'env':
            print("\nТекущая среда:")
            for name, value in self.interpreter.env.items():
                if name != '__parent__':
                    print(f"  {name} = {repr(value)}")
        
        elif command == 'функции' or command == 'funcs':
            print("\nОпределённые функции:")
            for name, func in self.interpreter.functions.items():
                print(f"  {name}({', '.join(func['params'])})")
        
        elif command == 'очистить' or command == 'clear':
            print("\n" * 100)
        
        elif command == 'выход' or command == 'exit' or command == 'quit':
            raise EOFError
        
        elif command == 'отладка' or command == 'debug':
            self.interpreter.debug = not self.interpreter.debug
            print(f"Режим отладки: {'ВКЛ' if self.interpreter.debug else 'ВЫКЛ'}")

        elif command.startswith('тема') or command.startswith('theme'):
            # Разбиваем команду на части для получения аргументов
            parts = original_command.split()
            if len(parts) > 1:
                theme_name = parts[1]
                from keywords import set_theme, list_themes
                from lexer import set_lexer_theme
                
                if theme_name in list_themes():
                    set_theme(theme_name)
                    set_lexer_theme(theme_name)
                    print(f"Тема изменена на '{theme_name}'")
                else:
                    print(f"Тема '{theme_name}' не найдена. Доступные темы: {', '.join(list_themes())}")
            else:
                from keywords import current_theme, list_themes
                print(f"Текущая тема: {current_theme}")
                print(f"Доступные темы: {', '.join(list_themes())}")

        elif command.startswith('загрузить_тему') or command.startswith('load_theme'):
            parts = original_command.split()
            if len(parts) > 1:
                filename = parts[1]
                from keywords import load_theme_from_file
                theme_name = load_theme_from_file(filename)
                if theme_name:
                    print(f"Тема '{theme_name}' загружена из '{filename}'")
                    # Автоматически переключаемся на неё
                    self._handle_command(f"тема {theme_name}")
                else:
                    print(f"Не удалось загрузить тему из '{filename}'")
            else:
                print("Использование: .загрузить_тему <имя_файла.json>")
        
        elif command == 'список_тем' or command == 'list_themes':
            from keywords import list_themes
            themes = list_themes()
            print(f"\nДоступные темы ({len(themes)}):")
            for theme in themes:
                print(f"  - {theme}")
        
        elif command == 'сохранить_тему' or command == 'save_theme':
            parts = original_command.split()
            if len(parts) >= 3:
                theme_name = parts[1]
                filename = parts[2]
                from keywords import save_theme_to_file
                if save_theme_to_file(theme_name, filename):
                    print(f"Тема '{theme_name}' сохранена в '{filename}'")
                else:
                    print(f"Не удалось сохранить тему '{theme_name}'")
            else:
                print("Использование: .сохранить_тему <имя_темы> <имя_файла.json>")
        
        else:
            print(f"Неизвестная команда: {command}")
            print("Введите .помощь для списка команд")
    
    def _is_complete(self, code):
        """Проверяет, является ли код синтаксически полным"""
        try:
            # Получаем правильное ключевое слово окончания
            from keywords import get_keywords
            keywords = get_keywords()
            program_end = keywords['PROGRAM_END']
            
            tokens = list(lex(code + f"\n{program_end}"))  # Используем правильное слово!
            parser = Parser(tokens)
            # Пробуем распарсить
            parser.parse()
            return True
        except SyntaxError:
            return False