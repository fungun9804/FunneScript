"""
Система тематических ключевых слов для FunneScript
"""

# Стандартные наборы (темы)

KEYWORD_SETS = {
    # Русская тема (по умолчанию)
    'russian': {
        'PROGRAM_START': 'ФАННИ',
        'PROGRAM_END': 'КОНЕЦ',
        'PRINT': 'ВЫВЕДИ',
        'IF': 'ЕСЛИ',
        'THEN': 'ТО',
        'ELSE': 'ИНАЧЕ',
        'WHILE': 'ПОКА',
        'DO': 'ВЫПОЛНИ',
        'DEF': 'ОПРЕДЕЛИ',
        'RETURN': 'ВЕРНИ',
        'AND': 'И',
        'OR': 'ИЛИ',
        'NOT': 'НЕ',
        'IMPORT': 'ИМПОРТ',
        'TRUE': 'ИСТИНА',
        'FALSE': 'ЛОЖЬ',
        'NIL': 'НИЧТО',
        'TRY': 'ПОПЫТКА',
        'CATCH': 'ПОЙМАЙ',
        'RAISE': 'БРОСЬ',
        'FINALLY': 'ФИНАЛЬНО',
        # Добавляем для поддержки циклов for (если они есть в языке)
        'FOR': 'ДЛЯ',      # или 'ЦИКЛ'
        'TO': 'ДО',
        'IN': 'В',
    },
    
    # Английская тема
    'english': {
        'PROGRAM_START': 'FUNNE',
        'PROGRAM_END': 'END',
        'PRINT': 'PRINT',
        'IF': 'IF',
        'THEN': 'THEN',
        'ELSE': 'ELSE',
        'WHILE': 'WHILE',
        'DO': 'DO',
        'DEF': 'DEF',
        'RETURN': 'RETURN',
        'AND': 'AND',
        'OR': 'OR',
        'NOT': 'NOT',
        'IMPORT': 'IMPORT',
        'TRUE': 'TRUE',
        'FALSE': 'FALSE',
        'NIL': 'NIL',
        'TRY': 'TRY',
        'CATCH': 'CATCH',
        'RAISE': 'RAISE',
        'FINALLY': 'FINALLY',
        # Добавляем
        'FOR': 'FOR',
        'TO': 'TO',
        'IN': 'IN',
    },
    
    # Китайская тема (упрощенный китайский)
    'chinese_simple': {
        'PROGRAM_START': '开始',
        'PROGRAM_END': '结束',
        'PRINT': '打印',
        'IF': '如果',
        'THEN': '那么',
        'ELSE': '否则',
        'WHILE': '当',
        'DO': '做',
        'DEF': '定义',
        'RETURN': '返回',
        'AND': '且',
        'OR': '或',
        'NOT': '不',
        'IMPORT': '导入',
        'TRUE': '真',
        'FALSE': '假',
        'NIL': '无',
        'TRY': '尝试',
        'CATCH': '捕获',
        'RAISE': '抛出',
        'FINALLY': '最后',  # Исправлено: было 'ФИНАЛЬНО', стало '最后'
        'FOR': '对于',
        'TO': '到',
        'IN': '在',
    },
}

# Текущая активная тема
current_theme = 'russian'

def get_keywords(theme_name=None):
    """Возвращает ключевые слова для указанной темы"""
    theme = theme_name or current_theme
    if theme not in KEYWORD_SETS:
        theme = 'russian'  # fallback
    return KEYWORD_SETS[theme]

def set_theme(theme_name):
    """Устанавливает активную тему"""
    global current_theme
    if theme_name in KEYWORD_SETS:
        current_theme = theme_name
        return True
    return False

def add_custom_theme(name, keywords_dict):
    """Добавляет пользовательскую тему"""
    KEYWORD_SETS[name] = keywords_dict

def load_theme_from_file(filename):
    """Загружает тему из JSON файла"""
    import json
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            theme_data = json.load(f)
        
        theme_name = theme_data.get('name', 'custom')
        keywords = theme_data.get('keywords', {})
        
        add_custom_theme(theme_name, keywords)
        return theme_name
    except Exception as e:
        print(f"Ошибка загрузки темы: {e}")
        return None

def save_theme_to_file(theme_name, filename):
    """Сохраняет тему в JSON файл"""
    import json
    if theme_name not in KEYWORD_SETS:
        return False
    
    theme_data = {
        'name': theme_name,
        'keywords': KEYWORD_SETS[theme_name]
    }
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(theme_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"Ошибка сохранения темы: {e}")
        return False

def list_themes():
    """Возвращает список доступных тем"""
    return list(KEYWORD_SETS.keys())