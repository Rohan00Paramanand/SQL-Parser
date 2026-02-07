class SQLTokenizer:
    def __init__(self):
        self.keywords = {
            'SELECT', 'FROM', 'WHERE', 'GROUP', 'BY', 'HAVING', 'ORDER', 'ASC', 'DESC', 
            'AND', 'OR', 'NOT', 'NULL', 'IS', 'IN', 'LIKE', 'AS', 'DISTINCT', 'COUNT', 
            'SUM', 'AVG', 'MIN', 'MAX',
            'JOIN', 'ON', 'INNER', 'LEFT', 'RIGHT', 'FULL', 'OUTER', 'CROSS',
            'UPDATE', 'SET', 'DELETE', 'INSERT', 'INTO', 'VALUES',
            'DROP', 'TRUNCATE', 'ALTER', 'TABLE', 'ADD', 'COLUMN', 'MODIFY', 'CONSTRAINT',
            'COMMIT', 'ROLLBACK', 'WORK'
        }
        self.operators = {'>', '<', '=', '>=', '<=', '!=', '<>', '*'}
        self.punctuation = {',', ';', '(', ')', '.'}

    def tokenize(self, sql_query):
        tokens = []
        i = 0
        n = len(sql_query)
        
        while i < n:
            char = sql_query[i]
            
            # Skip whitespace
            if char.isspace():
                i += 1
                continue
            
            # Handle punctuation
            if char in self.punctuation:
                tokens.append(('PUNCTUATION', char))
                i += 1
                continue
                
            # Handle operators (multi-char operators need lookahead)
            if char in '<>!=*':
                if i + 1 < n and sql_query[i:i+2] in self.operators:
                    tokens.append(('OPERATOR', sql_query[i:i+2]))
                    i += 2
                    continue
                if char in self.operators:
                    tokens.append(('OPERATOR', char))
                    i += 1
                    continue
            
            # Handle string literals (single or double quotes)
            if char in "'\"":
                quote_char = char
                j = i + 1
                while j < n and sql_query[j] != quote_char:
                    j += 1
                if j == n:
                    raise ValueError(f"Unterminated string literal starting at position {i}")
                tokens.append(('STRING', sql_query[i+1:j]))  # Content without quotes
                i = j + 1
                continue
                
            # Handle numbers
            if char.isdigit():
                j = i
                while j < n and (sql_query[j].isdigit() or sql_query[j] == '.'):
                    j += 1
                tokens.append(('NUMBER', sql_query[i:j]))
                i = j
                continue
            
            # Handle identifiers and keywords
            if char.isalpha() or char == '_':
                j = i
                while j < n and (sql_query[j].isalnum() or sql_query[j] == '_'):
                    j += 1
                word = sql_query[i:j]
                upper_word = word.upper()
                if upper_word in self.keywords:
                    tokens.append(('KEYWORD', upper_word))
                else:
                    tokens.append(('IDENTIFIER', word))
                i = j
                continue
                
            # Unknown character
            raise ValueError(f"Unexpected character '{char}' at position {i}")
            
        return tokens

class SQLParser:
    def __init__(self):
        self.tokens = []
        self.pos = 0
        self.errors = []
        self.suggestions = []

    def parse(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []
        self.suggestions = []
        
        try:
            if not self.tokens:
                return [], []
            
            # Dispatch based on the first token
            token = self._current_token()
            if not token:
                return [], []
            
            if token[0] == 'KEYWORD':
                command = token[1]
                if command == 'SELECT':
                    self._parse_select()
                elif command == 'UPDATE':
                    self._parse_update()
                elif command == 'DELETE':
                    self._parse_delete()
                elif command == 'INSERT':
                    self.errors.append("Error: INSERT is not yet supported.") # Placeholder
                elif command in ['DROP', 'TRUNCATE']:
                    self._parse_drop_truncate()
                elif command == 'ALTER':
                    self._parse_alter()
                elif command in ['COMMIT', 'ROLLBACK']:
                    self._parse_transaction()
                else:
                     self.errors.append(f"Error: Unsupported command '{command}'.")
            else:
                 self.errors.append("Error: Query must start with a keyword (SELECT, UPDATE, DELETE, etc.).")
                 
        except Exception as e:
            self.errors.append(f"Unexpected error during parsing: {str(e)}")
            
        return self.errors, self.suggestions

    def _current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _next_token(self):
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return None

    def _advance(self):
        self.pos += 1

    def _match(self, token_type, value=None):
        token = self._current_token()
        if not token:
            return False
        if token[0] == token_type:
            if value is None or token[1] == value:
                self._advance()
                return True
        return False

    def _peek_match(self, token_type, value=None):
        token = self._current_token()
        if not token:
            return False
        if token[0] == token_type:
            if value is None or token[1] == value:
                return True
        return False

    # --- SELECT ---
    def _parse_select(self):
        self._match('KEYWORD', 'SELECT') # Consumed in dispatch, but verifying or skipping? 
        # Actually dispatch logic peeked, didn't consume? No. 
        # Ideally dispatch consumes or methods assume it's there. 
        # Let's say dispatch looks at current. methods consume.
        # Check if already consumed? My dispatch checked `_current_token` but didn't `_advance`.
        # So I need to consume it here.
        if self.pos > 0 and self.tokens[self.pos-1][1] == 'SELECT':
             pass # Already consumed? No I haven't implemented consumption in dispatch
             # Use _match to consume
        else:
             self._match('KEYWORD', 'SELECT')

        # Parse columns
        self._parse_select_list()

        # Parse FROM
        if self._match('KEYWORD', 'FROM'):
             self._parse_from_clause()
        else:
            self._handle_missing_from()

        # Parse clauses
        self._parse_where()
        self._parse_group_by()
        self._parse_having()
        self._parse_order_by()
        self._check_trailing()

    def _parse_from_clause(self):
        # Parse first table
        if not self._parse_table_reference():
             pass # Error logged inside

        # Loop for JOINS
        while True:
            token = self._current_token()
            if not token: break
            
            if self._match('PUNCTUATION', ','):
                    if not self._parse_table_reference():
                         self.errors.append("Error: Expected table after comma.")
                    continue

            # Explicit Join
            if token[0] == 'KEYWORD' and token[1] in ['JOIN', 'LEFT', 'RIGHT', 'INNER', 'FULL', 'OUTER', 'CROSS']:
                join_type = token[1]
                self._advance()
                
                if join_type in ['INNER', 'CROSS']:
                    self._match('KEYWORD', 'JOIN')
                elif join_type in ['LEFT', 'RIGHT', 'FULL', 'OUTER']:
                    if self._match('KEYWORD', 'OUTER'): pass
                    self._match('KEYWORD', 'JOIN')
                
                if not self._parse_table_reference():
                        pass # Error logged inside

                if join_type != 'CROSS':
                    if not self._match('KEYWORD', 'ON'):
                        self.errors.append("Error: Expected ON after JOIN.")
                    else:
                        self._parse_condition(clause='ON')
                continue
            
            break

    def _parse_table_reference(self):
         # Support for basic table or subquery
         # Sub-Query in FROM: (SELECT ...) AS alias
         if self._match('PUNCTUATION', '('):
              if self._peek_match('KEYWORD', 'SELECT'):
                   self._parse_select() # Recursive
                   if not self._match('PUNCTUATION', ')'):
                        self.errors.append("Error: Expected ')' after subquery.")
                   
                   # Alias required for derived tables in most SQL, let's enforce or allow
                   if self._match('KEYWORD', 'AS'):
                        if not self._match('IDENTIFIER'):
                             self.errors.append("Error: Expected alias for derived table.")
                   elif self._match('IDENTIFIER'):
                        pass # Implicit alias
                   else:
                        pass # Valid to have no alias in some SQL dialects, but recommended
                   return True
              else:
                   self.errors.append("Error: Expected SELECT in subquery.")
                   return False
         
         if not self._match('IDENTIFIER'):
             self.errors.append("Error: Expected table name.")
             return False
        
         # Aliases
         if self._match('KEYWORD', 'AS'):
            if not self._match('IDENTIFIER'):
                    self.errors.append("Error: Expected alias after AS.")
         elif self._peek_match('IDENTIFIER'):
            self._match('IDENTIFIER')
         return True

    def _handle_missing_from(self):
        # Check for misplaced clauses
        token = self._current_token()
        if token and token[1] == 'WHERE':
            self.errors.append("Error: WHERE clause appears before FROM clause.")
            self.suggestions.append("Correct order: SELECT -> FROM -> WHERE")
        elif token and token[1] == 'GROUP':
                self.errors.append("Error: GROUP BY clause appears before FROM clause.")
        else:
            self.errors.append("Error: Expected FROM clause.")
        
        # Recover
        start_pos = self.pos
        while self._current_token() and self._current_token()[1] != 'FROM':
                self._advance()
        
        if self._match('KEYWORD', 'FROM'):
            self._parse_from_clause()

    # --- UPDATE ---
    def _parse_update(self):
        self._match('KEYWORD', 'UPDATE')
        if not self._match('IDENTIFIER'):
             self.errors.append("Error: Expected table name after UPDATE.")
        
        if not self._match('KEYWORD', 'SET'):
             self.errors.append("Error: Expected SET after table name.")
        
        # parse assignments: col = val, ...
        while True:
             if not self._match('IDENTIFIER'):
                  self.errors.append("Error: Expected column name in SET clause.")
                  break
             
             if not self._match('OPERATOR', '='):
                  self.errors.append("Error: Expected '=' in assignment.")
             
             if not self._parse_operand(): # Value
                  self.errors.append("Error: Expected value in assignment.")
             
             if not self._match('PUNCTUATION', ','):
                  break
        
        self._parse_where()
        self._check_trailing()

    # --- DELETE ---
    def _parse_delete(self):
        self._match('KEYWORD', 'DELETE')
        if not self._match('KEYWORD', 'FROM'):
             self.errors.append("Error: Expected FROM after DELETE.")
        
        if not self._match('IDENTIFIER'):
             self.errors.append("Error: Expected table name after DELETE FROM.")
        
        self._parse_where()
        self._check_trailing()

    # --- DROP / TRUNCATE ---
    def _parse_drop_truncate(self):
        cmd = self._current_token()[1]
        self._advance() # Consume DROP or TRUNCATE
        
        if not self._match('KEYWORD', 'TABLE'):
             self.errors.append(f"Error: Expected TABLE after {cmd}.")
        
        if not self._match('IDENTIFIER'):
             self.errors.append("Error: Expected table name.")
        
        self._check_trailing()

    # --- ALTER ---
    def _parse_alter(self):
        self._match('KEYWORD', 'ALTER')
        if not self._match('KEYWORD', 'TABLE'):
             self.errors.append("Error: Expected TABLE after ALTER.")
        
        if not self._match('IDENTIFIER'):
             self.errors.append("Error: Expected table name.")
        
        token = self._current_token()
        if not token:
             self.errors.append("Error: Incomplete ALTER statement.")
             return

        if self._match('KEYWORD', 'ADD'):
             if self._match('KEYWORD', 'COLUMN'): pass # Optional COLUMN
             if not self._match('IDENTIFIER'):
                  self.errors.append("Error: Expected column name to ADD.")
             # Type parsing is tricky without list of types, skipping for now or assume IDENTIFIER
             if self._match('IDENTIFIER'): pass # Type
        elif self._match('KEYWORD', 'DROP'):
             if self._match('KEYWORD', 'COLUMN'): pass
             if not self._match('IDENTIFIER'):
                  self.errors.append("Error: Expected column name to DROP.")
        elif self._match('KEYWORD', 'MODIFY'):
             if self._match('KEYWORD', 'COLUMN'): pass
             if not self._match('IDENTIFIER'):
                  self.errors.append("Error: Expected column name to MODIFY.")
             if self._match('IDENTIFIER'): pass # Type
        else:
             self.errors.append("Error: Expected ADD, DROP or MODIFY in ALTER statement.")
        
        self._check_trailing()

    # --- TRANSACTION ---
    def _parse_transaction(self):
         self._advance() # COMMIT or ROLLBACK
         if self._match('KEYWORD', 'WORK'): pass
         self._check_trailing()

    # --- HELPERS & SHARED ---
    def _check_trailing(self):
        token = self._current_token()
        if token and token[0] != 'PUNCTUATION':
             # If it's a semicolon, it's fine (loop in main usually handles splitting) 
             # but if main splits by ;, we shouldn't see it? 
             # Main splits by ;, assumes query ends.
             # If main passes "SELECT ... ;", token ';' is here.
             if token[1] == ';': return
             self.errors.append(f"Error: Unexpected token '{token[1]}' at end of command.")

    def _parse_select_list(self):
        first = True
        while True:
            if not first:
                if not self._match('PUNCTUATION', ','):
                     token = self._current_token()
                     if token and token[0] in ['IDENTIFIER', 'STRING', 'NUMBER', 'KEYWORD']:
                         if token[1] == 'FROM': break
                         self.errors.append(f"Error: Missing comma between columns.")
                         self.suggestions.append("SQL requires commas.")
                     else:
                         break
            
            if not self._parse_expression(in_select=True):
                 if first:
                    self.errors.append("Error: Expected column name or * after SELECT.")
                 break
            first = False

    def _parse_expression(self, in_select=False):
        token = self._current_token()
        if not token: return False
        
        if self._match('OPERATOR', '*'): return True
        
        parsed = False
        
        # Sub-Query in expression (scalar subquery not fully supported in logic but syntax check: (SELECT ...))
        if token[0] == 'PUNCTUATION' and token[1] == '(':
             if self._peek_match('KEYWORD', 'SELECT'):
                  self._advance() # (
                  self._parse_select()
                  if not self._match('PUNCTUATION', ')'):
                       self.errors.append("Error: Expected ')' after subquery.")
                  parsed = True
                  # Alias for column?
                  if in_select:
                       if self._match('KEYWORD', 'AS'):
                            if not self._match('IDENTIFIER'): self.errors.append("Error: Expected alias.")
        
        elif self._peek_match('IDENTIFIER'):
            # Look ahead for dot
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1][1] == '.':
                self._advance() # Table
                self._advance() # Dot
                if not self._match('IDENTIFIER'):
                    self.errors.append("Error: Expected column name after '.'")
                parsed = True
            elif self._match('IDENTIFIER'):
                parsed = True
        
        elif self._match('NUMBER'): parsed = True
        elif self._match('STRING'): parsed = True
        elif self._peek_match('KEYWORD'):
             kw = token[1]
             if kw in ['COUNT', 'SUM', 'AVG', 'MIN', 'MAX']:
                 self._advance()
                 if self._match('PUNCTUATION', '('):
                     self._parse_expression() # Argument
                     if not self._match('PUNCTUATION', ')'):
                         self.errors.append(f"Error: Expected ')' for function {kw}.")
                 else:
                     self.errors.append(f"Error: Aggregate function {kw} requires parentheses.")
                 parsed = True
        
        if parsed and in_select and not (token[0] == 'PUNCTUATION' and token[1] == '('):
             if self._match('KEYWORD', 'AS'):
                 if not self._match('IDENTIFIER'):
                      self.errors.append("Error: Expected alias after AS.")
        
        return parsed

    def _parse_where(self):
        if self._match('KEYWORD', 'WHERE'):
             self._parse_condition(clause='WHERE')
    
    def _parse_group_by(self):
        if self._match('KEYWORD', 'GROUP'):
            if not self._match('KEYWORD', 'BY'):
                 self.errors.append("Error: Expected BY after GROUP.")
            while True:
                if self._peek_match('IDENTIFIER'):
                    if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1][1] == '.':
                         self._advance(); self._advance(); self._match('IDENTIFIER')
                    elif self._match('IDENTIFIER'): pass
                else:
                    self.errors.append("Error: Expected column in GROUP BY.")
                    break
                if not self._match('PUNCTUATION', ','): break

    def _parse_having(self):
        if self._match('KEYWORD', 'HAVING'):
             self._parse_condition(clause='HAVING')

    def _parse_order_by(self):
        if self._match('KEYWORD', 'ORDER'):
            if not self._match('KEYWORD', 'BY'):
                 self.errors.append("Error: Expected BY after ORDER.")
            while True:
                if self._peek_match('IDENTIFIER'):
                    if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1][1] == '.':
                         self._advance(); self._advance(); self._match('IDENTIFIER')
                    elif self._match('IDENTIFIER'): pass
                else:
                     self.errors.append("Error: Expected column in ORDER BY.")
                     break
                if self._match('KEYWORD', 'ASC') or self._match('KEYWORD', 'DESC'): pass
                if not self._match('PUNCTUATION', ','): break

    def _parse_condition(self, clause='WHERE'):
        while True:
            self._parse_expression_in_condition(clause)
            if self._match('KEYWORD', 'AND') or self._match('KEYWORD', 'OR'): continue
            else: break

    def _parse_expression_in_condition(self, clause):
        token = self._current_token()
        if not token: return

        # Left side
        is_agg = self._is_aggregate()
        if is_agg and clause == 'WHERE':
             self.errors.append("Error: Aggregate functions are not allowed in WHERE clause.")
        
        if not self._parse_operand():
             self.errors.append("Error: Expected operand in condition.")
             return

        # Operator
        if not self._match('OPERATOR'):
             if self._match('KEYWORD', 'IS'):
                 if self._match('KEYWORD', 'NOT'): pass
                 if not self._match('KEYWORD', 'NULL'): self.errors.append("Error: Expected NULL after IS.")
                 return
             elif self._match('KEYWORD', 'IN'):
                 if not self._match('PUNCTUATION', '('):
                      self.errors.append("Error: Expected '(' after IN.")
                 else:
                      # Subquery support in IN
                      if self._peek_match('KEYWORD', 'SELECT'):
                           self._parse_select()
                      else:
                          while self._current_token() and self._current_token()[1] != ')':
                              self._advance()
                      self._match('PUNCTUATION', ')')
                 return
             elif self._match('KEYWORD', 'LIKE'): pass
             else:
                 self.errors.append("Error: Expected operator in condition.")
                 return

        # Right side
        # Subquery check? 
        if self._peek_match('PUNCTUATION', '(') and self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1][1] == 'SELECT':
             self._advance() # (
             self._parse_select()
             self._match('PUNCTUATION', ')')
             return

        is_agg_right = self._is_aggregate()
        if is_agg_right and clause == 'WHERE':
             self.errors.append("Error: Aggregate functions are not allowed in WHERE clause.")
        
        if not self._parse_operand():
             self.errors.append("Error: Expected operand in condition.")

    def _is_aggregate(self):
        token = self._current_token()
        if token and token[0] == 'KEYWORD' and token[1] in ['COUNT', 'SUM', 'AVG', 'MIN', 'MAX']:
            return True
        return False

    def _parse_operand(self):
        token = self._current_token()
        if not token: return False
        
        if self._is_aggregate():
             self._advance()
             if self._match('PUNCTUATION', '('):
                 # consume arg
                 while self._current_token() and self._current_token()[1] != ')':
                     self._advance() 
                 self._match('PUNCTUATION', ')')
             return True

        if self._peek_match('IDENTIFIER'):
            if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1][1] == '.':
                self._advance(); self._advance(); self._match('IDENTIFIER')
                return True
            elif self._match('IDENTIFIER'): return True

        if self._match('NUMBER'): return True
        if self._match('STRING'): return True
        
        # Subquery as operand? (SELECT ...)
        if token[0] == 'PUNCTUATION' and token[1] == '(':
             if self.pos + 1 < len(self.tokens) and self.tokens[self.pos+1][1] == 'SELECT':
                  self._advance()
                  self._parse_select()
                  self._match('PUNCTUATION', ')')
                  return True

        return False
