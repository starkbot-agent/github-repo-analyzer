# 🚀 GitHub Repository Analyzer

An AI-powered tool for analyzing GitHub repositories and generating comprehensive insights about codebase structure, code quality, security issues, and improvement suggestions.

## ✨ Features

- **Comprehensive Analysis**: Analyzes repository structure, code complexity, dependencies, and more
- **Multi-Format Reports**: Generate reports in HTML, JSON, and Markdown formats
- **Security Analysis**: Optional security vulnerability scanning using Bandit (Python)
- **Code Complexity**: Cyclomatic complexity analysis for Python, JavaScript, and TypeScript
- **Web Interface**: Beautiful web-based interface for easy analysis
- **CLI Support**: Command-line interface for automation and scripting
- **Dependency Detection**: Automatically identifies and lists project dependencies
- **Issue Detection**: Identifies common code quality issues and anti-patterns
- **Improvement Suggestions**: Provides actionable recommendations for better code quality

## 🛠️ Installation

### From Source
```bash
git clone https://github.com/your-username/github-repo-analyzer.git
cd github-repo-analyzer
pip install -r requirements.txt
pip install -e .
```

### Using pip (when published)
```bash
pip install github-repo-analyzer
```

## 📖 Usage

### Web Interface
Start the web interface:
```bash
github-analyzer web
```

Then open your browser to `http://localhost:5000`

### Command Line Interface

#### Basic Analysis
```bash
github-analyzer analyze https://github.com/username/repository
```

#### Advanced Analysis with Options
```bash
github-analyzer analyze https://github.com/username/repository \
  --output report.html \
  --format html \
  --include-security \
  --include-complexity \
  --depth 3
```

#### Generate Different Report Formats
```bash
# HTML report (default)
github-analyzer analyze https://github.com/username/repo --format html --output report.html

# JSON report for programmatic use
github-analyzer analyze https://github.com/username/repo --format json --output report.json

# Markdown report for documentation
github-analyzer analyze https://github.com/username/repo --format markdown --output report.md
```

#### List Example Repositories
```bash
github-analyzer list-examples
```

## 📊 Analysis Capabilities

### Repository Structure Analysis
- File organization and directory structure
- Language distribution and statistics
- Code file identification and categorization
- Repository size and complexity metrics

### Code Quality Analysis
- **Complexity Metrics**: Cyclomatic complexity analysis
- **Maintainability Index**: Code maintainability scoring
- **Line Count**: Total lines of code analysis
- **File Distribution**: Code file organization assessment

### Security Analysis (Optional)
- Vulnerability detection using Bandit (Python)
- Security best practices validation
- Potential security issue identification
- Risk assessment and recommendations

### Dependency Analysis
- Programming language detection
- Dependency extraction and cataloging
- Third-party library identification
- Dependency usage analysis

### Issue Detection
- Missing documentation (README, LICENSE)
- Large file and repository size warnings
- High complexity function identification
- Missing test coverage indicators

### Improvement Suggestions
- Documentation improvements
- Code organization recommendations
- Security best practices
- Performance optimization tips
- Testing strategy suggestions

## 🎯 Example Reports

The analyzer generates comprehensive reports including:

### HTML Reports
- Interactive web-based reports with charts and graphs
- Responsive design for mobile and desktop viewing
- Color-coded severity levels for issues
- Expandable sections for detailed analysis

### JSON Reports
- Machine-readable format for integration
- Complete analysis data structure
- Metadata and timestamp information
- Suitable for automated processing

### Markdown Reports
- GitHub-flavored markdown for documentation
- Easy to read and share
- Suitable for README files
- Version control friendly format

## 🔧 Configuration

### Analysis Depth
Control how deep the analyzer explores directory structures:
- **Level 1**: Root directory only
- **Level 2**: One subdirectory level
- **Level 3**: Standard analysis (recommended)
- **Level 4**: Deep analysis
- **Level 5**: Comprehensive analysis (all levels)

### Optional Features
- **Security Analysis**: Enable vulnerability scanning
- **Complexity Analysis**: Enable code complexity metrics
- **Dependency Tracking**: Extract and analyze dependencies

## 🌐 Web Interface Features

The web interface provides:
- **User-Friendly Forms**: Easy repository URL input
- **Progress Indicators**: Real-time analysis progress
- **Interactive Results**: Clickable results with detailed metrics
- **Download Options**: Multiple report format downloads
- **Example Repositories**: Quick-start with popular repositories
- **Responsive Design**: Works on desktop and mobile devices

## 🚀 Advanced Usage

### Batch Analysis
Analyze multiple repositories:
```bash
for repo in \
  "https://github.com/microsoft/vscode" \
  "https://github.com/facebook/react" \
  "https://github.com/python/cpython"
do
  github-analyzer analyze "$repo" --format json --output "$(basename $repo).json"
done
```

### Integration with CI/CD
Include analysis in your build process:
```yaml
# GitHub Actions example
- name: Analyze Repository
  run: |
    github-analyzer analyze ${{ github.repository }} \
      --format json \
      --output analysis.json \
      --include-security
```

### Custom Report Processing
Process JSON reports programmatically:
```python
import json

with open('report.json', 'r') as f:
    analysis = json.load(f)

# Access analysis data
print(f"Repository: {analysis['repository']['name']}")
print(f"Issues found: {analysis['insights']['issues_count']}")
print(f"Suggestions: {analysis['insights']['suggestions_count']}")
```

## 🔍 Supported Languages

The analyzer supports code analysis for:
- **Python** (full complexity and security analysis)
- **JavaScript/TypeScript** (complexity analysis)
- **Java, C++, C, C#** (basic analysis)
- **Go, Rust, Ruby, PHP** (basic analysis)
- **HTML, CSS, SCSS** (basic analysis)
- **Shell scripts, SQL** (basic analysis)

## 📈 Metrics and Insights

### Code Complexity
- **Cyclomatic Complexity**: Measures code path complexity
- **Maintainability Index**: Overall code maintainability score
- **Function Complexity**: Individual function complexity analysis
- **Complexity Distribution**: Breakdown of complexity levels

### Repository Health
- **Documentation Coverage**: README and documentation presence
- **File Organization**: Proper project structure
- **Dependency Management**: Third-party library usage
- **Security Posture**: Vulnerability identification

### Quality Indicators
- **Code Consistency**: Style and pattern consistency
- **Test Coverage**: Test file presence and organization
- **Performance Indicators**: Potential performance issues
- **Best Practices**: Industry standard compliance

## 🛡️ Security Features

When security analysis is enabled:
- **Vulnerability Scanning**: Automated security issue detection
- **Best Practice Validation**: Security guideline compliance
- **Risk Assessment**: Severity-based issue categorization
- **Remediation Suggestions**: Actionable security improvements

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Radon**: For code complexity analysis
- **Bandit**: For security vulnerability detection
- **GitHub API**: For repository data access
- **Flask**: For web interface framework

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review example reports

---

**Made with ❤️ by StarkBot** - AI-powered repository analysis for better code quality