import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestSQLJoins(unittest.TestCase):
    def setUp(self):
        self.tokenizer = SQLTokenizer()
        self.parser = SQLParser()

    def check_valid(self, sql):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        self.assertEqual(errors, [], f"Expected no errors for: {sql}, but got: {errors}")

    def check_errors(self, sql, expected_errors):
        tokens = self.tokenizer.tokenize(sql)
        errors, suggestions = self.parser.parse(tokens)
        
        all_messages = errors + suggestions
        for expected in expected_errors:
            found = any(expected in msg for msg in all_messages)
            self.assertTrue(found, f"Expected '{expected}' not found in {all_messages}")

    def test_implicit_join(self):
        # SELECT ... FROM A, B
        self.check_valid("SELECT * FROM students, teachers")
        self.check_valid("SELECT name FROM students s, teachers t WHERE s.id = t.student_id")

    def test_explicit_join(self):
        # INNER JOIN
        self.check_valid("SELECT * FROM students JOIN teachers ON students.id = teachers.student_id")
        self.check_valid("SELECT * FROM students INNER JOIN teachers ON students.id = teachers.student_id")

    def test_outer_joins(self):
        # LEFT JOIN
        self.check_valid("SELECT * FROM students LEFT JOIN teachers ON students.id = teachers.student_id")
        # RIGHT JOIN
        self.check_valid("SELECT * FROM students RIGHT OUTER JOIN teachers ON students.id = teachers.student_id")

    def test_table_aliases(self):
        self.check_valid("SELECT A.name, B.subject FROM students AS A JOIN teachers AS B ON A.id = B.id")
        self.check_valid("SELECT A.name FROM students A")

    def test_missing_on(self):
        self.check_errors("SELECT * FROM A JOIN B", ["Expected ON after JOIN"])

    def test_multi_table_columns(self):
        self.check_valid("SELECT students.name, teachers.age FROM students, teachers")

if __name__ == '__main__':
    unittest.main()
