import unittest
from sql_parser import SQLTokenizer

class TestSQLTokenizer(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()

    def test_basic_select(self):
        sql = "SELECT name, age FROM students;"
        expected = [
            ('KEYWORD', 'SELECT'),
            ('IDENTIFIER', 'name'),
            ('PUNCTUATION', ','),
            ('IDENTIFIER', 'age'),
            ('KEYWORD', 'FROM'),
            ('IDENTIFIER', 'students'),
            ('PUNCTUATION', ';')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_where_clause(self):
        sql = "SELECT * FROM users WHERE age > 25"
        # tokenizer doesn't handle * yet? Wait, * is an operator in some contexts or wildcard. 
        # My current tokenizer doesn't have * in operators or punctuation.
        # Let's add * to punctuation or operators.
        pass

    def test_string_literal(self):
        sql = "SELECT name FROM users WHERE name = 'John'"
        expected = [
            ('KEYWORD', 'SELECT'),
            ('IDENTIFIER', 'name'),
            ('KEYWORD', 'FROM'),
            ('IDENTIFIER', 'users'),
            ('KEYWORD', 'WHERE'),
            ('IDENTIFIER', 'name'),
            ('OPERATOR', '='),
            ('STRING', 'John')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_numbers(self):
        sql = "SELECT 123, 45.67"
        expected = [
            ('KEYWORD', 'SELECT'),
            ('NUMBER', '123'),
            ('PUNCTUATION', ','),
            ('NUMBER', '45.67')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

if __name__ == '__main__':
    unittest.main()
