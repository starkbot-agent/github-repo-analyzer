#!/usr/bin/env python3
"""
Example web interface for GitHub Repository Analyzer
A simple Flask app that provides a web UI for analyzing GitHub repositories.
"""

from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
import json
import os
import sys
from pathlib import Path

# Add the parent directory to the path so we can import the analyzer
sys.path.insert(0, str(Path(__file__).parent.parent))

from analyzer.analyzer import GitHubAnalyzer
from analyzer.reporter import ReportGenerator

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'  # Change this in production

# Global analyzer instance
analyzer = GitHubAnalyzer(include_security=True, include_complexity=True)
reporter = ReportGenerator()


@app.route('/')
def index():
    """Home page with analysis form"""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze_repo():
    """Analyze a repository and return results"""
    repo_url = request.form.get('repo_url', '').strip()
    include_security = request.form.get('include_security') == 'on'
    include_complexity = request.form.get('include_complexity') == 'on'
    depth = int(request.form.get('depth', 3))
    
    if not repo_url:
        flash('Please enter a GitHub repository URL', 'error')
        return redirect(url_for('index'))
    
    try:
        # Create analyzer with specified options
        analyzer = GitHubAnalyzer(
            include_security=include_security,
            include_complexity=include_complexity,
            depth=depth
        )
        
        # Analyze the repository
        results = analyzer.analyze(repo_url)
        
        # Store results in session for later use
        session_results = {
            'name': results['name'],
            'url': results['url'],
            'stars': results['stars'],
            'forks': results['forks'],
            'primary_language': results['primary_language'],
            'file_count': results['file_count'],
            'total_lines': results['total_lines'],
            'average_complexity': results['average_complexity'],
            'issues': results['issues'],
            'suggestions': results['suggestions'],
            'dependencies': results['dependencies'],
            'readme_content': results['readme_content']
        }
        
        return render_template('results.html', results=session_results)
        
    except Exception as e:
        flash(f'Error analyzing repository: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for repository analysis"""
    data = request.get_json()
    
    if not data or 'repo_url' not in data:
        return jsonify({'error': 'repo_url is required'}), 400
    
    repo_url = data['repo_url'].strip()
    include_security = data.get('include_security', False)
    include_complexity = data.get('include_complexity', True)
    depth = data.get('depth', 3)
    
    try:
        analyzer = GitHubAnalyzer(
            include_security=include_security,
            include_complexity=include_complexity,
            depth=depth
        )
        
        results = analyzer.analyze(repo_url)
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/examples')
def api_examples():
    """API endpoint for example repositories"""
    examples = [
        {"name": "Visual Studio Code", "url": "https://github.com/microsoft/vscode"},
        {"name": "React", "url": "https://github.com/facebook/react"},
        {"name": "Python", "url": "https://github.com/python/cpython"},
        {"name": "Node.js", "url": "https://github.com/nodejs/node"},
        {"name": "Go", "url": "https://github.com/golang/go"},
        {"name": "Rust", "url": "https://github.com/rust-lang/rust"},
        {"name": "TensorFlow", "url": "https://github.com/tensorflow/tensorflow"},
        {"name": "Django", "url": "https://github.com/django/django"},
        {"name": "Flask", "url": "https://github.com/pallets/flask"},
        {"name": "Linux Kernel", "url": "https://github.com/torvalds/linux"},
    ]
    return jsonify(examples)


@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    templates_dir = Path(__file__).parent / 'templates'
    templates_dir.mkdir(exist_ok=True)
    
    # Create sample templates if they don't exist
    index_template = templates_dir / 'index.html'
    if not index_template.exists():
        index_template.write_text('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitHub Repository Analyzer</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }
        .form-group { margin-bottom: 15px; }
        label { display: inline-block; width: 200px; }
        input[type="text"] { width: 400px; padding: 5px; }
        input[type="submit"] { padding: 10px 20px; background: #007cba; color: white; border: none; cursor: pointer; }
        input[type="submit"]:hover { background: #005a87; }
        .flash { padding: 10px; margin: 10px 0; border-radius: 5px; }
        .flash.error { background: #f8d7da; color: #721c24; }
        .flash.info { background: #d1ecf1; color: #0c5460; }
        .checkbox-group { margin: 10px 0; }
        .examples { margin-top: 30px; }
        .example-link { display: inline-block; margin: 5px; padding: 5px 10px; background: #f0f0f0; text-decoration: none; color: #333; border-radius: 3px; }
        .example-link:hover { background: #e0e0e0; }
    </style>
</head>
<body>
    <h1>🔍 GitHub Repository Analyzer</h1>
    <p>Analyze any GitHub repository for code quality, security issues, and improvement suggestions.</p>
    
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            {% for category, message in messages %}
                <div class="flash {{ category }}">{{ message }}</div>
            {% endfor %}
        {% endif %}
    {% endwith %}
    
    <form method="POST" action="/analyze">
        <div class="form-group">
            <label for="repo_url">Repository URL:</label>
            <input type="text" id="repo_url" name="repo_url" 
                   placeholder="https://github.com/username/repository" required>
        </div>
        
        <div class="checkbox-group">
            <label>
                <input type="checkbox" name="include_security"> Include security analysis
            </label>
        </div>
        
        <div class="checkbox-group">
            <label>
                <input type="checkbox" name="include_complexity" checked> Include complexity analysis
            </label>
        </div>
        
        <div class="form-group">
            <label for="depth">Analysis depth:</label>
            <select name="depth" id="depth">
                <option value="1">Shallow (1)</option>
                <option value="2">Basic (2)</option>
                <option value="3" selected>Standard (3)</option>
                <option value="4">Deep (4)</option>
                <option value="5">Comprehensive (5)</option>
            </select>
        </div>
        
        <input type="submit" value="Analyze Repository">
    </form>
    
    <div class="examples">
        <h3>Try these example repositories:</h3>
        <div id="examples-container">
            <p>Loading examples...</p>
        </div>
    </div>
    
    <script>
        // Load example repositories
        fetch('/api/examples')
            .then(response => response.json())
            .then(examples => {
                const container = document.getElementById('examples-container');
                container.innerHTML = examples.map(example => 
                    `<a href="#" class="example-link" onclick="document.getElementById('repo_url').value='${example.url}'; return false;">${example.name}</a>`
                ).join('');
            })
            .catch(error => {
                document.getElementById('examples-container').innerHTML = '<p>Could not load examples.</p>';
            });
    </script>
</body>
</html>''')
    
    results_template = templates_dir / 'results.html'
    if not results_template.exists():
        results_template.write_text('''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Analysis Results - GitHub Repository Analyzer</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }
        .header { background: #f8f9fa; padding: 20px; border-radius: 5px; margin-bottom: 20px; }
        .metric { display: inline-block; margin: 10px 20px 10px 0; }
        .metric-value { font-size: 24px; font-weight: bold; color: #007cba; }
        .metric-label { font-size: 14px; color: #666; }
        .issues { background: #fff3cd; padding: 15px; border-radius: 5px; margin: 10px 0; }
        .suggestions { background: #d1ecf1; padding: 15px; border-radius: 5px; margin: 10px 0; }
        .dependencies { background: #d4edda; padding: 15px; border-radius: 5px; margin: 10px 0; }
        .back-link { display: inline-block; margin: 20px 0; padding: 10px 20px; background: #6c757d; color: white; text-decoration: none; border-radius: 5px; }
        .back-link:hover { background: #5a6268; }
        .readme { background: #f8f9fa; padding: 15px; border-radius: 5px; margin: 10px 0; }
        .readme pre { background: white; padding: 10px; border: 1px solid #ddd; border-radius: 3px; overflow-x: auto; }
    </style>
</head>
<body>
    <h1>📊 Analysis Results</h1>
    
    <div class="header">
        <h2>{{ results.name }}</h2>
        <p><strong>Repository:</strong> <a href="{{ results.url }}" target="_blank">{{ results.url }}</a></p>
        <p><strong>Primary Language:</strong> {{ results.primary_language or 'Unknown' }}</p>
        
        <div class="metrics">
            <div class="metric">
                <div class="metric-value">{{ "{:,}".format(results.stars) }}</div>
                <div class="metric-label">⭐ Stars</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "{:,}".format(results.forks) }}</div>
                <div class="metric-label">🍴 Forks</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "{:,}".format(results.file_count) }}</div>
                <div class="metric-label">📁 Files</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "{:,}".format(results.total_lines) }}</div>
                <div class="metric-label">📏 Lines</div>
            </div>
            <div class="metric">
                <div class="metric-value">{{ "{:.2f}".format(results.average_complexity) }}</div>
                <div class="metric-label">🔢 Avg Complexity</div>
            </div>
        </div>
    </div>
    
    {% if results.issues %}
    <div class="issues">
        <h3>⚠️ Issues Found</h3>
        {% for issue in results.issues %}
            <p><strong>{{ issue.type.title() }}:</strong> {{ issue.message }}</p>
        {% endfor %}
    </div>
    {% endif %}
    
    {% if results.suggestions %}
    <div class="suggestions">
        <h3>💡 Suggestions</h3>
        {% for suggestion in results.suggestions %}
            <p>• {{ suggestion }}</p>
        {% endfor %}
    </div>
    {% endif %}
    
    {% if results.dependencies %}
    <div class="dependencies">
        <h3>📦 Dependencies Found</h3>
        <p>{{ results.dependencies|length }} external dependencies detected:</p>
        <ul>
        {% for dep in results.dependencies[:10] %}
            <li>{{ dep }}</li>
        {% endfor %}
        </ul>
        {% if results.dependencies|length > 10 %}
            <p><em>... and {{ results.dependencies|length - 10 }} more</em></p>
        {% endif %}
    </div>
    {% endif %}
    
    {% if results.readme_content %}
    <div class="readme">
        <h3>📖 README Content</h3>
        <pre>{{ results.readme_content[:1000] }}{% if results.readme_content|length > 1000 %}...{% endif %}</pre>
    </div>
    {% endif %}
    
    <a href="/" class="back-link">← Back to Analyzer</a>
</body>
</html>''')
    
    click.echo(f"🌐 Starting web interface on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)