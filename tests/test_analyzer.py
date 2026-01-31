"""
Tests for the GitHub Repository Analyzer
"""

import unittest
import json
import tempfile
import os
from unittest.mock import Mock, patch

from analyzer.analyzer import GitHubAnalyzer


class TestGitHubAnalyzer(unittest.TestCase):
    """Test cases for GitHubAnalyzer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.analyzer = GitHubAnalyzer()
    
    def test_parse_repo_url_valid(self):
        """Test parsing valid GitHub repository URLs"""
        test_cases = [
            ("https://github.com/user/repo", ("user", "repo")),
            ("https://github.com/user/repo/", ("user", "repo")),
            ("https://github.com/user/repo.git", ("user", "repo")),
            ("github.com/user/repo", ("user", "repo")),
        ]
        
        for url, expected in test_cases:
            with self.subTest(url=url):
                result = self.analyzer._parse_repo_url(url)
                self.assertEqual(result, expected)
    
    def test_parse_repo_url_invalid(self):
        """Test parsing invalid GitHub repository URLs"""
        invalid_urls = [
            "https://github.com/user",
            "https://github.com",
            "https://notgithub.com/user/repo",
            "invalid-url",
        ]
        
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    self.analyzer._parse_repo_url(url)
    
    def test_detect_language(self):
        """Test programming language detection from file extensions"""
        test_cases = [
            ("test.py", "python"),
            ("script.js", "javascript"),
            ("app.ts", "typescript"),
            ("Main.java", "java"),
            ("program.cpp", "cpp"),
            ("code.c", "c"),
            ("App.cs", "csharp"),
            ("main.go", "go"),
            ("lib.rs", "rust"),
            ("script.rb", "ruby"),
            ("index.php", "php"),
            ("App.swift", "swift"),
            ("Main.kt", "kotlin"),
            ("app.scala", "scala"),
            ("index.html", "html"),
            ("style.css", "css"),
            ("styles.scss", "scss"),
            ("query.sql", "sql"),
            ("script.sh", "shell"),
            ("batch.bat", "batch"),
            ("unknown.xyz", "unknown"),
        ]
        
        for filepath, expected in test_cases:
            with self.subTest(filepath=filepath):
                result = self.analyzer._detect_language(filepath)
                self.assertEqual(result, expected)
    
    def test_should_analyze_file(self):
        """Test file filtering logic"""
        # Files that should be analyzed
        code_files = [
            "main.py", "app.js", "script.ts", "Main.java", "program.cpp",
            "code.c", "App.cs", "main.go", "lib.rs", "script.rb",
            "index.php", "App.swift", "Main.kt", "app.scala",
            "index.html", "style.css", "styles.scss", "query.sql",
            "script.sh", "batch.bat"
        ]
        
        # Files that should be skipped
        skip_files = [
            "README.md", "LICENSE", "CONTRIBUTING.md", "package.json",
            "config.yaml", "data.xml", "image.png", "photo.jpg",
            "document.pdf", "node_modules/package.js", ".git/config",
            "__pycache__/file.pyc", "vendor/lib.php"
        ]
        
        for filepath in code_files:
            with self.subTest(filepath=filepath, expected=True):
                result = self.analyzer._should_analyze_file(filepath)
                self.assertTrue(result, f"Should analyze {filepath}")
        
        for filepath in skip_files:
            with self.subTest(filepath=filepath, expected=False):
                result = self.analyzer._should_analyze_file(filepath)
                self.assertFalse(result, f"Should skip {filepath}")
    
    def test_extract_dependencies_python(self):
        """Test dependency extraction from Python code"""
        python_code = """
import os
import sys
from datetime import datetime
from collections import defaultdict
import numpy as np
import pandas as pd
from flask import Flask
import custom_module
"""
        
        expected_deps = {
            'os', 'sys', 'datetime', 'collections', 'numpy', 
            'pandas', 'flask', 'custom_module'
        }
        
        result = self.analyzer._extract_dependencies(python_code, 'python')
        self.assertEqual(result, expected_deps)
    
    def test_extract_dependencies_javascript(self):
        """Test dependency extraction from JavaScript code"""
        js_code = """
const express = require('express');
const fs = require('fs');
import React from 'react';
import { Component } from 'react';
import axios from 'axios';
"""
        
        expected_deps = {'express', 'fs', 'react', 'axios'}
        
        result = self.analyzer._extract_dependencies(js_code, 'javascript')
        self.assertEqual(result, expected_deps)
    
    def test_generate_insights(self):
        """Test insight generation logic"""
        repo_data = {
            'name': 'test-repo',
            'description': 'A test repository',
            'language': 'Python'
        }
        
        # Test with small repository
        file_analysis_small = {
            'total_files': 10,
            'average_complexity': 5.0,
            'dependencies': ['flask', 'requests'],
            'files': [
                {'path': 'test.py', 'language': 'python'},
                {'path': 'README.md', 'language': 'unknown'}
            ]
        }
        
        insights = self.analyzer._generate_insights(repo_data, file_analysis_small)
        
        self.assertIn('issues', insights)
        self.assertIn('suggestions', insights)
        self.assertIsInstance(insights['issues'], list)
        self.assertIsInstance(insights['suggestions'], list)
        
        # Test with large repository
        file_analysis_large = {
            'total_files': 1500,
            'average_complexity': 15.0,
            'dependencies': list(range(100)),  # Many dependencies
            'files': [
                {'path': 'test.py', 'language': 'python'},
                {'path': 'another.py', 'language': 'python'}
            ]
        }
        
        insights_large = self.analyzer._generate_insights(repo_data, file_analysis_large)
        
        # Should have issues for large repo and high complexity
        self.assertGreater(len(insights_large['issues']), 0)
    
    @patch('requests.Session.get')
    def test_get_repo_data_success(self, mock_get):
        """Test successful repository data retrieval"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'test-repo',
            'description': 'Test repository',
            'stargazers_count': 100,
            'forks_count': 20,
            'language': 'Python'
        }
        mock_get.return_value = mock_response
        
        result = self.analyzer._get_repo_data('testuser', 'test-repo')
        
        self.assertEqual(result['name'], 'test-repo')
        self.assertEqual(result['stargazers_count'], 100)
        mock_get.assert_called_once()
    
    @patch('requests.Session.get')
    def test_get_repo_data_failure(self, mock_get):
        """Test failed repository data retrieval"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception):
            self.analyzer._get_repo_data('testuser', 'nonexistent-repo')
    
    def test_complexity_distribution(self):
        """Test complexity distribution calculation"""
        # Mock complexity blocks
        class MockBlock:
            def __init__(self, complexity):
                self.complexity = complexity
        
        blocks = [
            MockBlock(3),  # low
            MockBlock(7),  # medium
            MockBlock(12), # high
            MockBlock(2),  # low
            MockBlock(8),  # medium
            MockBlock(15), # high
        ]
        
        distribution = self.analyzer._get_complexity_distribution(blocks)
        
        self.assertEqual(distribution['low'], 2)
        self.assertEqual(distribution['medium'], 2)
        self.assertEqual(distribution['high'], 2)
    
    def test_update_structure(self):
        """Test repository structure building"""
        structure = {}
        
        # Add some files
        self.analyzer._update_structure(structure, 'src/main.py')
        self.analyzer._update_structure(structure, 'src/utils/helper.py')
        self.analyzer._update_structure(structure, 'tests/test_main.py')
        self.analyzer._update_structure(structure, 'README.md')
        
        # Verify structure
        self.assertIn('src', structure)
        self.assertIn('tests', structure)
        self.assertIn('README.md', structure)
        self.assertIn('main.py', structure['src'])
        self.assertIn('utils', structure['src'])
        self.assertIn('helper.py', structure['src']['utils'])
        self.assertIn('test_main.py', structure['tests'])


class TestReportGenerator(unittest.TestCase):
    """Test cases for ReportGenerator class"""
    
    def setUp(self):
        """Set up test fixtures"""
        from analyzer.reporter import ReportGenerator
        self.reporter = ReportGenerator()
    
    def test_html_template_generation(self):
        """Test HTML template contains expected elements"""
        template = self.reporter._get_html_template()
        
        # Check for essential HTML elements
        self.assertIn('<!DOCTYPE html>', template)
        self.assertIn('<title>', template)
        self.assertIn('GitHub Repository Analysis', template)
        self.assertIn('{repo_name}', template)
        self.assertIn('{issues}', template)
        self.assertIn('{suggestions}', template)
    
    def test_markdown_report_generation(self):
        """Test Markdown report generation"""
        test_results = {
            'name': 'test-repo',
            'description': 'A test repository',
            'url': 'https://github.com/test/test-repo',
            'stars': 100,
            'forks': 20,
            'primary_language': 'Python',
            'file_count': 10,
            'total_lines': 500,
            'average_complexity': 5.5,
            'issues': [
                {
                    'type': 'documentation',
                    'severity': 'high',
                    'message': 'Missing README'
                }
            ],
            'suggestions': ['Add README file'],
            'dependencies': ['flask', 'requests'],
            'structure': {'src': {'main.py': 'file'}},
            'languages': {'Python': 1000},
            'readme_content': None
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            report_path = f.name
        
        try:
            result_path = self.reporter.generate_report(test_results, 'markdown', report_path)
            
            self.assertEqual(result_path, report_path)
            self.assertTrue(os.path.exists(report_path))
            
            # Read and verify content
            with open(report_path, 'r') as f:
                content = f.read()
            
            self.assertIn('# Repository Analysis Report', content)
            self.assertIn('test-repo', content)
            self.assertIn('Python', content)
            self.assertIn('Missing README', content)
            
        finally:
            if os.path.exists(report_path):
                os.unlink(report_path)
    
    def test_json_report_generation(self):
        """Test JSON report generation"""
        test_results = {
            'name': 'test-repo',
            'description': 'A test repository',
            'url': 'https://github.com/test/test-repo',
            'stars': 100,
            'forks': 20,
            'primary_language': 'Python',
            'file_count': 10,
            'total_lines': 500,
            'average_complexity': 5.5,
            'issues': [],
            'suggestions': [],
            'dependencies': [],
            'structure': {},
            'languages': {},
            'readme_content': None
        }
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            report_path = f.name
        
        try:
            result_path = self.reporter.generate_report(test_results, 'json', report_path)
            
            self.assertEqual(result_path, report_path)
            self.assertTrue(os.path.exists(report_path))
            
            # Parse and verify JSON
            with open(report_path, 'r') as f:
                data = json.load(f)
            
            self.assertIn('metadata', data)
            self.assertIn('repository', data)
            self.assertIn('analysis', data)
            self.assertIn('insights', data)
            self.assertEqual(data['repository']['name'], 'test-repo')
            
        finally:
            if os.path.exists(report_path):
                os.unlink(report_path)


if __name__ == '__main__':
    unittest.main()