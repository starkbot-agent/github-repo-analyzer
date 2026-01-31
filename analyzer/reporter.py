"""
Report generation module for GitHub repository analyzer
"""

import json
import html
from datetime import datetime
from typing import Dict, List
from pathlib import Path

from tabulate import tabulate


class ReportGenerator:
    """Generate reports in various formats from analysis results"""
    
    def __init__(self):
        self.templates_dir = Path(__file__).parent / 'templates'
        self.templates_dir.mkdir(exist_ok=True)
    
    def generate_report(self, results: Dict, format: str, output_path: str) -> str:
        """Generate report in specified format"""
        if format == 'html':
            return self._generate_html_report(results, output_path)
        elif format == 'json':
            return self._generate_json_report(results, output_path)
        elif format == 'markdown':
            return self._generate_markdown_report(results, output_path)
        else:
            raise ValueError(f"Unsupported format: {format}")
    
    def _generate_html_report(self, results: Dict, output_path: str) -> str:
        """Generate HTML report"""
        html_template = self._get_html_template()
        
        # Prepare data for template
        template_data = {
            'repo_name': html.escape(results['name']),
            'repo_description': html.escape(results['description'] or 'No description provided'),
            'repo_url': html.escape(results['url']),
            'stars': results['stars'],
            'forks': results['forks'],
            'primary_language': results['primary_language'] or 'Unknown',
            'file_count': results['file_count'],
            'total_lines': results['total_lines'],
            'average_complexity': round(results['average_complexity'], 2),
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'issues': results['issues'],
            'suggestions': results['suggestions'],
            'dependencies': results['dependencies'][:20],  # Limit to first 20
            'structure': self._format_structure_html(results['structure']),
            'languages': self._format_languages_html(results['languages']),
            'readme_preview': self._format_readme_preview(results['readme_content']),
            'issues_count': len(results['issues']),
            'suggestions_count': len(results['suggestions']),
            'dependencies_count': len(results['dependencies'])
        }
        
        # Fill template
        html_content = html_template.format(**template_data)
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        return output_path
    
    def _generate_json_report(self, results: Dict, output_path: str) -> str:
        """Generate JSON report"""
        # Add metadata
        report_data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'analyzer_version': '1.0.0',
                'report_format': 'json'
            },
            'repository': {
                'name': results['name'],
                'description': results['description'],
                'url': results['url'],
                'stars': results['stars'],
                'forks': results['forks'],
                'primary_language': results['primary_language'],
                'languages': results['languages']
            },
            'analysis': {
                'file_count': results['file_count'],
                'total_lines': results['total_lines'],
                'average_complexity': results['average_complexity'],
                'dependencies': results['dependencies'],
                'structure': results['structure']
            },
            'insights': {
                'issues': results['issues'],
                'suggestions': results['suggestions'],
                'issues_count': len(results['issues']),
                'suggestions_count': len(results['suggestions'])
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return output_path
    
    def _generate_markdown_report(self, results: Dict, output_path: str) -> str:
        """Generate Markdown report"""
        markdown_content = f"""# Repository Analysis Report

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Repository Information

- **Name**: {results['name']}
- **Description**: {results['description'] or 'No description provided'}
- **URL**: {results['url']}
- **Stars**: {results['stars']:,}
- **Forks**: {results['forks']:,}
- **Primary Language**: {results['primary_language'] or 'Unknown'}

## Code Statistics

- **Files Analyzed**: {results['file_count']}
- **Total Lines of Code**: {results['total_lines']:,}
- **Average Complexity**: {results['average_complexity']:.2f}

## Languages Used

{self._format_languages_markdown(results['languages'])}

## Dependencies Found

{self._format_dependencies_markdown(results['dependencies'])}

## Issues Found ({len(results['issues'])})

{self._format_issues_markdown(results['issues'])}

## Suggestions ({len(results['suggestions'])})

{self._format_suggestions_markdown(results['suggestions'])}

## Repository Structure

```
{self._format_structure_text(results['structure'])}
```

## README Preview

{self._format_readme_markdown(results['readme_content'])}

---
*Generated by GitHub Repository Analyzer*
"""
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        return output_path
    
    def _get_html_template(self) -> str:
        """Get HTML report template"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>GitHub Repository Analysis - {repo_name}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f8f9fa;
        }}
        .container {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            padding: 30px;
            margin-bottom: 20px;
        }}
        h1, h2, h3 {{
            color: #2c3e50;
            margin-top: 0;
        }}
        .header {{
            text-align: center;
            border-bottom: 2px solid #3498db;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 6px;
            padding: 20px;
            text-align: center;
        }}
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
            color: #3498db;
            display: block;
        }}
        .stat-label {{
            color: #6c757d;
            font-size: 0.9em;
            margin-top: 5px;
        }}
        .issue {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 4px;
            padding: 15px;
            margin: 10px 0;
        }}
        .issue.severity-high {{
            background: #f8d7da;
            border-color: #f5c6cb;
        }}
        .issue.severity-medium {{
            background: #fff3cd;
            border-color: #ffeaa7;
        }}
        .issue.severity-low {{
            background: #d1ecf1;
            border-color: #bee5eb;
        }}
        .suggestion {{
            background: #d4edda;
            border: 1px solid #c3e6cb;
            border-radius: 4px;
            padding: 10px;
            margin: 5px 0;
        }}
        .structure {{
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 4px;
            padding: 15px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }}
        .readme-preview {{
            background: #f8f9fa;
            border: 1px solid #e9ecef;
            border-radius: 4px;
            padding: 15px;
            max-height: 300px;
            overflow-y: auto;
        }}
        .dependencies {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
        }}
        .dependency {{
            background: #e9ecef;
            padding: 5px 10px;
            border-radius: 4px;
            font-size: 0.9em;
        }}
        .language-bar {{
            display: flex;
            height: 20px;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
        }}
        .language-segment {{
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 0.8em;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            color: #6c757d;
            font-size: 0.9em;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #e9ecef;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 GitHub Repository Analysis</h1>
            <h2>{repo_name}</h2>
            <p>{repo_description}</p>
            <p><strong>Analysis Date:</strong> {analysis_date}</p>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <span class="stat-value">{stars:,}</span>
                <div class="stat-label">Stars</div>
            </div>
            <div class="stat-card">
                <span class="stat-value">{forks:,}</span>
                <div class="stat-label">Forks</div>
            </div>
            <div class="stat-card">
                <span class="stat-value">{file_count}</span>
                <div class="stat-label">Files</div>
            </div>
            <div class="stat-card">
                <span class="stat-value">{total_lines:,}</span>
                <div class="stat-label">Lines of Code</div>
            </div>
            <div class="stat-card">
                <span class="stat-value">{average_complexity}</span>
                <div class="stat-label">Avg Complexity</div>
            </div>
            <div class="stat-card">
                <span class="stat-value">{primary_language}</span>
                <div class="stat-label">Primary Language</div>
            </div>
        </div>
        
        <h3>📊 Languages Used</h3>
        {languages}
        
        <h3>📋 Issues Found ({issues_count})</h3>
        {issues}
        
        <h3>💡 Suggestions ({suggestions_count})</h3>
        {suggestions}
        
        <h3>📦 Dependencies ({dependencies_count})</h3>
        <div class="dependencies">
            {dependencies}
        </div>
        
        <h3>🏗️ Repository Structure</h3>
        <div class="structure">
            {structure}
        </div>
        
        <h3>📖 README Preview</h3>
        <div class="readme-preview">
            {readme_preview}
        </div>
    </div>
    
    <div class="footer">
        Generated by GitHub Repository Analyzer - Powered by AI
    </div>
</body>
</html>"""
    
    def _format_issues_html(self, issues: List[Dict]) -> str:
        """Format issues for HTML display"""
        if not issues:
            return '<p>✅ No major issues found!</p>'
        
        html_parts = []
        for issue in issues:
            severity = issue.get('severity', 'medium')
            html_parts.append(f'''
                <div class="issue severity-{severity}">
                    <strong>{issue['type'].title()}:</strong> {html.escape(issue['message'])}
                </div>
            ''')
        
        return '\n'.join(html_parts)
    
    def _format_suggestions_html(self, suggestions: List[str]) -> str:
        """Format suggestions for HTML display"""
        if not suggestions:
            return '<p>✅ No suggestions - repository looks great!</p>'
        
        html_parts = []
        for suggestion in suggestions:
            html_parts.append(f'''
                <div class="suggestion">
                    {html.escape(suggestion)}
                </div>
            ''')
        
        return '\n'.join(html_parts)
    
    def _format_structure_html(self, structure: Dict, indent: int = 0) -> str:
        """Format repository structure for HTML display"""
        if not structure:
            return '<p>No structure information available</p>'
        
        html_parts = []
        indent_str = '  ' * indent
        
        for name, content in sorted(structure.items()):
            if content == 'file':
                html_parts.append(f'{indent_str}📄 {html.escape(name)}')
            else:
                html_parts.append(f'{indent_str}📁 {html.escape(name)}/')
                html_parts.append(self._format_structure_html(content, indent + 1))
        
        return '\n'.join(html_parts)
    
    def _format_languages_html(self, languages: Dict) -> str:
        """Format languages for HTML display"""
        if not languages:
            return '<p>No language information available</p>'
        
        total_bytes = sum(languages.values())
        if total_bytes == 0:
            return '<p>No language information available</p>'
        
        # Generate color palette
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
        
        segments = []
        for i, (lang, bytes_count) in enumerate(sorted(languages.items(), key=lambda x: x[1], reverse=True)):
            percentage = (bytes_count / total_bytes) * 100
            color = colors[i % len(colors)]
            segments.append(f'''
                <div class="language-segment" style="width: {percentage}%; background-color: {color};" 
                     title="{lang}: {percentage:.1f}%">
                    {lang}
                </div>
            ''')
        
        return f'<div class="language-bar">{"".join(segments)}</div>'
    
    def _format_readme_preview(self, readme_content: Optional[str]) -> str:
        """Format README preview"""
        if not readme_content:
            return '<p>No README content available</p>'
        
        # Escape HTML and limit content
        preview = html.escape(readme_content[:1000])
        if len(readme_content) > 1000:
            preview += '...'
        
        return f'<pre>{preview}</pre>'
    
    def _format_dependencies_html(self, dependencies: List[str]) -> str:
        """Format dependencies for HTML display"""
        if not dependencies:
            return '<p>No dependencies found</p>'
        
        html_parts = []
        for dep in dependencies:
            html_parts.append(f'<div class="dependency">{html.escape(dep)}</div>')
        
        return '\n'.join(html_parts)
    
    def _format_languages_markdown(self, languages: Dict) -> str:
        """Format languages for Markdown display"""
        if not languages:
            return "No language information available"
        
        total_bytes = sum(languages.values())
        if total_bytes == 0:
            return "No language information available"
        
        lines = []
        for lang, bytes_count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
            percentage = (bytes_count / total_bytes) * 100
            lines.append(f"- **{lang}**: {percentage:.1f}% ({bytes_count:,} bytes)")
        
        return '\n'.join(lines)
    
    def _format_dependencies_markdown(self, dependencies: List[str]) -> str:
        """Format dependencies for Markdown display"""
        if not dependencies:
            return "No dependencies found"
        
        lines = []
        for dep in sorted(dependencies)[:20]:
            lines.append(f"- {dep}")
        
        if len(dependencies) > 20:
            lines.append(f"- ... and {len(dependencies) - 20} more")
        
        return '\n'.join(lines) if lines else "No dependencies found"
    
    def _format_issues_markdown(self, issues: List[Dict]) -> str:
        """Format issues for Markdown display"""
        if not issues:
            return "✅ No major issues found!"
        
        lines = []
        for issue in issues:
            severity = issue.get('severity', 'medium')
            emoji = {'high': '🔴', 'medium': '🟡', 'low': '🔵'}.get(severity, '⚪')
            lines.append(f"{emoji} **{issue['type'].title()}** ({severity}): {issue['message']}")
        
        return '\n'.join(lines)
    
    def _format_suggestions_markdown(self, suggestions: List[str]) -> str:
        """Format suggestions for Markdown display"""
        if not suggestions:
            return "✅ No suggestions - repository looks great!"
        
        lines = []
        for suggestion in suggestions:
            lines.append(f"💡 {suggestion}")
        
        return '\n'.join(lines)
    
    def _format_structure_text(self, structure: Dict, indent: int = 0) -> str:
        """Format repository structure as text"""
        if not structure:
            return "No structure information available"
        
        lines = []
        indent_str = '  ' * indent
        
        for name, content in sorted(structure.items()):
            if content == 'file':
                lines.append(f"{indent_str}📄 {name}")
            else:
                lines.append(f"{indent_str}📁 {name}/")
                lines.append(self._format_structure_text(content, indent + 1))
        
        return '\n'.join(lines)
    
    def _format_readme_markdown(self, readme_content: Optional[str]) -> str:
        """Format README for Markdown display"""
        if not readme_content:
            return "No README content available"
        
        preview = readme_content[:1000]
        if len(readme_content) > 1000:
            preview += "..."
        
        return f"```\n{preview}\n```"