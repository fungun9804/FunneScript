from past import print_ast
from lexer import lex
from parser import Parser
from interpreter import Interpreter
from repl import FunneREPL
from keywords import set_theme, load_theme_from_file, list_themes
import sys
import os

def run_file(filename, debug=False, theme='chinese_simple'):
    """Запускает программу из файла с указанной темой"""
    print(f"ЗАГРУЗКА {filename} (тема: {theme})")
    
    # Устанавливаем тему перед выполнением
    set_theme(theme)
    
    # Обновляем лексер для новой темы
    from lexer import set_lexer_theme
    set_lexer_theme(theme)
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            code = f.read()
        
        print(f"ЛЕКСИЧЕСКИЙ АНАЛИЗ")
        tokens = list(lex(code))
        print(f"Токенов найдено: {len(tokens)}")
        
        if debug:
            print("\nПервые 300 токенов:")
            for i, tok in enumerate(tokens[:300]):
                print(f"  {i:3}: {tok.type:10} = {repr(tok.value)} (строка {tok.line}, столбец {tok.column})")
        
        print(f"\nСИНТАКСИЧЕСКИЙ АНАЛИЗ")
        parser = Parser(tokens, theme_name=theme)  # Передаем тему в парсер
        ast = parser.parse()
        
        if debug:
            print(f"\nAST")
            print_ast(ast)
        
        print(f"\nВЫПОЛНЕНИЕ FUNNESCRIPT")
        interpreter = Interpreter(debug=debug)
        result = interpreter.run(ast)
        
        return result
        
    except FileNotFoundError:
        print(f"Файл '{filename}' не найден!")
        sys.exit(1)
    except SyntaxError as e:
        print(f"Синтаксическая ошибка: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Неожиданная ошибка: {type(e).__name__}: {e}")
        if debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)

def print_help():
    """Выводит справку по использованию"""
    print("""
FUNNESCRIPT

Использование:
  python main.py <команда> [аргументы]

Команды:
  run <файл.fs> [--theme <тема>]
  repl [--theme <тема>]
  debug <файл.fs> [--theme <тема>]
  themes
  help

Аргументы:
  --theme, -t <тема>
  --debug, -d

Доступные темы:
  russian       - русская (ФАННИ, ВЫВЕДИ, ЕСЛИ...)
  english       - английская (FUNNE, PRINT, IF...)
  chinese_simple - упрощенный китайский (开始, 打印, 如果...)

Примеры:
  python main.py run test.fs --theme chinese_simple
  python main.py repl -t english
  python main.py debug program.fs --theme russian -d
  python main.py themes
    """)

def parse_args(args):
    """Парсит аргументы командной строки"""
    parsed = {
        'command': None,
        'filename': None,
        'theme': 'chinese_simple',  # тема по умолчанию
        'debug': False
    }
    
    i = 1  # пропускаем имя скрипта
    
    while i < len(args):
        arg = args[i]
        
        if arg in ['run', 'repl', 'debug', 'themes', 'help']:
            parsed['command'] = arg
            
            # Если команда требует файл
            if arg in ['run', 'debug'] and i + 1 < len(args) and not args[i + 1].startswith('-'):
                i += 1
                parsed['filename'] = args[i]
        
        elif arg in ['--theme', '-t']:
            if i + 1 < len(args):
                i += 1
                parsed['theme'] = args[i]
            else:
                print(f"Ошибка: {arg} требует указать тему")
                sys.exit(1)
        
        elif arg in ['--debug', '-d']:
            parsed['debug'] = True
        
        elif arg.startswith('-'):
            print(f"анноун флаг: {arg}")
            print_help()
            sys.exit(1)
        
        i += 1
    
    return parsed

def show_themes():
    """Показывает доступные темы"""
    themes = list_themes()
    print(f"\nДоступные темы ({len(themes)}):")
    print("=" * 40)
    
    for theme in themes:
        from keywords import get_keywords
        keywords = get_keywords(theme)
        
        print(f"\n{theme.upper()}:")
        if theme == 'russian':
            print(f"  ФАННИ ВЫВЕДИ ЕСЛИ ТО ИНАЧЕ ПОКА ВЫПОЛНИ КОНЕЦ")
        elif theme == 'english':
            print(f"  FUNNE PRINT IF THEN ELSE WHILE DO END")
        elif theme == 'chinese_simple':
            print(f"  开始 打印 如果 那么 否则 当 做 结束")
        
        # Показываем несколько примеров
        print(f"  Пример: {keywords['PROGRAM_START']} ... {keywords['PRINT']} 'Привет' ... {keywords['PROGRAM_END']}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print_help()
        sys.exit(1)
    
    # Парсим аргументы
    args = parse_args(sys.argv)
    command = args['command']
    
    if command == 'run':
        if not args['filename']:
            print("Нет файла!")
            print("Использование: python main.py run <файл.fs> [--theme <тема>]")
            sys.exit(1)
        run_file(args['filename'], debug=args['debug'], theme=args['theme'])
    
    elif command == 'repl':
        print(f"Запуск REPL с темой: {args['theme']}")
        # Устанавливаем тему для REPL
        set_theme(args['theme'])
        from lexer import set_lexer_theme
        set_lexer_theme(args['theme'])
        
        repl = FunneREPL(debug=args['debug'])
        repl.run()
    
    elif command == 'debug':
        if not args['filename']:
            print("Нет файла!")
            print("Использование: python main.py debug <файл.fs> [--theme <тема>]")
            sys.exit(1)
        run_file(args['filename'], debug=True, theme=args['theme'])
    
    elif command == 'themes':
        show_themes()
    
    elif command == 'help':
        print_help()
    
    else:
        print(f"Ай донт ноу ват из зис!: {command}")
        print_help()
        sys.exit(1)