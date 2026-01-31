"""
Command-line interface for GitHub Repository Analyzer
"""

import click
import json
import os
import sys
from pathlib import Path

from .analyzer import GitHubAnalyzer
from .reporter import ReportGenerator


@click.group()
@click.version_option(version="1.0.0", prog_name="github-analyzer")
def cli():
    """GitHub Repository Analyzer - AI-powered repository analysis and insights"""
    pass


@cli.command()
@click.argument('repo_url')
@click.option('--output', '-o', help='Output file path')
@click.option('--format', '-f', type=click.Choice(['html', 'json', 'markdown']), 
              default='html', help='Report format')
@click.option('--include-security', is_flag=True, 
              help='Include security analysis')
@click.option('--include-complexity', is_flag=True, default=True,
              help='Include code complexity analysis')
@click.option('--depth', '-d', type=int, default=3,
              help='Analysis depth (1-5)')
@click.option('--verbose', '-v', is_flag=True,
              help='Verbose output')
def analyze(repo_url, output, format, include_security, include_complexity, depth, verbose):
    """Analyze a GitHub repository and generate a report"""
    
    try:
        # Validate depth
        if not 1 <= depth <= 5:
            click.echo("Error: Depth must be between 1 and 5", err=True)
            sys.exit(1)
        
        if verbose:
            click.echo(f"🔍 Analyzing repository: {repo_url}")
            click.echo(f"📊 Format: {format.upper()}")
            click.echo(f"🔒 Security analysis: {'Yes' if include_security else 'No'}")
            click.echo(f"📈 Complexity analysis: {'Yes' if include_complexity else 'No'}")
            click.echo(f"📂 Analysis depth: {depth}")
        
        # Create analyzer
        analyzer = GitHubAnalyzer(
            include_security=include_security,
            include_complexity=include_complexity,
            depth=depth
        )
        
        # Analyze repository
        if verbose:
            click.echo("🚀 Starting analysis...")
        
        results = analyzer.analyze(repo_url)
        
        if verbose:
            click.echo(f"✅ Analysis complete!")
            click.echo(f"📁 Files analyzed: {results['file_count']}")
            click.echo(f"📏 Total lines: {results['total_lines']:,}")
            click.echo(f"⭐ Repository stars: {results['stars']:,}")
            click.echo(f"🔧 Issues found: {len(results['issues'])}")
            click.echo(f"💡 Suggestions: {len(results['suggestions'])}")
        
        # Generate report
        reporter = ReportGenerator()
        
        # Determine output file
        if not output:
            repo_name = results['name']
            output = f"{repo_name}_analysis.{format}"
        
        if verbose:
            click.echo(f"📝 Generating {format.upper()} report...")
        
        report_path = reporter.generate_report(results, format, output)
        
        if verbose:
            click.echo(f"✅ Report generated: {report_path}")
        
        # Summary output
        click.echo("\n" + "="*50)
        click.echo("📊 ANALYSIS SUMMARY")
        click.echo("="*50)
        click.echo(f"Repository: {results['name']}")
        click.echo(f"Description: {results['description'] or 'No description'}")
        click.echo(f"Primary Language: {results['primary_language'] or 'Unknown'}")
        click.echo(f"Files Analyzed: {results['file_count']}")
        click.echo(f"Lines of Code: {results['total_lines']:,}")
        click.echo(f"Average Complexity: {results['average_complexity']:.2f}")
        click.echo(f"GitHub Stars: {results['stars']:,}")
        click.echo(f"GitHub Forks: {results['forks']:,}")
        click.echo(f"Issues Found: {len(results['issues'])}")
        click.echo(f"Suggestions: {len(results['suggestions'])}")
        click.echo(f"Dependencies: {len(results['dependencies'])}")
        click.echo("="*50)
        click.echo(f"📄 Report saved to: {report_path}")
        
        # Show issues if any
        if results['issues']:
            click.echo("\n⚠️  ISSUES FOUND:")
            for issue in results['issues']:
                severity_emoji = {'high': '🔴', 'medium': '🟡', 'low': '🔵'}.get(issue.get('severity', 'medium'), '⚪')
                click.echo(f"{severity_emoji} {issue['type'].title()}: {issue['message']}")
        
        # Show suggestions if any
        if results['suggestions']:
            click.echo("\n💡 SUGGESTIONS:")
            for suggestion in results['suggestions']:
                click.echo(f"💡 {suggestion}")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        if verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option('--host', default='127.0.0.1', help='Host to bind to')
@click.option('--port', type=int, default=5000, help='Port to bind to')
@click.option('--debug', is_flag=True, help='Enable debug mode')
def web(host, port, debug):
    """Start the web interface"""
    try:
        from .web_server import start_web_server
        click.echo(f"🌐 Starting web server on http://{host}:{port}")
        start_web_server(host=host, port=port)
    except KeyboardInterrupt:
        click.echo("\n👋 Web server stopped")
    except Exception as e:
        click.echo(f"❌ Error starting web server: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
def list_examples():
    """List example repositories for analysis"""
    examples = [
        {"name": "Visual Studio Code", "url": "https://github.com/microsoft/vscode"},
        {"name": "React", "url": "https://github.com/facebook/react"},
        {"name": "Linux Kernel", "url": "https://github.com/torvalds/linux"},
        {"name": "Python", "url": "https://github.com/python/cpython"},
        {"name": "Node.js", "url": "https://github.com/nodejs/node"},
        {"name": "Go", "url": "https://github.com/golang/go"},
        {"name": "Rust", "url": "https://github.com/rust-lang/rust"},
        {"name": "TensorFlow", "url": "https://github.com/tensorflow/tensorflow"},
        {"name": "Django", "url": "https://github.com/django/django"},
        {"name": "Flask", "url": "https://github.com/pallets/flask"},
    ]
    
    click.echo("🌟 Example Repositories for Analysis:")
    click.echo("=" * 60)
    
    for i, example in enumerate(examples, 1):
        click.echo(f"{i:2d}. {example['name']}")
        click.echo(f"    {example['url']}")
        click.echo()
    
    click.echo("💡 Use: github-analyzer analyze <repository-url>")
    click.echo("   Example: github-analyzer analyze https://github.com/microsoft/vscode")


@cli.command()
@click.argument('input_file')
@click.option('--output', '-o', help='Output JSON file')
def process_batch(input_file, output):
    """Process multiple repositories from a JSON file"""
    try:
        # Load input file
        with open(input_file, 'r') as f:
            data = json.load(f)
        
        repositories = data.get('repositories', [])
        
        if not repositories:
            click.echo("❌ No repositories found in input file", err=True)
            sys.exit(1)
        
        click.echo(f"📋 Processing {len(repositories)} repositories...")
        
        results = []
        
        for i, repo_url in enumerate(repositories, 1):
            click.echo(f"🔍 Analyzing {i}/{len(repositories)}: {repo_url}")
            
            try:
                analyzer = GitHubAnalyzer()
                result = analyzer.analyze(repo_url)
                results.append({
                    'url': repo_url,
                    'status': 'success',
                    'result': result
                })
                click.echo(f"✅ Completed: {result['name']}")
            except Exception as e:
                results.append({
                    'url': repo_url,
                    'status': 'error',
                    'error': str(e)
                })
                click.echo(f"❌ Failed: {str(e)}")
        
        # Generate output
        output_data = {
            'batch_analysis': {
                'total_repositories': len(repositories),
                'successful': len([r for r in results if r['status'] == 'success']),
                'failed': len([r for r in results if r['status'] == 'error']),
                'timestamp': click.get_current_context().command.name,
                'results': results
            }
        }
        
        if output:
            with open(output, 'w') as f:
                json.dump(output_data, f, indent=2)
            click.echo(f"✅ Batch analysis complete. Results saved to: {output}")
        else:
            # Print summary
            successful = len([r for r in results if r['status'] == 'success'])
            failed = len([r for r in results if r['status'] == 'error'])
            
            click.echo("\n" + "="*50)
            click.echo("📊 BATCH ANALYSIS SUMMARY")
            click.echo("="*50)
            click.echo(f"Total repositories: {len(repositories)}")
            click.echo(f"Successful: {successful}")
            click.echo(f"Failed: {failed}")
            click.echo("="*50)
        
    except Exception as e:
        click.echo(f"❌ Error processing batch: {str(e)}", err=True)
        sys.exit(1)


def main():
    """Main entry point"""
    cli()


if __name__ == '__main__':
    main()