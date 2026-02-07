import unittest
from sql_parser import SQLTokenizer, SQLParser

class TestParserComprehensive(unittest.TestCase):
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

    # SELECT Clause Tests
    def test_select_variations(self):
        self.check_valid("SELECT * FROM table")
        self.check_valid("SELECT col1, col2 FROM table")
        self.check_valid("SELECT col1 AS alias1, col2 AS alias2 FROM table")
        self.check_valid("SELECT COUNT(*) FROM table")
        self.check_valid("SELECT SUM(price) AS total FROM sales")

    # WHERE Clause Tests
    def test_where_variations(self):
        # Comparison operators
        self.check_valid("SELECT * FROM t WHERE a = 1")
        self.check_valid("SELECT * FROM t WHERE a != 1")
        self.check_valid("SELECT * FROM t WHERE a <> 1")
        self.check_valid("SELECT * FROM t WHERE a > 1")
        self.check_valid("SELECT * FROM t WHERE a < 1")
        self.check_valid("SELECT * FROM t WHERE a >= 1")
        self.check_valid("SELECT * FROM t WHERE a <= 1")
        
        # Logical operators
        self.check_valid("SELECT * FROM t WHERE a=1 AND b=2")
        self.check_valid("SELECT * FROM t WHERE a=1 OR b=2")
        self.check_valid("SELECT * FROM t WHERE a=1 AND b=2 OR c=3")
        
        # Special operators
        self.check_valid("SELECT * FROM t WHERE a IS NULL")
        self.check_valid("SELECT * FROM t WHERE a IS NOT NULL")
        self.check_valid("SELECT * FROM t WHERE a IN (1, 2, 3)")
        self.check_valid("SELECT * FROM t WHERE name LIKE 'pattern'")

    # GROUP BY & HAVING Tests
    def test_group_by_having(self):
        self.check_valid("SELECT col1, COUNT(*) FROM t GROUP BY col1")
        self.check_valid("SELECT col1, col2, SUM(val) FROM t GROUP BY col1, col2")
        self.check_valid("SELECT col1 FROM t GROUP BY col1 HAVING COUNT(*) > 5")
        self.check_valid("SELECT col1 FROM t GROUP BY col1 HAVING SUM(val) < 100 AND MAX(val) > 10")

    # ORDER BY Tests
    def test_order_by(self):
        self.check_valid("SELECT * FROM t ORDER BY col1")
        self.check_valid("SELECT * FROM t ORDER BY col1 ASC")
        self.check_valid("SELECT * FROM t ORDER BY col1 DESC")
        self.check_valid("SELECT * FROM t ORDER BY col1 ASC, col2 DESC")

    # Syntax Errors
    def test_syntax_errors(self):
        # Missing FROM
        self.check_errors("SELECT *", ["Expected FROM clause"]) # Depending on parser path
        
        # Missing comma
        self.check_errors("SELECT a b FROM t", ["Missing comma", "SQL requires commas"])
        
        # Misplaced WHERE
        self.check_errors("SELECT * WHERE a=1 FROM t", ["WHERE clause appears before FROM"])
        
        # Misplaced GROUP BY
        self.check_errors("SELECT * GROUP BY a FROM t", ["GROUP BY clause appears before FROM"])
        
        # Aggregate in WHERE
        self.check_errors("SELECT * FROM t WHERE COUNT(id) > 5", ["Aggregate functions are not allowed in WHERE"])
        
        # Invalid GROUP BY
        self.check_errors("SELECT * FROM t GROUP BY", ["Expected column in GROUP BY"])
        
        # Invalid ORDER BY
        self.check_errors("SELECT * FROM t ORDER BY", ["Expected column in ORDER BY"])
        
        # Missing operand
        self.check_errors("SELECT * FROM t WHERE a >", ["Expected operand"])
        
        # Missing operator
        self.check_errors("SELECT * FROM t WHERE a 1", ["Expected operator"])

if __name__ == '__main__':
    unittest.main()
