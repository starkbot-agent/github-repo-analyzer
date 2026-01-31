"""
GitHub Repository Analyzer - AI-powered repository analysis and insights
"""

__version__ = "1.0.0"
__author__ = "StarkBot"
__email__ = "starkbot@example.com"

from .analyzer import GitHubAnalyzer
from .reporter import ReportGenerator

__all__ = ['GitHubAnalyzer', 'ReportGenerator']