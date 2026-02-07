import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestDML(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()
        self.parser = SQLParser()

    def check_valid(self, sql):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        self.assertEqual(errors, [], f"Expected no errors for: {sql}, but got: {errors}")

    def test_update(self):
        self.check_valid("UPDATE students SET age = 22")
        self.check_valid("UPDATE students SET age = 22, grade = 'A' WHERE id = 1")
    
    def test_delete(self):
        self.check_valid("DELETE FROM students")
        self.check_valid("DELETE FROM students WHERE id = 5")
    
    def test_truncate(self):
        self.check_valid("TRUNCATE TABLE students")

if __name__ == '__main__':
    unittest.main()
