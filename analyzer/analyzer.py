"""
Core analyzer module for GitHub repositories
"""

import requests
import base64
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Callable
from urllib.parse import urlparse

from radon.complexity import cc_visit
from radon.metrics import mi_visit
import bandit
from bandit.core import manager as bandit_manager


class GitHubAnalyzer:
    """Main analyzer class for GitHub repositories"""
    
    def __init__(self, include_security: bool = False, include_complexity: bool = True, depth: int = 3):
        self.include_security = include_security
        self.include_complexity = include_complexity
        self.depth = depth
        self.github_api_base = "https://api.github.com"
        self.session = requests.Session()
        
    def analyze(self, repo_url: str, progress_callback: Optional[Callable] = None) -> Dict:
        """Main analysis function"""
        owner, repo = self._parse_repo_url(repo_url)
        
        # Get repository metadata
        repo_data = self._get_repo_data(owner, repo)
        if progress_callback:
            progress_callback(10)
            
        # Get repository contents
        contents = self._get_repo_contents(owner, repo)
        if progress_callback:
            progress_callback(30)
            
        # Analyze files
        file_analysis = self._analyze_files(contents, owner, repo)
        if progress_callback:
            progress_callback(60)
            
        # Generate insights and suggestions
        insights = self._generate_insights(repo_data, file_analysis)
        if progress_callback:
            progress_callback(80)
            
        # Security analysis (if enabled)
        security_issues = []
        if self.include_security:
            security_issues = self._security_analysis(file_analysis)
            
        # Generate final report
        report = {
            'name': repo_data['name'],
            'description': repo_data['description'],
            'url': repo_url,
            'stars': repo_data['stargazers_count'],
            'forks': repo_data['forks_count'],
            'primary_language': repo_data['language'],
            'languages': self._get_languages(owner, repo),
            'file_count': len(file_analysis['files']),
            'total_lines': sum(f['lines'] for f in file_analysis['files']),
            'average_complexity': file_analysis['average_complexity'],
            'issues': insights['issues'] + security_issues,
            'suggestions': insights['suggestions'],
            'structure': file_analysis['structure'],
            'dependencies': file_analysis['dependencies'],
            'readme_content': self._get_readme_content(contents)
        }
        
        if progress_callback:
            progress_callback(100)
            
        return report
    
    def _parse_repo_url(self, url: str) -> tuple:
        """Extract owner and repo name from GitHub URL"""
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        if len(path_parts) < 2:
            raise ValueError("Invalid GitHub repository URL")
            
        return path_parts[0], path_parts[1]
    
    def _get_repo_data(self, owner: str, repo: str) -> Dict:
        """Get repository metadata from GitHub API"""
        url = f"{self.github_api_base}/repos/{owner}/{repo}"
        response = self.session.get(url)
        
        if response.status_code != 200:
            raise Exception(f"Failed to fetch repository data: {response.status_code}")
            
        return response.json()
    
    def _get_languages(self, owner: str, repo: str) -> Dict:
        """Get repository languages from GitHub API"""
        url = f"{self.github_api_base}/repos/{owner}/{repo}/languages"
        response = self.session.get(url)
        
        if response.status_code == 200:
            return response.json()
        return {}
    
    def _get_repo_contents(self, owner: str, repo: str, path: str = "") -> List[Dict]:
        """Get repository contents recursively"""
        url = f"{self.github_api_base}/repos/{owner}/{repo}/contents/{path}"
        response = self.session.get(url)
        
        if response.status_code != 200:
            raise Exception(f"Failed to fetch repository contents: {response.status_code}")
            
        contents = response.json()
        if not isinstance(contents, list):
            contents = [contents]
            
        result = []
        for item in contents:
            if item['type'] == 'file' and self._should_analyze_file(item['path']):
                result.append(item)
            elif item['type'] == 'dir' and self._should_analyze_directory(item['path']):
                # Recursively get directory contents (with depth limit)
                if path.count('/') < self.depth:
                    result.extend(self._get_repo_contents(owner, repo, item['path']))
                    
        return result
    
    def _should_analyze_file(self, filepath: str) -> bool:
        """Determine if a file should be analyzed"""
        # Skip common non-code files
        skip_patterns = [
            r'\.(md|txt|rst|json|yaml|yml|xml|csv|tsv)$',
            r'^(LICENSE|README|CONTRIBUTING|CHANGELOG|AUTHORS|COPYING)',
            r'\.(png|jpg|jpeg|gif|svg|ico|pdf|doc|xls)$',
            r'^(node_modules|vendor|\.git|__pycache__|\.pytest_cache)',
        ]
        
        for pattern in skip_patterns:
            if re.search(pattern, filepath, re.IGNORECASE):
                return False
                
        # Include common code files
        code_extensions = [
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h',
            '.cs', '.go', '.rs', '.rb', '.php', '.swift', '.kt', '.scala',
            '.html', '.css', '.scss', '.sass', '.less', '.sql', '.sh', '.bat'
        ]
        
        return any(filepath.endswith(ext) for ext in code_extensions)
    
    def _should_analyze_directory(self, dirpath: str) -> bool:
        """Determine if a directory should be analyzed"""
        skip_dirs = [
            'node_modules', 'vendor', '.git', '__pycache__', '.pytest_cache',
            'dist', 'build', 'target', '.next', '.nuxt', 'coverage', 'docs'
        ]
        
        return not any(skip_dir in dirpath for skip_dir in skip_dirs)
    
    def _analyze_files(self, contents: List[Dict], owner: str, repo: str) -> Dict:
        """Analyze repository files"""
        files_data = []
        total_complexity = 0
        dependencies = set()
        structure = {}
        
        for item in contents:
            try:
                # Get file content
                content = self._get_file_content(item['download_url'])
                if not content:
                    continue
                    
                # Basic file analysis
                lines = content.count('\n') + 1
                file_info = {
                    'path': item['path'],
                    'size': item['size'],
                    'lines': lines,
                    'language': self._detect_language(item['path']),
                    'content': content[:1000]  # Limit content for analysis
                }
                
                # Code complexity analysis
                if self.include_complexity and file_info['language'] in ['python', 'javascript', 'typescript']:
                    try:
                        complexity = self._analyze_complexity(content, file_info['language'])
                        file_info['complexity'] = complexity
                        total_complexity += complexity.get('average_complexity', 0)
                    except Exception as e:
                        file_info['complexity'] = {'error': str(e)}
                
                # Dependency analysis
                file_deps = self._extract_dependencies(content, file_info['language'])
                dependencies.update(file_deps)
                file_info['dependencies'] = list(file_deps)
                
                files_data.append(file_info)
                
                # Build structure
                self._update_structure(structure, item['path'])
                
            except Exception as e:
                continue  # Skip files that can't be analyzed
        
        return {
            'files': files_data,
            'total_files': len(files_data),
            'average_complexity': total_complexity / max(len(files_data), 1),
            'dependencies': list(dependencies),
            'structure': structure
        }
    
    def _get_file_content(self, download_url: str) -> Optional[str]:
        """Get file content from download URL"""
        try:
            response = self.session.get(download_url)
            if response.status_code == 200:
                return response.text
        except Exception:
            pass
        return None
    
    def _detect_language(self, filepath: str) -> str:
        """Detect programming language from file extension"""
        extension_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.jsx': 'javascript',
            '.tsx': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.h': 'c',
            '.cs': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.rb': 'ruby',
            '.php': 'php',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala',
            '.html': 'html',
            '.css': 'css',
            '.scss': 'scss',
            '.sass': 'sass',
            '.less': 'less',
            '.sql': 'sql',
            '.sh': 'shell',
            '.bat': 'batch'
        }
        
        _, ext = os.path.splitext(filepath.lower())
        return extension_map.get(ext, 'unknown')
    
    def _analyze_complexity(self, content: str, language: str) -> Dict:
        """Analyze code complexity using radon"""
        try:
            if language == 'python':
                # Cyclomatic complexity
                complexity_blocks = cc_visit(content)
                avg_complexity = sum(block.complexity for block in complexity_blocks) / max(len(complexity_blocks), 1)
                
                # Maintainability index
                mi_score = mi_visit(content, True)
                
                return {
                    'average_complexity': avg_complexity,
                    'blocks_analyzed': len(complexity_blocks),
                    'maintainability_index': mi_score,
                    'complexity_distribution': self._get_complexity_distribution(complexity_blocks)
                }
            else:
                return {'error': 'Complexity analysis not supported for this language'}
        except Exception as e:
            return {'error': str(e)}
    
    def _get_complexity_distribution(self, complexity_blocks) -> Dict:
        """Get complexity distribution"""
        distribution = {'low': 0, 'medium': 0, 'high': 0}
        
        for block in complexity_blocks:
            if block.complexity <= 5:
                distribution['low'] += 1
            elif block.complexity <= 10:
                distribution['medium'] += 1
            else:
                distribution['high'] += 1
                
        return distribution
    
    def _extract_dependencies(self, content: str, language: str) -> set:
        """Extract dependencies from code"""
        dependencies = set()
        
        if language == 'python':
            # Import statements
            import_pattern = r'^(?:import|from)\s+([a-zA-Z_][a-zA-Z0-9_]*)'
            for line in content.split('\n'):
                match = re.match(import_pattern, line.strip())
                if match:
                    dependencies.add(match.group(1))
                    
        elif language in ['javascript', 'typescript']:
            # Require statements
            require_pattern = r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)'
            dependencies.update(re.findall(require_pattern, content))
            
            # Import statements
            import_pattern = r'import\s+(?:.*from\s+)?[\'"]([^\'"]+)[\'"]'
            dependencies.update(re.findall(import_pattern, content))
            
        return dependencies
    
    def _update_structure(self, structure: Dict, filepath: str):
        """Update repository structure representation"""
        parts = Path(filepath).parts
        current = structure
        
        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            current = current[part]
        
        current[parts[-1]] = 'file'
    
    def _get_readme_content(self, contents: List[Dict]) -> Optional[str]:
        """Extract README content"""
        for item in contents:
            if 'readme' in item['path'].lower() and item['path'].endswith('.md'):
                content = self._get_file_content(item['download_url'])
                return content[:2000] if content else None
        return None
    
    def _generate_insights(self, repo_data: Dict, file_analysis: Dict) -> Dict:
        """Generate insights and suggestions based on analysis"""
        issues = []
        suggestions = []
        
        # Check repository size
        if file_analysis['total_files'] > 1000:
            issues.append({
                'type': 'size',
                'severity': 'medium',
                'message': f"Large repository with {file_analysis['total_files']} files - consider modularization"
            })
        
        # Check for README
        if not repo_data.get('description') and not repo_data.get('readme'):
            issues.append({
                'type': 'documentation',
                'severity': 'high',
                'message': 'Repository lacks proper documentation (README and description)'
            })
            suggestions.append('Add a comprehensive README.md with project description, installation, and usage instructions')
        
        # Check for common files
        common_files = ['README.md', 'LICENSE', '.gitignore']
        for file in common_files:
            if not any(f['path'].lower() == file.lower() for f in file_analysis['files']):
                suggestions.append(f'Consider adding {file} to improve repository quality')
        
        # Check complexity
        if file_analysis['average_complexity'] > 10:
            issues.append({
                'type': 'complexity',
                'severity': 'medium',
                'message': f'High average code complexity ({file_analysis["average_complexity"]:.1f}) - consider refactoring'
            })
            suggestions.append('Review and refactor complex functions to improve maintainability')
        
        # Check for testing
        test_files = [f for f in file_analysis['files'] if 'test' in f['path'].lower()]
        if len(test_files) < 3:
            suggestions.append('Consider adding more comprehensive tests to improve code reliability')
        
        # Check dependencies
        if len(file_analysis['dependencies']) > 50:
            issues.append({
                'type': 'dependencies',
                'severity': 'low',
                'message': f'Large number of dependencies ({len(file_analysis["dependencies"])}) - review for unused dependencies'
            })
        
        return {
            'issues': issues,
            'suggestions': suggestions
        }
    
    def _security_analysis(self, file_analysis: Dict) -> List[Dict]:
        """Perform security analysis using bandit"""
        security_issues = []
        
        for file_info in file_analysis['files']:
            if file_info['language'] == 'python':
                try:
                    # Create a temporary file for bandit analysis
                    import tempfile
                    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                        f.write(file_info['content'])
                        temp_file = f.name
                    
                    # Run bandit analysis
                    b_mgr = bandit_manager.BanditManager({}, 'file')
                    b_mgr.discover_files([temp_file])
                    b_mgr.run_tests()
                    
                    for issue in b_mgr.get_issue_list():
                        security_issues.append({
                            'type': 'security',
                            'severity': issue.severity.lower(),
                            'message': f"Security issue in {file_info['path']}: {issue.text}",
                            'file': file_info['path'],
                            'line': issue.lineno
                        })
                    
                    # Clean up
                    os.unlink(temp_file)
                    
                except Exception as e:
                    continue  # Skip files that can't be analyzed
        
        return security_issues