from past import (
    FsAssign, FsBinOp, FsUnaryOp, FsPrint, FsNumber, FsString, FsBoolean, FsNil,
    FsProgram, FsVariable, FsWhile, FsIf, FsReturn, FsFunctionCall, FsFunctionDef,
    FsArrayLiteral, FsArrayAccess, FsArrayAssign, FsImport, FsObjectLiteral,
    FsTryCatch, FsCatchBlock, FsRaise
)
from keywords import get_keywords, current_theme  # Импортируем систему тем


class Parser:
    def __init__(self, tokens, theme_name=None):
        self.tokens = list(tokens)
        self.pos = 0
        self.debug = False
        
        # Получаем ключевые слова для текущей темы
        self.theme_keywords = get_keywords(theme_name or current_theme)
        
        # Создаем обратное отображение для быстрой проверки
        self.keyword_to_type = {}
        for token_type, keyword in self.theme_keywords.items():
            self.keyword_to_type[keyword.upper()] = token_type
    
    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def advance(self):
        self.pos += 1

    def expect(self, token_type, value=None):
        tok = self.peek()
        if not tok:
            raise SyntaxError(f'Ожидался {token_type}, но достигнут конец файла')
        
        if value is None:
            if tok.type == token_type:
                self.advance()
                return tok
        else:
            if tok.type == token_type and tok.value == value:
                self.advance()
                return tok
        
        raise SyntaxError(f'Ожидался {token_type}{f"={value}" if value else ""}, получен {tok.type}="{tok.value}" (строка {tok.line}, столбец {tok.column})')
    
    def is_keyword(self, token, keyword_type):
        """Проверяет, является ли токен ключевым словом указанного типа"""
        if not token:
            return False
        
        # Сначала проверяем прямое совпадение типа
        if token.type == keyword_type:
            return True
        
        # Затем проверяем через словарь тем
        return (token.type == 'ID' and 
                token.value.upper() in self.keyword_to_type and
                self.keyword_to_type[token.value.upper()] == keyword_type)
    
    def expect_keyword(self, keyword_type):
        """Ожидает ключевое слово указанного типа"""
        token = self.peek()
        if not token:
            raise SyntaxError(f'Ожидалось ключевое слово {keyword_type}, но достигнут конец файла')
        
        # Получаем ожидаемое слово из темы
        expected_word = self.theme_keywords.get(keyword_type, keyword_type)
        
        # Проверяем два варианта:
        # 1. Токен уже имеет нужный тип (обработанный лексером)
        # 2. Токен - ID, и его значение совпадает с ключевым словом из темы
        if (token.type == keyword_type or 
            (token.type == 'ID' and token.value.upper() == expected_word.upper())):
            self.advance()
            return token
        
        raise SyntaxError(f'Ожидалось ключевое слово "{expected_word}" ({keyword_type}), получен {token.type}="{token.value}"')

    def parse(self):
        # Проверяем начало программы с учетом темы
        program_start = self.theme_keywords['PROGRAM_START']
        
        if not (self.peek() and 
               (self.peek().type == 'PROGRAM_START' or 
                (self.peek().type == 'ID' and self.peek().value.upper() == program_start.upper()))):
            raise SyntaxError(f'Код пиши, да Фанька почитай!! (добавь в начало {program_start})')
        self.advance()

        statements = []
        while self.peek():
            # Проверяем, не является ли следующий токен концом программы
            if self.is_keyword(self.peek(), 'PROGRAM_END'):
                break
            stmt = self.statement()
            if stmt:
                statements.append(stmt)
        
        # Проверяем конец программы
        if self.peek() and self.is_keyword(self.peek(), 'PROGRAM_END'):
            self.advance()  # Пропускаем PROGRAM_END
        else:
            # Если PROGRAM_END не найден, проверяем что файл действительно закончился
            if self.peek():
                tok = self.peek()
                raise SyntaxError(f'Ожидалось {self.theme_keywords["PROGRAM_END"]}, получен {tok.type}="{tok.value}" (строка {tok.line}, столбец {tok.column})')
            else:
                # Файл закончился без PROGRAM_END - это допустимо для простых скриптов
                print(f"Предупреждение: Программа не завершена ключевым словом '{self.theme_keywords['PROGRAM_END']}'")
        
        return FsProgram(statements)

    def statement(self):
        tok = self.peek()
        if not tok:
            return None
        
        # Если следующий токен - конец программы, возвращаем None
        if self.is_keyword(tok, 'PROGRAM_END'):
            return None
        
        # Проверяем ключевые слова через систему тем
        if self.is_keyword(tok, 'IF'):
            return self.if_statement()
        elif self.is_keyword(tok, 'WHILE'):
            return self.while_statement()
        elif self.is_keyword(tok, 'PRINT'):
            return self.print_statement()
        elif self.is_keyword(tok, 'DEF'):
            return self.function_def()
        elif self.is_keyword(tok, 'RETURN'):
            return self.return_statement()
        elif self.is_keyword(tok, 'IMPORT'):
            return self.import_statement()
        elif self.is_keyword(tok, 'TRY'):
            return self.try_catch_statement()
        elif self.is_keyword(tok, 'RAISE'):
            return self.raise_statement()
        elif self.is_keyword(tok, 'PROGRAM_START'):
            self.advance()
            return self.statement()
        
        # Пробуем распарсить как присваивание
        saved_pos = self.pos
        
        try:
            # Пробуем распарсить левую часть как выражение
            left_expr = self.expr()
            
            # Проверяем, есть ли оператор присваивания
            if self.peek() and self.peek().type == 'OP' and self.peek().value == ':=':
                self.advance()
                value_expr = self.expr()
                
                # Проверяем, является ли левая часть доступом к массиву/объекту
                if isinstance(left_expr, FsArrayAccess):
                    return FsArrayAssign(left_expr.array_expr, left_expr.index_expr, value_expr)
                elif isinstance(left_expr, FsVariable):
                    # Это обычное присваивание переменной
                    return FsAssign(left_expr.name, value_expr)
                else:
                    raise SyntaxError("Невозможно присвоить значение этому выражению")
            
            # Если не присваивание, возвращаем просто выражение
            return left_expr
            
        except SyntaxError as e:
            # Откатываемся и пробуем другие варианты
            self.pos = saved_pos
        
        # Если ни одно из вышеперечисленных, парсим как выражение
        return self.expr()

    def try_catch_statement(self):
        """Парсит конструкцию TRY...CATCH...FINALLY"""
        self.expect_keyword('TRY')
        
        # Парсим try блок
        try_statements = []
        while self.peek() and not (self.is_keyword(self.peek(), 'CATCH') or 
                                  self.is_keyword(self.peek(), 'FINALLY') or 
                                  self.is_keyword(self.peek(), 'PROGRAM_END')):
            stmt = self.statement()
            if stmt:
                try_statements.append(stmt)
        
        try_block = FsProgram(try_statements)
        catch_blocks = []
        
        # Парсим catch блоки
        while self.peek() and self.is_keyword(self.peek(), 'CATCH'):
            self.expect_keyword('CATCH')
            
            error_type = None
            error_var = None
            
            # Вариант 1: CATCH ErrorType AS var (например: CATCH ZeroDivisionError AS err)
            if self.peek() and self.peek().type == 'ID':
                potential_error_type = self.peek().value
                
                # Проверяем следующий токен
                next_pos = self.pos + 1
                if (next_pos < len(self.tokens) and 
                    self.tokens[next_pos].type == 'ID' and 
                    self.tokens[next_pos].value.upper() == 'AS'):
                    # Это ErrorType AS var
                    error_type = self.expect('ID').value  # Съедаем ErrorType
                    self.advance()  # Съедаем AS
                    if self.peek() and self.peek().type == 'ID':
                        error_var = self.expect('ID').value
                else:
                    # Вариант 2: CATCH AS var (catch-all)
                    if potential_error_type.upper() == 'AS':
                        self.advance()  # Съедаем AS
                        if self.peek() and self.peek().type == 'ID':
                            error_var = self.expect('ID').value
                    else:
                        # Вариант 3: CATCH var (упрощенный catch-all)
                        error_var = self.expect('ID').value
            
            # Тело catch блока
            catch_statements = []
            while self.peek() and not (self.is_keyword(self.peek(), 'CATCH') or 
                                      self.is_keyword(self.peek(), 'FINALLY') or 
                                      self.is_keyword(self.peek(), 'PROGRAM_END')):
                stmt = self.statement()
                if stmt:
                    catch_statements.append(stmt)
            
            catch_body = FsProgram(catch_statements)
            catch_blocks.append(FsCatchBlock(error_type, error_var, catch_body))
        
        # Парсим FINALLY если есть
        finally_block = None
        if self.peek() and self.is_keyword(self.peek(), 'FINALLY'):
            self.expect_keyword('FINALLY')
            
            finally_statements = []
            while self.peek() and not self.is_keyword(self.peek(), 'PROGRAM_END'):
                stmt = self.statement()
                if stmt:
                    finally_statements.append(stmt)
            
            finally_block = FsProgram(finally_statements)
        
        # Ожидаем END для try/catch
        self.expect_keyword('PROGRAM_END')
        
        return FsTryCatch(try_block, catch_blocks, finally_block)

    def raise_statement(self):
        self.expect_keyword('RAISE')
        
        if self.peek() and not (self.is_keyword(self.peek(), 'PROGRAM_END') or 
                               self.is_keyword(self.peek(), 'ELSE') or 
                               self.is_keyword(self.peek(), 'THEN') or 
                               self.is_keyword(self.peek(), 'DO')):
            expr = self.expr()
            return FsRaise(expr)
        return FsRaise(None)

    def function_def(self):
        self.expect_keyword('DEF')
        name = self.expect('ID').value
        self.expect('LPAREN')
        
        params = []
        if self.peek() and self.peek().type != 'RPAREN':
            params.append(self.expect('ID').value)
            while self.peek() and self.peek().type == 'COMMA':
                self.advance()
                params.append(self.expect('ID').value)
        
        self.expect('RPAREN')
        
        body_statements = []
        while self.peek() and not self.is_keyword(self.peek(), 'PROGRAM_END'):
            stmt = self.statement()
            if stmt:
                body_statements.append(stmt)
        
        self.expect_keyword('PROGRAM_END')
        
        return FsFunctionDef(name, params, FsProgram(body_statements))

    def while_statement(self):
        self.expect_keyword('WHILE')
        condition = self.condition()
        self.expect_keyword('DO')
        
        body_statements = []
        while self.peek() and not self.is_keyword(self.peek(), 'PROGRAM_END'):
            stmt = self.statement()
            if stmt:
                body_statements.append(stmt)
        
        self.expect_keyword('PROGRAM_END')
        
        body_program = FsProgram(body_statements)
        return FsWhile(condition, body_program)

    def if_statement(self):
        self.expect_keyword('IF')
        condition = self.condition()
        self.expect_keyword('THEN')
        
        then_statements = []
        while self.peek() and not (self.is_keyword(self.peek(), 'ELSE') or 
                                  self.is_keyword(self.peek(), 'PROGRAM_END')):
            stmt = self.statement()
            if stmt:
                then_statements.append(stmt)
        
        then_branch = FsProgram(then_statements)
        else_branch = None
        
        if self.peek() and self.is_keyword(self.peek(), 'ELSE'):
            self.expect_keyword('ELSE')
            
            else_statements = []
            while self.peek() and not self.is_keyword(self.peek(), 'PROGRAM_END'):
                stmt = self.statement()
                if stmt:
                    else_statements.append(stmt)
            
            else_branch = FsProgram(else_statements)
        
        self.expect_keyword('PROGRAM_END')
        return FsIf(condition, then_branch, else_branch)

    def return_statement(self):
        self.expect_keyword('RETURN')
        if self.peek() and not (self.is_keyword(self.peek(), 'PROGRAM_END') or 
                               self.is_keyword(self.peek(), 'ELSE') or 
                               self.is_keyword(self.peek(), 'THEN') or 
                               self.is_keyword(self.peek(), 'DO')):
            expr = self.expr()
            return FsReturn(expr)
        return FsReturn(None)

    def print_statement(self):
        """Парсит команду вывода"""
        self.expect_keyword('PRINT')
        expr = self.expr()
        return FsPrint(expr)
    
    def import_statement(self):
        """Парсит команду импорта"""
        self.expect_keyword('IMPORT')
        filename = self.expect('STRING').value
        return FsImport(filename)

    def condition(self):
        left = self.condition_term()
        
        while self.peek() and self.peek().type == 'OR':
            self.advance()
            right = self.condition_term()
            left = FsBinOp(left, 'OR', right)
        
        return left

    def condition_term(self):
        left = self.condition_factor()
        
        while self.peek() and self.peek().type == 'AND':
            self.advance()
            right = self.condition_factor()
            left = FsBinOp(left, 'AND', right)
        
        return left

    def condition_factor(self):
        if self.peek() and self.peek().type == 'NOT':
            self.advance()
            expr = self.condition_factor()
            return FsUnaryOp('NOT', expr)
        
        if self.peek() and self.peek().type == 'LPAREN':
            self.advance()
            expr = self.condition()
            self.expect('RPAREN')
            return expr
        
        # Если не унарный NOT и не скобки, парсим как выражение сравнения
        left = self.expr()
        tok = self.peek()
        
        if tok and tok.type == 'OP' and tok.value in ('==', '!=', '<', '<=', '>', '>='):
            self.advance()
            right = self.expr()
            return FsBinOp(left, tok.value, right)
        
        # Если нет оператора сравнения, возвращаем просто выражение
        return left

    def expr(self):
        return self._term_tail(self.term())

    def _term_tail(self, left):
        tok = self.peek()
        if tok and tok.type == 'OP' and tok.value in ('+', '-'):
            self.advance()
            right = self.term()
            return self._term_tail(FsBinOp(left, tok.value, right))
        return left

    def term(self):
        return self._factor_tail(self.factor())

    def _factor_tail(self, left):
        tok = self.peek()
        if tok and tok.type == 'OP' and tok.value in ('*', '/', '%'):
            self.advance()
            right = self.factor()
            return self._factor_tail(FsBinOp(left, tok.value, right))
        return left

    def factor(self):
        tok = self.peek()
        if not tok:
            raise SyntaxError('Неожиданный конец ввода')
        
        # Обработка унарных операторов
        if tok.type == 'OP' and tok.value in ('+', '-'):
            self.advance()
            expr = self.factor()
            return FsUnaryOp(tok.value, expr)
        
        # Литералы
        if tok.type == 'NUMBER':
            self.advance()
            return FsNumber(tok.value)
        elif tok.type == 'STRING':
            self.advance()
            return FsString(tok.value)
        elif tok.type == 'TRUE':
            self.advance()
            return FsBoolean(True)
        elif tok.type == 'FALSE':
            self.advance()
            return FsBoolean(False)
        elif tok.type == 'NIL':
            self.advance()
            return FsNil()
        
        # Объектный литерал
        elif tok.type == 'LBRACE':
            return self.object_literal()
        
        # Идентификаторы и вызовы функций
        elif tok.type == 'ID':
            name = tok.value
            self.advance()
            
            # Проверяем, является ли это доступом к массиву
            if self.peek() and self.peek().type == 'LBRACKET':
                self.advance()  # Пропускаем '['
                index_expr = self.expr()
                self.expect('RBRACKET')
                
                # Проверяем, не идет ли дальше еще один доступ к массиву (многомерный)
                array_expr = FsArrayAccess(FsVariable(name), index_expr)
                while self.peek() and self.peek().type == 'LBRACKET':
                    self.advance()
                    index_expr = self.expr()
                    self.expect('RBRACKET')
                    array_expr = FsArrayAccess(array_expr, index_expr)
                
                return array_expr
            
            # Проверяем, является ли это вызовом функции
            elif self.peek() and self.peek().type == 'LPAREN':
                return self.function_call(name)
            
            # Просто переменная
            else:
                return FsVariable(name)
        
        # Массив-литерал
        elif tok.type == 'LBRACKET':
            return self.array_literal()
        
        # Выражение в скобках
        elif tok.type == 'LPAREN':
            self.advance()
            expr = self.expr()
            self.expect('RPAREN')
            return expr
        
        raise SyntaxError(f'Неожиданный токен: {tok.type}="{tok.value}" (строка {tok.line}, столбец {tok.column})')

    def function_call(self, func_name):
        self.expect('LPAREN')
        
        args = []
        if self.peek() and self.peek().type != 'RPAREN':
            args.append(self.expr())
            while self.peek() and self.peek().type == 'COMMA':
                self.advance()
                args.append(self.expr())
        
        self.expect('RPAREN')
        
        return FsFunctionCall(func_name, args)

    def array_literal(self):
        self.expect('LBRACKET')
        
        elements = []
        if self.peek() and self.peek().type != 'RBRACKET':
            elements.append(self.expr())
            while self.peek() and self.peek().type == 'COMMA':
                self.advance()
                elements.append(self.expr())
        
        self.expect('RBRACKET')
        
        return FsArrayLiteral(elements)
        
    def object_literal(self):
        """Парсит объект вида {"ключ": значение, ...}"""
        self.expect('LBRACE')  # '{'
        
        items = {}
        
        if self.peek() and self.peek().type != 'RBRACE':
            # Парсим первую пару ключ:значение
            key_token = self.peek()
            
            # Ключом может быть строка или идентификатор
            if key_token.type == 'STRING':
                key = key_token.value
                self.advance()
            elif key_token.type == 'ID':
                key = key_token.value
                self.advance()
            else:
                raise SyntaxError(f'Ключом объекта должна быть строка или идентификатор, получен {key_token.type}')
            
            # Ожидаем двоеточие
            self.expect('COLON')  # ':'
            
            # Парсим значение
            value = self.expr()
            items[key] = value
            
            # Парсим остальные пары
            while self.peek() and self.peek().type == 'COMMA':
                self.advance()  # ','
                
                # Парсим ключ
                key_token = self.peek()
                if key_token.type == 'STRING':
                    key = key_token.value
                    self.advance()
                elif key_token.type == 'ID':
                    key = key_token.value
                    self.advance()
                else:
                    raise SyntaxError(f'Ключом объекта должна быть строка или идентификатор')
                
                # Двоеточие
                self.expect('COLON')
                
                # Значение
                value = self.expr()
                items[key] = value
        
        self.expect('RBRACE')  # '}'
        
        from past import FsObjectLiteral
        return FsObjectLiteral(items)