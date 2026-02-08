import re
from collections import namedtuple
from keywords import get_keywords, current_theme

Token = namedtuple('Token', ['type', 'value', 'line', 'column'])

def get_current_keywords():
    theme_dict = get_keywords()
    reverse_map = {}
    for token_type, keyword in theme_dict.items():
        reverse_map[keyword.upper()] = token_type
    return reverse_map

KEYWORD_MAP = get_current_keywords()

# Используем \w который включает Unicode буквы в режиме re.UNICODE
# \w соответствует [a-zA-Z0-9_] для ASCII, но для Unicode включает буквы других языков
TOKEN_SPECIFICATION = [
    ('NUMBER', r'\d+(\.\d+)?([eE][+-]?\d+)?'),
    ('STRING', r'"[^"]*"'),
    # Используем \w для поддержки Unicode букв
    ('ID', r'[\w\u4e00-\u9fff][\w\u4e00-\u9fff0-9]*'),
    ('OP', r'[:]=|==|!=|<=|>=|[+\-*/=<>%^]'),
    ('LPAREN', r'\('),
    ('RPAREN', r'\)'),
    ('LBRACKET', r'\['),
    ('RBRACKET', r'\]'),
    ('LBRACE', r'\{'),
    ('RBRACE', r'\}'),
    ('COMMA', r','),
    ('COLON', r':'),
    ('SKIP', r'[ \t]+'),
    ('NEWLINE', r'\n'),
    ('COMMENT', r'#.*'),
    ('MISMATCH', r'.'),
]

def lex(code, theme_name=None):
    global KEYWORD_MAP
    
    if theme_name:
        theme_dict = get_keywords(theme_name)
        KEYWORD_MAP = {}
        for token_type, keyword in theme_dict.items():
            KEYWORD_MAP[keyword.upper()] = token_type
    
    tok_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPECIFICATION)
    
    line_num = 1
    line_start = 0
    
    # Важно: добавляем re.UNICODE флаг
    for match in re.finditer(tok_regex, code, re.UNICODE):
        kind = match.lastgroup
        value = match.group()
        column = match.start() - line_start + 1

        match kind:
            case 'NUMBER':
                if '.' in value or 'e' in value or 'E' in value:
                    yield Token(kind, float(value), line_num, column)
                else:
                    yield Token(kind, int(value), line_num, column)
                    
            case 'STRING':
                yield Token(kind, value[1:-1], line_num, column)
                
            case 'ID':
                upper_val = value.upper()
                if upper_val in KEYWORD_MAP:
                    yield Token(KEYWORD_MAP[upper_val], value, line_num, column)
                else:
                    yield Token('ID', value, line_num, column)
                    
            case 'NEWLINE':
                line_num += 1
                line_start = match.end()
                continue
                
            case 'SKIP' | 'COMMENT':
                continue
                
            case 'LPAREN' | 'RPAREN' | 'LBRACKET' | 'RBRACKET' | 'LBRACE' | 'RBRACE' | 'COMMA' | 'COLON' | 'OP':
                yield Token(kind, value, line_num, column)
                
            case 'MISMATCH':
                line = code.split('\n')[line_num - 1]
                caret = ' ' * (column - 1) + '^'
                raise SyntaxError(f'Неизвестный символ: {value!r}\nСтрока {line_num}:\n{line}\n{caret}')

def set_lexer_theme(theme_name):
    global KEYWORD_MAP
    theme_dict = get_keywords(theme_name)
    KEYWORD_MAP = {}
    for token_type, keyword in theme_dict.items():
        KEYWORD_MAP[keyword.upper()] = token_type