from flask import Flask, render_template, request, jsonify
from sql_parser import SQLTokenizer, SQLParser

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/parse', methods=['POST'])
def parse_sql():
    data = request.json
    query = data.get('query', '')
    
    if not query:
        return jsonify({'success': False, 'errors': ['Empty query']})

    tokenizer = SQLTokenizer()
    parser = SQLParser()
    
    try:
        tokens = tokenizer.tokenize(query)
        errors, suggestions = parser.parse(tokens)
        
        return jsonify({
            'success': len(errors) == 0,
            'errors': errors,
            'suggestions': suggestions
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'errors': [str(e)],
            'suggestions': []
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
