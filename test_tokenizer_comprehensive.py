import unittest
from sql_parser import SQLTokenizer

class TestTokenizerComprehensive(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()

    def test_all_keywords(self):
        # Test that all defined keywords are recognized
        keywords = list(self.tokenizer.keywords)
        sql = " ".join(keywords)
        tokens = self.tokenizer.tokenize(sql)
        self.assertEqual(len(tokens), len(keywords))
        for token in tokens:
            self.assertEqual(token[0], 'KEYWORD')

    def test_case_insensitivity(self):
        sql = "SeLeCt FrOm WhErE"
        expected = [('KEYWORD', 'SELECT'), ('KEYWORD', 'FROM'), ('KEYWORD', 'WHERE')]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_operators(self):
        # Test all operators including multi-char ones
        ops = [">", "<", "=", ">=", "<=", "!=", "<>", "*"]
        sql = " ".join(ops)
        tokens = self.tokenizer.tokenize(sql)
        expected = [('OPERATOR', op) for op in ops]
        self.assertEqual(tokens, expected)
    
    def test_operator_precedence_strings(self):
        # Ensure operators aren't confused with adjacent text or numbers without spaces
        sql = "a>=b"
        expected = [
            ('IDENTIFIER', 'a'),
            ('OPERATOR', '>='),
            ('IDENTIFIER', 'b')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_numbers(self):
        sql = "123 45.67 0.001 0"
        expected = [
            ('NUMBER', '123'),
            ('NUMBER', '45.67'),
            ('NUMBER', '0.001'),
            ('NUMBER', '0')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_strings(self):
        # Test single and double quotes, empty strings, strings with spaces
        sql = "'hello' \"world\" '' ' '"
        expected = [
            ('STRING', 'hello'),
            ('STRING', 'world'),
            ('STRING', ''),
            ('STRING', ' ')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_unterminated_string(self):
        with self.assertRaisesRegex(ValueError, "Unterminated string"):
            self.tokenizer.tokenize("SELECT 'Example")

    def test_punctuation(self):
        sql = ", ; ( ) ."
        expected = [
            ('PUNCTUATION', ','),
            ('PUNCTUATION', ';'),
            ('PUNCTUATION', '('),
            ('PUNCTUATION', ')'),
            ('PUNCTUATION', '.')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_complex_mix(self):
        sql = "SELECT id, 'Name' FROM table WHERE val>=10.5;"
        expected = [
            ('KEYWORD', 'SELECT'),
            ('IDENTIFIER', 'id'),
            ('PUNCTUATION', ','),
            ('STRING', 'Name'),
            ('KEYWORD', 'FROM'),
            ('IDENTIFIER', 'table'),
            ('KEYWORD', 'WHERE'),
            ('IDENTIFIER', 'val'),
            ('OPERATOR', '>='),
            ('NUMBER', '10.5'),
            ('PUNCTUATION', ';')
        ]
        self.assertEqual(self.tokenizer.tokenize(sql), expected)

    def test_unknown_char(self):
        with self.assertRaisesRegex(ValueError, "Unexpected character"):
            self.tokenizer.tokenize("SELECT @")

if __name__ == '__main__':
    unittest.main()
