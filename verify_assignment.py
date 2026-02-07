from sql_parser import SQLTokenizer, SQLParser

def verify():
    tokenizer = SQLTokenizer()
    parser = SQLParser()
    
    examples = [
        ("SELECT name age FROM students;", "Example 1"),
        ("SELECT name WHERE age > 25 FROM students;", "Example 2"),
        ("SELECT name, age FROM students;", "Valid Query"),
        ("SELECT name FROM students WHERE age > 25;", "Valid Query with WHERE"),
        ("SELECT name FROM students GROUP BY name HAVING count(age) > 5;", "Valid GROUP BY HAVING")
    ]
    
    print("Verification Results")
    print("====================")
    
    for query, label in examples:
        print(f"\n{label}: {query}")
        try:
            tokens = tokenizer.tokenize(query)
            errors, suggestions = parser.parse(tokens)
            
            if errors:
                print("Errors:")
                for err in errors:
                    print(f"  - {err}")
                if suggestions:
                    print("Suggestions:")
                    for sugg in suggestions:
                        print(f"  - {sugg}")
            else:
                print("Valid")
        except Exception as e:
            print(f"Exception: {e}")

if __name__ == "__main__":
    verify()
