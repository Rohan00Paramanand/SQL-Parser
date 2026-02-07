import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestTransaction(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()
        self.parser = SQLParser()

    def check_valid(self, sql):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        self.assertEqual(errors, [], f"Expected no errors for: {sql}, but got: {errors}")

    def test_commit(self):
        self.check_valid("COMMIT")
        self.check_valid("COMMIT WORK")
        
    def test_rollback(self):
        self.check_valid("ROLLBACK")
        self.check_valid("ROLLBACK WORK")

if __name__ == '__main__':
    unittest.main()
