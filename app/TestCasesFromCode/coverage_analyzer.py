"""
Coverage Analyzer Module
Analyzes code coverage requirements and generates coverage-optimized test cases
"""

from typing import Dict, List, Any, Set, Tuple
import re

class CoverageAnalyzer:
    def __init__(self):
        self.coverage_types = [
            'line_coverage',
            'branch_coverage', 
            'function_coverage',
            'condition_coverage',
            'path_coverage',
            'statement_coverage'
        ]
    
    def analyze_coverage_requirements(self, analysis: Dict) -> Dict[str, Any]:
        """Analyze code and determine coverage requirements"""
        coverage_analysis = {
            'coverage_targets': self._calculate_coverage_targets(analysis),
            'critical_paths': self._identify_critical_paths(analysis),
            'branch_analysis': self._analyze_branches(analysis),
            'condition_analysis': self._analyze_conditions(analysis),
            'coverage_gaps': self._identify_coverage_gaps(analysis),
            'test_case_mapping': self._map_test_cases_to_coverage(analysis),
            'coverage_metrics': self._calculate_coverage_metrics(analysis),
            'recommendations': self._generate_coverage_recommendations(analysis)
        }
        
        return coverage_analysis
    
    def _calculate_coverage_targets(self, analysis: Dict) -> Dict[str, str]:
        """Calculate appropriate coverage targets based on code characteristics"""
        targets = {}
        
        # Base targets
        targets['line_coverage'] = '85%'
        targets['branch_coverage'] = '80%'
        targets['function_coverage'] = '100%'
        
        # Adjust based on code complexity
        complexity = analysis.get('complexity', 'medium')
        if complexity == 'high':
            targets['line_coverage'] = '90%'
            targets['branch_coverage'] = '85%'
            targets['condition_coverage'] = '80%'
        elif complexity == 'low':
            targets['line_coverage'] = '95%'
            targets['branch_coverage'] = '90%'
        
        # Adjust based on security sensitivity
        if analysis.get('security_sensitive', False):
            targets['line_coverage'] = '95%'
            targets['branch_coverage'] = '90%'
            targets['condition_coverage'] = '85%'
        
        # Adjust based on performance criticality
        if analysis.get('performance_critical', False):
            targets['path_coverage'] = '75%'
        
        return targets
    
    def _identify_critical_paths(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Identify critical execution paths that need thorough testing"""
        critical_paths = []
        
        for function in analysis.get('functions', []):
            func_body = function.get('body', '')
            
            # Identify error handling paths
            if function.get('has_exceptions', False):
                critical_paths.append({
                    'type': 'error_handling',
                    'function': function['name'],
                    'description': 'Exception handling and error recovery paths',
                    'priority': 'high',
                    'test_cases_needed': 3
                })
            
            # Identify security-sensitive paths
            if self._is_security_sensitive_function(func_body):
                critical_paths.append({
                    'type': 'security',
                    'function': function['name'],
                    'description': 'Security-sensitive operations requiring validation',
                    'priority': 'critical',
                    'test_cases_needed': 5
                })
            
            # Identify performance-critical paths
            if self._is_performance_critical_function(func_body):
                critical_paths.append({
                    'type': 'performance',
                    'function': function['name'],
                    'description': 'Performance-critical operations',
                    'priority': 'high',
                    'test_cases_needed': 4
                })
            
            # Identify complex conditional paths
            condition_count = self._count_conditions(func_body)
            if condition_count > 3:
                critical_paths.append({
                    'type': 'complex_logic',
                    'function': function['name'],
                    'description': f'Complex conditional logic with {condition_count} conditions',
                    'priority': 'medium',
                    'test_cases_needed': condition_count + 2
                })
        
        return critical_paths
    
    def _analyze_branches(self, analysis: Dict) -> Dict[str, Any]:
        """Analyze branch coverage requirements"""
        branch_analysis = {
            'total_branches': 0,
            'conditional_branches': 0,
            'loop_branches': 0,
            'exception_branches': 0,
            'branch_details': []
        }
        
        for function in analysis.get('functions', []):
            func_body = function.get('body', '')
            
            # Count different types of branches
            if_statements = len(re.findall(r'\bif\s+', func_body))
            elif_statements = len(re.findall(r'\belif\s+', func_body))
            else_statements = len(re.findall(r'\belse\s*:', func_body))
            
            for_loops = len(re.findall(r'\bfor\s+', func_body))
            while_loops = len(re.findall(r'\bwhile\s+', func_body))
            
            try_blocks = len(re.findall(r'\btry\s*:', func_body))
            except_blocks = len(re.findall(r'\bexcept\s+', func_body))
            
            func_branches = {
                'function': function['name'],
                'if_branches': if_statements * 2,  # Each if has true/false branch
                'elif_branches': elif_statements,
                'else_branches': else_statements,
                'loop_branches': (for_loops + while_loops) * 2,  # Enter/skip loop
                'exception_branches': try_blocks + except_blocks,
                'total_function_branches': (if_statements * 2) + elif_statements + else_statements + ((for_loops + while_loops) * 2) + try_blocks + except_blocks
            }
            
            branch_analysis['branch_details'].append(func_branches)
            branch_analysis['total_branches'] += func_branches['total_function_branches']
            branch_analysis['conditional_branches'] += func_branches['if_branches'] + func_branches['elif_branches']
            branch_analysis['loop_branches'] += func_branches['loop_branches']
            branch_analysis['exception_branches'] += func_branches['exception_branches']
        
        return branch_analysis
    
    def _analyze_conditions(self, analysis: Dict) -> Dict[str, Any]:
        """Analyze condition coverage requirements"""
        condition_analysis = {
            'total_conditions': 0,
            'simple_conditions': 0,
            'compound_conditions': 0,
            'condition_details': []
        }
        
        for function in analysis.get('functions', []):
            func_body = function.get('body', '')
            
            # Find all conditional expressions
            conditions = re.findall(r'if\s+(.+?):', func_body)
            conditions.extend(re.findall(r'elif\s+(.+?):', func_body))
            conditions.extend(re.findall(r'while\s+(.+?):', func_body))
            
            func_conditions = {
                'function': function['name'],
                'conditions': [],
                'simple_count': 0,
                'compound_count': 0
            }
            
            for condition in conditions:
                # Check if compound condition (contains and/or)
                is_compound = bool(re.search(r'\b(and|or|\&\&|\|\|)\b', condition))
                
                condition_detail = {
                    'expression': condition.strip(),
                    'type': 'compound' if is_compound else 'simple',
                    'test_cases_needed': 4 if is_compound else 2
                }
                
                func_conditions['conditions'].append(condition_detail)
                
                if is_compound:
                    func_conditions['compound_count'] += 1
                    condition_analysis['compound_conditions'] += 1
                else:
                    func_conditions['simple_count'] += 1
                    condition_analysis['simple_conditions'] += 1
            
            condition_analysis['condition_details'].append(func_conditions)
            condition_analysis['total_conditions'] += len(conditions)
        
        return condition_analysis
    
    def _identify_coverage_gaps(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Identify potential coverage gaps"""
        gaps = []
        
        # Check for functions without error handling
        for function in analysis.get('functions', []):
            if not function.get('has_exceptions', False):
                gaps.append({
                    'type': 'missing_error_handling',
                    'function': function['name'],
                    'description': 'Function lacks error handling - may have uncovered exception paths',
                    'severity': 'medium',
                    'recommendation': 'Add negative test cases for invalid inputs'
                })
            
            # Check for functions with high complexity but low estimated test cases
            if function.get('complexity') == 'high' and function.get('estimated_test_cases', 0) < 5:
                gaps.append({
                    'type': 'insufficient_test_coverage',
                    'function': function['name'],
                    'description': 'High complexity function may need more test cases',
                    'severity': 'high',
                    'recommendation': 'Increase test case count to match complexity'
                })
        
        # Check for missing integration tests
        if analysis.get('has_api_endpoints', False) and not any('integration' in str(gap) for gap in gaps):
            gaps.append({
                'type': 'missing_integration_tests',
                'description': 'API endpoints detected but no integration test coverage planned',
                'severity': 'high',
                'recommendation': 'Add API integration tests'
            })
        
        return gaps
    
    def _map_test_cases_to_coverage(self, analysis: Dict) -> Dict[str, List[str]]:
        """Map test cases to coverage requirements"""
        mapping = {
            'line_coverage': [],
            'branch_coverage': [],
            'condition_coverage': [],
            'function_coverage': []
        }
        
        for function in analysis.get('functions', []):
            func_name = function['name']
            
            # Function coverage
            mapping['function_coverage'].append(f"test_{func_name}_basic_functionality")
            
            # Line coverage
            mapping['line_coverage'].extend([
                f"test_{func_name}_positive_path",
                f"test_{func_name}_negative_path",
                f"test_{func_name}_edge_cases"
            ])
            
            # Branch coverage
            if function.get('has_conditions', False):
                mapping['branch_coverage'].extend([
                    f"test_{func_name}_all_branches_true",
                    f"test_{func_name}_all_branches_false",
                    f"test_{func_name}_mixed_branches"
                ])
            
            # Condition coverage
            func_body = function.get('body', '')
            conditions = self._count_conditions(func_body)
            if conditions > 0:
                mapping['condition_coverage'].extend([
                    f"test_{func_name}_condition_combinations",
                    f"test_{func_name}_boundary_conditions"
                ])
        
        return mapping
    
    def _calculate_coverage_metrics(self, analysis: Dict) -> Dict[str, Any]:
        """Calculate expected coverage metrics"""
        metrics = {
            'estimated_line_coverage': 0,
            'estimated_branch_coverage': 0,
            'estimated_function_coverage': 0,
            'total_lines_of_code': analysis.get('line_count', 0),
            'total_functions': len(analysis.get('functions', [])),
            'coverage_breakdown': {}
        }
        
        # Estimate line coverage based on test case count
        total_estimated_tests = sum(func.get('estimated_test_cases', 3) for func in analysis.get('functions', []))
        if total_estimated_tests > 0:
            metrics['estimated_line_coverage'] = min(85 + (total_estimated_tests * 2), 95)
        
        # Estimate branch coverage
        branch_analysis = self._analyze_branches(analysis)
        if branch_analysis['total_branches'] > 0:
            metrics['estimated_branch_coverage'] = min(75 + (total_estimated_tests * 1.5), 90)
        
        # Function coverage (should be 100% with proper test generation)
        metrics['estimated_function_coverage'] = 100 if metrics['total_functions'] > 0 else 0
        
        # Coverage breakdown by function
        for function in analysis.get('functions', []):
            func_name = function['name']
            func_complexity = function.get('complexity', 'medium')
            
            if func_complexity == 'high':
                expected_coverage = 90
            elif func_complexity == 'low':
                expected_coverage = 95
            else:
                expected_coverage = 85
            
            metrics['coverage_breakdown'][func_name] = {
                'expected_line_coverage': expected_coverage,
                'complexity': func_complexity,
                'test_cases_planned': function.get('estimated_test_cases', 3)
            }
        
        return metrics
    
    def _generate_coverage_recommendations(self, analysis: Dict) -> List[Dict[str, str]]:
        """Generate recommendations for improving coverage"""
        recommendations = []
        
        # General recommendations
        recommendations.append({
            'category': 'general',
            'title': 'Implement Comprehensive Unit Tests',
            'description': 'Ensure each function has positive, negative, and edge case tests',
            'priority': 'high'
        })
        
        # Security-specific recommendations
        if analysis.get('security_sensitive', False):
            recommendations.append({
                'category': 'security',
                'title': 'Add Security-Focused Test Cases',
                'description': 'Include tests for input validation, authentication, and authorization',
                'priority': 'critical'
            })
        
        # Performance-specific recommendations
        if analysis.get('performance_critical', False):
            recommendations.append({
                'category': 'performance',
                'title': 'Include Performance Benchmarks',
                'description': 'Add performance tests with timing assertions and memory usage checks',
                'priority': 'high'
            })
        
        # Integration recommendations
        if analysis.get('has_api_endpoints', False):
            recommendations.append({
                'category': 'integration',
                'title': 'API Integration Testing',
                'description': 'Test API endpoints with various request/response scenarios',
                'priority': 'high'
            })
        
        # Database recommendations
        if analysis.get('has_database_operations', False):
            recommendations.append({
                'category': 'database',
                'title': 'Database Transaction Testing',
                'description': 'Test database operations including rollback scenarios',
                'priority': 'medium'
            })
        
        # Async recommendations
        if analysis.get('has_async_operations', False):
            recommendations.append({
                'category': 'async',
                'title': 'Asynchronous Operation Testing',
                'description': 'Test async operations including timeout and error scenarios',
                'priority': 'medium'
            })
        
        return recommendations
    
    def _is_security_sensitive_function(self, func_body: str) -> bool:
        """Check if function handles security-sensitive operations"""
        security_keywords = [
            'password', 'auth', 'login', 'token', 'credential', 'secret',
            'encrypt', 'decrypt', 'hash', 'verify', 'validate'
        ]
        return any(keyword in func_body.lower() for keyword in security_keywords)
    
    def _is_performance_critical_function(self, func_body: str) -> bool:
        """Check if function is performance-critical"""
        performance_indicators = [
            'for ', 'while ', 'sort', 'search', 'query', 'process',
            'calculate', 'compute', 'algorithm', 'optimize'
        ]
        return any(indicator in func_body.lower() for indicator in performance_indicators)
    
    def _count_conditions(self, func_body: str) -> int:
        """Count conditional statements in function body"""
        conditions = len(re.findall(r'\bif\s+', func_body))
        conditions += len(re.findall(r'\belif\s+', func_body))
        conditions += len(re.findall(r'\bwhile\s+', func_body))
        return conditions