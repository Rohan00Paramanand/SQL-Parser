import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestDDL(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()
        self.parser = SQLParser()

    def check_valid(self, sql):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        self.assertEqual(errors, [], f"Expected no errors for: {sql}, but got: {errors}")

    def test_drop(self):
        self.check_valid("DROP TABLE students")
        
    def test_alter_add(self):
        self.check_valid("ALTER TABLE students ADD COLUMN email")
        self.check_valid("ALTER TABLE students ADD email varchar")
    
    def test_alter_drop(self):
        self.check_valid("ALTER TABLE students DROP COLUMN email")
        self.check_valid("ALTER TABLE students DROP email")
        
    def test_alter_modify(self):
        self.check_valid("ALTER TABLE students MODIFY COLUMN age")

if __name__ == '__main__':
    unittest.main()
