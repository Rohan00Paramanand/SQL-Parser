import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestSubQueries(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()
        self.parser = SQLParser()

    def check_valid(self, sql):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        self.assertEqual(errors, [], f"Expected no errors for: {sql}, but got: {errors}")

    def test_in_subquery(self):
        self.check_valid("SELECT * FROM students WHERE id IN (SELECT student_id FROM grades)")
        
    def test_scalar_subquery(self):
        self.check_valid("SELECT * FROM students WHERE age > (SELECT AVG(age) FROM students)")
        
    def test_from_subquery(self):
        self.check_valid("SELECT * FROM (SELECT id, name FROM students) AS sub")

if __name__ == '__main__':
    unittest.main()
