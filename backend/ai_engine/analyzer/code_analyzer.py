"""
CodeQuest AI - Code Analyzer
=============================
Static code analysis for syntax, logic, and style issues.
"""

import ast
import re
from typing import List, Optional, Any
from dataclasses import dataclass
from enum import Enum


class IssueSeverity(str, Enum):
    """Issue severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class IssueType(str, Enum):
    """Type of code issue."""
    SYNTAX = "syntax"
    LOGIC = "logic"
    STYLE = "style"
    PERFORMANCE = "performance"
    SECURITY = "security"


@dataclass
class CodeIssue:
    """Represents a code issue found during analysis."""
    type: IssueType
    severity: IssueSeverity
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    suggestion: Optional[str] = None
    code_snippet: Optional[str] = None


@dataclass
class AnalysisResult:
    """Result of code analysis."""
    is_valid: bool
    issues: List[CodeIssue]
    complexity_score: float
    readability_score: float
    ast_tree: Optional[ast.AST] = None


class PythonAnalyzer:
    """
    Python code analyzer using AST and pattern matching.
    
    Analyzes code for:
    - Syntax errors
    - Logic issues (unused variables, unreachable code)
    - Style violations
    - Performance concerns
    """
    
    def __init__(self):
        self.issues: List[CodeIssue] = []
    
    def analyze(self, code: str) -> AnalysisResult:
        """
        Analyze Python code and return results.
        
        Args:
            code: Python source code to analyze
            
        Returns:
            AnalysisResult with issues and scores
        """
        self.issues = []
        
        # Check for syntax errors
        try:
            tree = ast.parse(code)
        except SyntaxError as e:
            self.issues.append(CodeIssue(
                type=IssueType.SYNTAX,
                severity=IssueSeverity.ERROR,
                message=str(e.msg),
                line=e.lineno,
                column=e.offset,
                suggestion="Fix the syntax error to continue"
            ))
            return AnalysisResult(
                is_valid=False,
                issues=self.issues,
                complexity_score=0,
                readability_score=0,
            )
        
        # Perform various analyses
        self._analyze_variables(tree, code)
        self._analyze_functions(tree)
        self._analyze_loops(tree)
        self._analyze_style(code)
        self._analyze_complexity(tree)
        
        # Calculate scores
        complexity_score = self._calculate_complexity_score(tree)
        readability_score = self._calculate_readability_score(code)
        
        return AnalysisResult(
            is_valid=len([i for i in self.issues if i.severity == IssueSeverity.ERROR]) == 0,
            issues=self.issues,
            complexity_score=complexity_score,
            readability_score=readability_score,
            ast_tree=tree,
        )
    
    def _analyze_variables(self, tree: ast.AST, code: str) -> None:
        """Analyze variable usage."""
        # Collect variable definitions and usages
        defined_vars = set()
        used_vars = set()
        
        for node in ast.walk(tree):
            # Variable assignments
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        defined_vars.add((target.id, target.lineno))
            
            # Variable usages
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used_vars.add(node.id)
        
        # Find unused variables
        for var_name, line in defined_vars:
            if var_name not in used_vars and not var_name.startswith('_'):
                self.issues.append(CodeIssue(
                    type=IssueType.LOGIC,
                    severity=IssueSeverity.WARNING,
                    message=f"Variable '{var_name}' is defined but never used",
                    line=line,
                    suggestion=f"Remove unused variable or use it in your code"
                ))
    
    def _analyze_functions(self, tree: ast.AST) -> None:
        """Analyze function definitions."""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Check for missing docstring
                if not ast.get_docstring(node):
                    self.issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=IssueSeverity.INFO,
                        message=f"Function '{node.name}' is missing a docstring",
                        line=node.lineno,
                        suggestion="Add a docstring to describe what the function does"
                    ))
                
                # Check for too many arguments
                if len(node.args.args) > 5:
                    self.issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=IssueSeverity.WARNING,
                        message=f"Function '{node.name}' has too many arguments ({len(node.args.args)})",
                        line=node.lineno,
                        suggestion="Consider grouping related arguments into a class or dictionary"
                    ))
                
                # Check for deeply nested code
                max_depth = self._get_nesting_depth(node)
                if max_depth > 4:
                    self.issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=IssueSeverity.WARNING,
                        message=f"Function '{node.name}' has deeply nested code (depth: {max_depth})",
                        line=node.lineno,
                        suggestion="Consider extracting nested logic into separate functions"
                    ))
    
    def _analyze_loops(self, tree: ast.AST) -> None:
        """Analyze loop constructs."""
        for node in ast.walk(tree):
            # Check for while True without break
            if isinstance(node, ast.While):
                if isinstance(node.test, ast.Constant) and node.test.value is True:
                    has_break = any(
                        isinstance(child, ast.Break)
                        for child in ast.walk(node)
                    )
                    if not has_break:
                        self.issues.append(CodeIssue(
                            type=IssueType.LOGIC,
                            severity=IssueSeverity.WARNING,
                            message="Infinite loop detected (while True without break)",
                            line=node.lineno,
                            suggestion="Add a break condition or use a different loop structure"
                        ))
            
            # Check for inefficient list operations in loop
            if isinstance(node, (ast.For, ast.While)):
                for child in ast.walk(node):
                    if isinstance(child, ast.Call):
                        if isinstance(child.func, ast.Attribute):
                            if child.func.attr in ['append', 'extend']:
                                pass  # Could suggest list comprehension
    
    def _analyze_style(self, code: str) -> None:
        """Analyze code style."""
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check line length
            if len(line) > 100:
                self.issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.INFO,
                    message=f"Line {i} is too long ({len(line)} characters)",
                    line=i,
                    suggestion="Keep lines under 100 characters for better readability"
                ))
            
            # Check for trailing whitespace
            if line.rstrip() != line:
                self.issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.INFO,
                    message=f"Line {i} has trailing whitespace",
                    line=i,
                    suggestion="Remove trailing whitespace"
                ))
            
            # Check for TODO/FIXME comments
            if re.search(r'#\s*(TODO|FIXME|XXX)', line, re.IGNORECASE):
                self.issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.INFO,
                    message=f"Found TODO/FIXME comment on line {i}",
                    line=i,
                    suggestion="Address this comment before submitting"
                ))
    
    def _analyze_complexity(self, tree: ast.AST) -> None:
        """Analyze code complexity."""
        # Count branches (if/elif/else, try/except)
        branch_count = sum(1 for node in ast.walk(tree) 
                         if isinstance(node, (ast.If, ast.Try, ast.ExceptHandler)))
        
        if branch_count > 10:
            self.issues.append(CodeIssue(
                type=IssueType.STYLE,
                severity=IssueSeverity.WARNING,
                message=f"Code has high cyclomatic complexity ({branch_count} branches)",
                suggestion="Consider refactoring to reduce complexity"
            ))
    
    def _get_nesting_depth(self, node: ast.AST, current_depth: int = 0) -> int:
        """Calculate maximum nesting depth."""
        max_depth = current_depth
        
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.With, ast.Try)):
                child_depth = self._get_nesting_depth(child, current_depth + 1)
                max_depth = max(max_depth, child_depth)
            else:
                child_depth = self._get_nesting_depth(child, current_depth)
                max_depth = max(max_depth, child_depth)
        
        return max_depth
    
    def _calculate_complexity_score(self, tree: ast.AST) -> float:
        """Calculate complexity score (0-100, higher is better/simpler)."""
        # Count various complexity indicators
        nodes = list(ast.walk(tree))
        total_nodes = len(nodes)
        
        # Count specific node types
        branches = sum(1 for n in nodes if isinstance(n, (ast.If, ast.For, ast.While)))
        functions = sum(1 for n in nodes if isinstance(n, ast.FunctionDef))
        
        # Simple scoring formula
        base_score = 100
        
        # Deduct for branches (complexity)
        base_score -= min(30, branches * 2)
        
        # Deduct for too many nodes
        if total_nodes > 100:
            base_score -= min(20, (total_nodes - 100) // 10)
        
        return max(0, base_score)
    
    def _calculate_readability_score(self, code: str) -> float:
        """Calculate readability score (0-100)."""
        lines = code.split('\n')
        score = 100.0
        
        # Check average line length
        avg_line_length = sum(len(l) for l in lines) / max(1, len(lines))
        if avg_line_length > 80:
            score -= min(20, (avg_line_length - 80) / 2)
        
        # Check for comments
        comment_lines = sum(1 for l in lines if l.strip().startswith('#'))
        comment_ratio = comment_lines / max(1, len(lines))
        if comment_ratio < 0.1:
            score -= 10  # Not enough comments
        elif comment_ratio > 0.5:
            score -= 5   # Too many comments
        
        # Check for consistent indentation
        # (simplified check)
        
        return max(0, score)


class JavaScriptAnalyzer:
    """JavaScript code analyzer (placeholder for future implementation)."""
    
    def analyze(self, code: str) -> AnalysisResult:
        """Analyze JavaScript code."""
        # TODO: Implement JavaScript analysis
        return AnalysisResult(
            is_valid=True,
            issues=[],
            complexity_score=75,
            readability_score=75,
        )


class CodeAnalyzerFactory:
    """Factory for creating language-specific analyzers."""
    
    _analyzers = {
        "python": PythonAnalyzer,
        "javascript": JavaScriptAnalyzer,
        "js": JavaScriptAnalyzer,
    }
    
    @classmethod
    def get_analyzer(cls, language: str):
        """Get analyzer for a specific language."""
        analyzer_class = cls._analyzers.get(language.lower())
        if not analyzer_class:
            raise ValueError(f"No analyzer available for language: {language}")
        return analyzer_class()
    
    @classmethod
    def analyze(cls, code: str, language: str) -> AnalysisResult:
        """Analyze code in the specified language."""
        analyzer = cls.get_analyzer(language)
        return analyzer.analyze(code)
