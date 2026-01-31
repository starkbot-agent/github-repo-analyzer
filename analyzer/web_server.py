"""
Web server module for GitHub Repository Analyzer
"""

import os
import json
from flask import Flask, render_template_string, request, jsonify, redirect, url_for
from threading import Thread
import webbrowser
import time

from .analyzer import GitHubAnalyzer
from .reporter import ReportGenerator

app = Flask(__name__)

# Global storage for analysis results
analysis_results = {}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitHub Repository Analyzer</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 40px;
        }
        
        .header h1 {
            font-size: 3em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .main-content {
            background: white;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            padding: 40px;
            margin-bottom: 20px;
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: #2c3e50;
        }
        
        input[type="text"], select {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid #e9ecef;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s ease;
        }
        
        input[type="text"]:focus, select:focus {
            outline: none;
            border-color: #3498db;
        }
        
        .checkbox-group {
            display: flex;
            gap: 20px;
            flex-wrap: wrap;
        }
        
        .checkbox-item {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        input[type="checkbox"] {
            width: 18px;
            height: 18px;
        }
        
        .btn {
            background: linear-gradient(135deg, #3498db, #2980b9);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
        }
        
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(52, 152, 219, 0.4);
        }
        
        .btn:disabled {
            background: #bdc3c7;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        
        .progress {
            display: none;
            margin: 20px 0;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            overflow: hidden;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #3498db, #2ecc71);
            border-radius: 4px;
            transition: width 0.3s ease;
            width: 0%;
        }
        
        .progress-text {
            text-align: center;
            margin-top: 10px;
            color: #6c757d;
            font-size: 14px;
        }
        
        .results {
            display: none;
            margin-top: 30px;
        }
        
        .result-card {
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 15px;
        }
        
        .result-title {
            font-size: 1.2em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 10px;
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }
        
        .stat-box {
            background: white;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 15px;
            text-align: center;
        }
        
        .stat-number {
            font-size: 1.8em;
            font-weight: bold;
            color: #3498db;
            display: block;
        }
        
        .stat-label {
            color: #6c757d;
            font-size: 0.9em;
            margin-top: 5px;
        }
        
        .alert {
            padding: 15px;
            border-radius: 8px;
            margin: 15px 0;
        }
        
        .alert-success {
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }
        
        .alert-error {
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }
        
        .alert-info {
            background: #d1ecf1;
            border: 1px solid #bee5eb;
            color: #0c5460;
        }
        
        .hidden {
            display: none;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
        }
        
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #3498db;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 20px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 GitHub Repository Analyzer</h1>
            <p>AI-powered repository analysis and insights</p>
        </div>
        
        <div class="main-content">
            <form id="analyzeForm">
                <div class="form-group">
                    <label for="repoUrl">GitHub Repository URL:</label>
                    <input type="text" id="repoUrl" name="repoUrl" 
                           placeholder="https://github.com/username/repository" required>
                </div>
                
                <div class="form-group">
                    <label>Analysis Options:</label>
                    <div class="checkbox-group">
                        <div class="checkbox-item">
                            <input type="checkbox" id="includeSecurity" name="includeSecurity">
                            <label for="includeSecurity">Include Security Analysis</label>
                        </div>
                        <div class="checkbox-item">
                            <input type="checkbox" id="includeComplexity" name="includeComplexity" checked>
                            <label for="includeComplexity">Include Code Complexity</label>
                        </div>
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="depth">Analysis Depth:</label>
                    <select id="depth" name="depth">
                        <option value="1">Shallow (1 level)</option>
                        <option value="2">Basic (2 levels)</option>
                        <option value="3" selected>Standard (3 levels)</option>
                        <option value="4">Deep (4 levels)</option>
                        <option value="5">Comprehensive (5 levels)</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="format">Report Format:</label>
                    <select id="format" name="format">
                        <option value="html" selected>HTML Report</option>
                        <option value="json">JSON Report</option>
                        <option value="markdown">Markdown Report</option>
                    </select>
                </div>
                
                <button type="submit" class="btn" id="analyzeBtn">
                    🔍 Analyze Repository
                </button>
            </form>
            
            <div class="progress" id="progress">
                <div class="progress-bar">
                    <div class="progress-fill" id="progressFill"></div>
                </div>
                <div class="progress-text" id="progressText">Initializing analysis...</div>
            </div>
            
            <div class="loading hidden" id="loading">
                <div class="spinner"></div>
                <p>Generating report...</p>
            </div>
            
            <div class="results" id="results">
                <div class="result-card">
                    <div class="result-title">Analysis Complete!</div>
                    <div id="resultContent"></div>
                    <div style="margin-top: 20px;">
                        <a href="#" class="btn" id="downloadBtn">📥 Download Report</a>
                        <button class="btn" onclick="location.reload()">🔄 Analyze Another</button>
                    </div>
                </div>
            </div>
            
            <div id="alerts"></div>
        </div>
    </div>

    <script>
        let currentReportData = null;
        
        document.getElementById('analyzeForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(e.target);
            const repoUrl = formData.get('repoUrl');
            const includeSecurity = formData.get('includeSecurity') === 'on';
            const includeComplexity = formData.get('includeComplexity') === 'on';
            const depth = parseInt(formData.get('depth'));
            const format = formData.get('format');
            
            // Validate URL
            if (!repoUrl.includes('github.com')) {
                showAlert('Please enter a valid GitHub repository URL', 'error');
                return;
            }
            
            // Show progress
            document.getElementById('analyzeBtn').disabled = true;
            document.getElementById('progress').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            
            try {
                // Start analysis
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        repo_url: repoUrl,
                        include_security: includeSecurity,
                        include_complexity: includeComplexity,
                        depth: depth,
                        format: format
                    })
                });
                
                if (!response.ok) {
                    throw new Error('Analysis failed');
                }
                
                const result = await response.json();
                currentReportData = result;
                
                // Show results
                displayResults(result);
                
            } catch (error) {
                showAlert('Analysis failed: ' + error.message, 'error');
            } finally {
                document.getElementById('analyzeBtn').disabled = false;
                document.getElementById('progress').style.display = 'none';
            }
        });
        
        function displayResults(result) {
            const resultContent = document.getElementById('resultContent');
            
            resultContent.innerHTML = `
                <div class="stats-grid">
                    <div class="stat-box">
                        <span class="stat-number">${result.file_count}</span>
                        <div class="stat-label">Files Analyzed</div>
                    </div>
                    <div class="stat-box">
                        <span class="stat-number">${result.total_lines.toLocaleString()}</span>
                        <div class="stat-label">Lines of Code</div>
                    </div>
                    <div class="stat-box">
                        <span class="stat-number">${result.stars.toLocaleString()}</span>
                        <div class="stat-label">GitHub Stars</div>
                    </div>
                    <div class="stat-box">
                        <span class="stat-number">${result.issues_count}</span>
                        <div class="stat-label">Issues Found</div>
                    </div>
                </div>
                <div style="margin-top: 20px;">
                    <p><strong>Repository:</strong> ${result.name}</p>
                    <p><strong>Primary Language:</strong> ${result.primary_language || 'Unknown'}</p>
                    <p><strong>Report ID:</strong> ${result.report_id}</p>
                </div>
            `;
            
            document.getElementById('results').style.display = 'block';
            document.getElementById('loading').classList.add('hidden');
        }
        
        document.getElementById('downloadBtn').addEventListener('click', function(e) {
            e.preventDefault();
            
            if (!currentReportData) {
                showAlert('No report available to download', 'error');
                return;
            }
            
            // Download the report
            window.open(`/api/download/${currentReportData.report_id}`, '_blank');
        });
        
        function showAlert(message, type) {
            const alertsContainer = document.getElementById('alerts');
            const alert = document.createElement('div');
            alert.className = `alert alert-${type}`;
            alert.textContent = message;
            
            alertsContainer.appendChild(alert);
            
            setTimeout(() => {
                alert.remove();
            }, 5000);
        }
        
        // Simulate progress updates
        function updateProgress(percent, message) {
            document.getElementById('progressFill').style.width = percent + '%';
            document.getElementById('progressText').textContent = message;
        }
    </script>
</body>
</html>
"""


def start_web_server(host='127.0.0.1', port=5000):
    """Start the web server"""
    print(f"Starting web server on http://{host}:{port}")
    
    # Open browser automatically in a separate thread
    def open_browser():
        time.sleep(1.5)  # Wait for server to start
        webbrowser.open(f'http://{host}:{port}')
    
    Thread(target=open_browser, daemon=True).start()
    
    app.run(host=host, port=port, debug=False)


@app.route('/')
def index():
    """Main page"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """Analyze repository endpoint"""
    try:
        data = request.get_json()
        repo_url = data.get('repo_url')
        include_security = data.get('include_security', False)
        include_complexity = data.get('include_complexity', True)
        depth = data.get('depth', 3)
        format = data.get('format', 'html')
        
        if not repo_url:
            return jsonify({'error': 'Repository URL is required'}), 400
        
        # Create analyzer
        analyzer = GitHubAnalyzer(
            include_security=include_security,
            include_complexity=include_complexity,
            depth=depth
        )
        
        # Analyze repository
        results = analyzer.analyze(repo_url)
        
        # Generate report
        reporter = ReportGenerator()
        import tempfile
        import uuid
        
        report_id = str(uuid.uuid4())
        temp_dir = tempfile.gettempdir()
        report_path = os.path.join(temp_dir, f'report_{report_id}.{format}')
        
        reporter.generate_report(results, format, report_path)
        
        # Store results for later download
        analysis_results[report_id] = {
            'report_path': report_path,
            'format': format,
            'results': results
        }
        
        return jsonify({
            'report_id': report_id,
            'name': results['name'],
            'file_count': results['file_count'],
            'total_lines': results['total_lines'],
            'stars': results['stars'],
            'primary_language': results['primary_language'],
            'issues_count': len(results['issues']),
            'suggestions_count': len(results['suggestions'])
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/<report_id>')
def download_report(report_id):
    """Download report endpoint"""
    if report_id not in analysis_results:
        return jsonify({'error': 'Report not found'}), 404
    
    report_data = analysis_results[report_id]
    report_path = report_data['report_path']
    format = report_data['format']
    
    if not os.path.exists(report_path):
        return jsonify({'error': 'Report file not found'}), 404
    
    # Determine MIME type
    mime_types = {
        'html': 'text/html',
        'json': 'application/json',
        'markdown': 'text/markdown'
    }
    
    from flask import send_file
    return send_file(
        report_path,
        mimetype=mime_types.get(format, 'application/octet-stream'),
        as_attachment=True,
        download_name=f'repository_analysis_{report_id}.{format}'
    )


@app.route('/api/examples')
def get_examples():
    """Get example repositories"""
    examples = [
        {"name": "Visual Studio Code", "url": "https://github.com/microsoft/vscode"},
        {"name": "React", "url": "https://github.com/facebook/react"},
        {"name": "Linux Kernel", "url": "https://github.com/torvalds/linux"},
        {"name": "Python", "url": "https://github.com/python/cpython"},
        {"name": "Node.js", "url": "https://github.com/nodejs/node"},
        {"name": "Go", "url": "https://github.com/golang/go"},
    ]
    
    return jsonify(examples)


if __name__ == '__main__':
    start_web_server()