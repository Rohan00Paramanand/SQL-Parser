from sql_parser import SQLTokenizer, SQLParser

def main():
    print("SQL Syntax Checker")
    print("==================")
    print("Enter SQL Query (end with ; to execute, or 'exit' to quit):")
    
    tokenizer = SQLTokenizer()
    parser = SQLParser()
    
    buffer = ""
    
    while True:
        try:
            line = input("SQL> ")
            if line.strip().lower() == 'exit':
                break
            
            buffer += line + " "
            if ';' in buffer:
                # Process queries
                queries = buffer.split(';')
                for query in queries:
                    query = query.strip()
                    if not query: continue
                    
                    print(f"\nAnalyzing: {query}")
                    try:
                        tokens = tokenizer.tokenize(query)
                        errors, suggestions = parser.parse(tokens)
                        
                        if errors:
                            print("❌ Syntax Errors Found:")
                            for err in errors:
                                print(f" - {err}")
                            if suggestions:
                                print("\n💡 Suggestions:")
                                for sugg in suggestions:
                                    print(f" - {sugg}")
                        else:
                            print("✅ Query is valid!")
                    except Exception as e:
                        print(f"❌ Error tokenizing: {e}")
                
                buffer = ""
                
        except EOFError:
            break
        except KeyboardInterrupt:
            print("\nExiting...")
            break

if __name__ == "__main__":
    main()
