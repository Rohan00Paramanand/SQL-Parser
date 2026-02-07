import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestSQLParser(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()
        self.parser = SQLParser()

    def check_errors(self, sql, expected_errors):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        
        all_messages = errors + suggestions
        for expected in expected_errors:
            found = any(expected in msg for msg in all_messages)
            self.assertTrue(found, f"Expected '{expected}' not found in {all_messages}")

    def test_valid_query(self):
        sql = "SELECT name, age FROM students WHERE age > 25"
        self.check_errors(sql, [])

    def test_missing_comma(self):
        sql = "SELECT name age FROM students"
        self.check_errors(sql, ["Missing comma", "SQL requires commas"])

    def test_misplaced_where(self):
        sql = "SELECT name WHERE age > 25 FROM students"
        self.check_errors(sql, ["WHERE clause appears before FROM", "Correct order: SELECT -> FROM -> WHERE"])

    def test_group_by(self):
        sql = "SELECT department, COUNT(id) FROM employees GROUP BY department"
        self.check_errors(sql, [])

    def test_incomplete_group_by(self):
        sql = "SELECT department FROM employees GROUP department" 
        self.check_errors(sql, ["Expected BY after GROUP"])

    def test_aggregate_in_where(self):
        sql = "SELECT department FROM employees WHERE COUNT(id) > 5"
        self.check_errors(sql, ["Aggregate functions are not allowed in WHERE clause"])

    def test_aggregate_in_having(self):
        sql = "SELECT department FROM employees GROUP BY department HAVING COUNT(id) > 5"
        self.check_errors(sql, [])

    def test_order_by(self):
        sql = "SELECT name FROM employees ORDER BY age DESC"
        self.check_errors(sql, [])

    def test_order_by_missing_by(self):
        sql = "SELECT name FROM employees ORDER age"
        self.check_errors(sql, ["Expected BY after ORDER"])

    def test_strict_alias_with_as(self):
        sql = "SELECT name AS student_name FROM students"
        self.check_errors(sql, [])

if __name__ == '__main__':
    unittest.main()
