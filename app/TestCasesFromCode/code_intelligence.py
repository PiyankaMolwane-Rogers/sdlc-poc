"""
Advanced Code Intelligence Module
Provides deep semantic analysis of source code for intelligent test generation
"""

import ast
import re
import json
from typing import Dict, List, Any, Optional
import keyword

class AdvancedCodeAnalyzer:
    def __init__(self):
        self.language_patterns = {
            'python': [r'def\s+\w+', r'class\s+\w+', r'import\s+\w+', r'from\s+\w+'],
            'java': [r'public\s+class', r'private\s+\w+', r'@\w+', r'import\s+\w+'],
            'javascript': [r'function\s+\w+', r'const\s+\w+', r'let\s+\w+', r'class\s+\w+'],
            'csharp': [r'public\s+class', r'private\s+\w+', r'using\s+\w+', r'\[.*\]'],
            'go': [r'func\s+\w+', r'type\s+\w+', r'package\s+\w+', r'import\s+'],
            'rust': [r'fn\s+\w+', r'struct\s+\w+', r'impl\s+\w+', r'use\s+\w+'],
            'typescript': [r'function\s+\w+', r'interface\s+\w+', r'type\s+\w+', r'import\s+']
        }
        
        self.security_patterns = [
            r'password', r'secret', r'token', r'auth', r'login', r'credential',
            r'sql.*query', r'execute.*query', r'eval\(', r'exec\(',
            r'file.*read', r'file.*write', r'open\(', r'subprocess'
        ]
        
        self.performance_patterns = [
            r'for.*in.*range', r'while.*true', r'recursive', r'sort\(',
            r'\.map\(', r'\.filter\(', r'\.reduce\(', r'async.*await'
        ]
    
    def deep_analyze(self, code: str) -> Dict[str, Any]:
        """Perform comprehensive code analysis"""
        analysis = {
            'language': self._detect_language(code),
            'functions': self._extract_functions(code),
            'classes': self._extract_classes(code),
            'imports': self._extract_imports(code),
            'variables': self._extract_variables(code),
            'complexity': self._calculate_complexity(code),
            'line_count': len(code.split('\n')),
            'has_error_handling': self._has_error_handling(code),
            'has_loops': self._has_loops(code),
            'has_conditions': self._has_conditions(code),
            'has_async_operations': self._has_async_operations(code),
            'has_database_operations': self._has_database_operations(code),
            'has_api_endpoints': self._has_api_endpoints(code),
            'security_sensitive': self._is_security_sensitive(code),
            'performance_critical': self._is_performance_critical(code),
            'handles_personal_data': self._handles_personal_data(code),
            'financial_operations': self._has_financial_operations(code),
            'healthcare_data': self._handles_healthcare_data(code),
            'code_smells': self._detect_code_smells(code),
            'design_patterns': self._detect_design_patterns(code),
            'test_complexity_score': self._calculate_test_complexity(code)
        }
        
        return analysis
    
    def _detect_language(self, code: str) -> str:
        """Detect programming language with high accuracy"""
        scores = {}
        
        for language, patterns in self.language_patterns.items():
            score = 0
            for pattern in patterns:
                matches = len(re.findall(pattern, code, re.IGNORECASE))
                score += matches
            scores[language] = score
        
        # Additional language-specific checks
        if 'def ' in code and 'import ' in code:
            scores['python'] += 10
        if 'public class' in code and 'import java' in code:
            scores['java'] += 10
        if 'function' in code and ('const ' in code or 'let ' in code):
            scores['javascript'] += 10
        if 'using System' in code or 'namespace ' in code:
            scores['csharp'] += 10
        
        detected_language = max(scores, key=scores.get) if scores else 'unknown'
        return detected_language if scores[detected_language] > 0 else 'unknown'
    
    def _extract_functions(self, code: str) -> List[Dict[str, Any]]:
        """Extract function definitions with detailed analysis"""
        functions = []
        
        # Python function extraction
        python_func_pattern = r'def\s+(\w+)\s*\((.*?)\):'
        for match in re.finditer(python_func_pattern, code):
            func_name = match.group(1)
            params_str = match.group(2)
            
            # Extract function body (simplified)
            func_start = match.end()
            func_body = self._extract_function_body(code, func_start)
            
            functions.append({
                'name': func_name,
                'parameters': self._parse_parameters(params_str),
                'body': func_body,
                'line_number': code[:match.start()].count('\n') + 1,
                'complexity': self._calculate_function_complexity(func_body),
                'has_return': 'return ' in func_body,
                'has_exceptions': any(keyword in func_body for keyword in ['try:', 'except:', 'raise']),
                'calls_other_functions': self._find_function_calls(func_body),
                'estimated_test_cases': self._estimate_test_cases_needed(func_body)
            })
        
        # JavaScript/TypeScript function extraction
        js_func_pattern = r'function\s+(\w+)\s*\((.*?)\)'
        for match in re.finditer(js_func_pattern, code):
            func_name = match.group(1)
            params_str = match.group(2)
            func_body = self._extract_function_body(code, match.end())
            
            functions.append({
                'name': func_name,
                'parameters': self._parse_js_parameters(params_str),
                'body': func_body,
                'line_number': code[:match.start()].count('\n') + 1,
                'complexity': self._calculate_function_complexity(func_body),
                'has_return': 'return ' in func_body,
                'has_exceptions': 'throw ' in func_body or 'catch ' in func_body,
                'calls_other_functions': self._find_function_calls(func_body),
                'estimated_test_cases': self._estimate_test_cases_needed(func_body)
            })
        
        # Java method extraction
        java_method_pattern = r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\((.*?)\)\s*\{'
        for match in re.finditer(java_method_pattern, code):
            func_name = match.group(1)
            params_str = match.group(2)
            func_body = self._extract_java_method_body(code, match.end())
            
            functions.append({
                'name': func_name,
                'parameters': self._parse_java_parameters(params_str),
                'body': func_body,
                'line_number': code[:match.start()].count('\n') + 1,
                'complexity': self._calculate_function_complexity(func_body),
                'has_return': 'return ' in func_body,
                'has_exceptions': 'throw ' in func_body or 'catch ' in func_body,
                'calls_other_functions': self._find_function_calls(func_body),
                'estimated_test_cases': self._estimate_test_cases_needed(func_body)
            })
        
        # If no functions found, create a generic function for the entire code
        if not functions:
            functions.append({
                'name': 'main_code_block',
                'parameters': [],
                'body': code,
                'line_number': 1,
                'complexity': self._calculate_function_complexity(code),
                'has_return': 'return ' in code,
                'has_exceptions': any(keyword in code for keyword in ['try:', 'except:', 'raise', 'throw', 'catch']),
                'calls_other_functions': self._find_function_calls(code),
                'estimated_test_cases': self._estimate_test_cases_needed(code)
            })
        
        return functions
    
    def _extract_classes(self, code: str) -> List[Dict[str, Any]]:
        """Extract class definitions"""
        classes = []
        
        # Python class extraction
        python_class_pattern = r'class\s+(\w+)(?:\((.*?)\))?:'
        for match in re.finditer(python_class_pattern, code):
            class_name = match.group(1)
            inheritance = match.group(2) if match.group(2) else None
            
            classes.append({
                'name': class_name,
                'inheritance': inheritance,
                'line_number': code[:match.start()].count('\n') + 1,
                'methods': self._extract_class_methods(code, match.end()),
                'attributes': self._extract_class_attributes(code, match.end())
            })
        
        return classes
    
    def _extract_imports(self, code: str) -> List[str]:
        """Extract import statements"""
        imports = []
        
        # Python imports
        python_imports = re.findall(r'(?:from\s+(\S+)\s+)?import\s+([^\n]+)', code)
        for from_module, import_items in python_imports:
            if from_module:
                imports.append(f"from {from_module} import {import_items}")
            else:
                imports.append(f"import {import_items}")
        
        # JavaScript/TypeScript imports
        js_imports = re.findall(r'import\s+.*?from\s+[\'"]([^\'"]+)[\'"]', code)
        imports.extend(js_imports)
        
        return imports
    
    def _extract_variables(self, code: str) -> List[Dict[str, Any]]:
        """Extract variable declarations"""
        variables = []
        
        # Python variables
        python_vars = re.findall(r'(\w+)\s*=\s*([^\n]+)', code)
        for var_name, var_value in python_vars:
            if not keyword.iskeyword(var_name):
                variables.append({
                    'name': var_name,
                    'value': var_value.strip(),
                    'type': self._infer_type(var_value.strip())
                })
        
        return variables
    
    def _calculate_complexity(self, code: str) -> str:
        """Calculate cyclomatic complexity"""
        complexity_indicators = [
            'if ', 'elif ', 'else:', 'for ', 'while ', 'try:', 'except:',
            'and ', 'or ', '&&', '||', 'switch', 'case'
        ]
        
        complexity_score = 1  # Base complexity
        for indicator in complexity_indicators:
            complexity_score += code.count(indicator)
        
        if complexity_score <= 5:
            return 'low'
        elif complexity_score <= 15:
            return 'medium'
        else:
            return 'high'
    
    def _has_error_handling(self, code: str) -> bool:
        """Check if code has error handling"""
        error_patterns = ['try:', 'except:', 'catch', 'throw', 'raise', 'finally:']
        return any(pattern in code for pattern in error_patterns)
    
    def _has_loops(self, code: str) -> bool:
        """Check if code has loops"""
        loop_patterns = ['for ', 'while ', 'forEach', 'map(', 'filter(']
        return any(pattern in code for pattern in loop_patterns)
    
    def _has_conditions(self, code: str) -> bool:
        """Check if code has conditional statements"""
        condition_patterns = ['if ', 'elif ', 'else:', 'switch', 'case', '?', ':']
        return any(pattern in code for pattern in condition_patterns)
    
    def _has_async_operations(self, code: str) -> bool:
        """Check if code has async operations"""
        async_patterns = ['async ', 'await ', 'Promise', 'callback', 'setTimeout', 'setInterval']
        return any(pattern in code for pattern in async_patterns)
    
    def _has_database_operations(self, code: str) -> bool:
        """Check if code has database operations"""
        db_patterns = ['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'CREATE TABLE', 'DROP TABLE',
                      'cursor', 'execute', 'query', 'connection', 'database', 'db.']
        return any(pattern.lower() in code.lower() for pattern in db_patterns)
    
    def _has_api_endpoints(self, code: str) -> bool:
        """Check if code defines API endpoints"""
        api_patterns = ['@app.route', '@RequestMapping', 'app.get', 'app.post', 
                       'router.', 'endpoint', 'api/', 'REST', 'HTTP']
        return any(pattern in code for pattern in api_patterns)
    
    def _is_security_sensitive(self, code: str) -> bool:
        """Check if code handles security-sensitive operations"""
        return any(re.search(pattern, code, re.IGNORECASE) for pattern in self.security_patterns)
    
    def _is_performance_critical(self, code: str) -> bool:
        """Check if code has performance-critical operations"""
        return any(re.search(pattern, code, re.IGNORECASE) for pattern in self.performance_patterns)
    
    def _handles_personal_data(self, code: str) -> bool:
        """Check if code handles personal data"""
        pii_patterns = ['email', 'phone', 'address', 'ssn', 'personal', 'private', 'gdpr']
        return any(pattern in code.lower() for pattern in pii_patterns)
    
    def _has_financial_operations(self, code: str) -> bool:
        """Check if code handles financial operations"""
        financial_patterns = ['payment', 'transaction', 'money', 'currency', 'bank', 'credit', 'debit']
        return any(pattern in code.lower() for pattern in financial_patterns)
    
    def _handles_healthcare_data(self, code: str) -> bool:
        """Check if code handles healthcare data"""
        healthcare_patterns = ['patient', 'medical', 'health', 'hipaa', 'diagnosis', 'treatment']
        return any(pattern in code.lower() for pattern in healthcare_patterns)
    
    def _detect_code_smells(self, code: str) -> List[str]:
        """Detect code smells"""
        smells = []
        
        # Long method
        lines = code.split('\n')
        if len(lines) > 50:
            smells.append('long_method')
        
        # Too many parameters
        if re.search(r'def\s+\w+\([^)]{50,}\)', code):
            smells.append('too_many_parameters')
        
        # Duplicate code
        if len(set(lines)) < len(lines) * 0.8:
            smells.append('duplicate_code')
        
        # Magic numbers
        if re.search(r'\b\d{2,}\b', code):
            smells.append('magic_numbers')
        
        return smells
    
    def _detect_design_patterns(self, code: str) -> List[str]:
        """Detect design patterns"""
        patterns = []
        
        if 'class.*Factory' in code:
            patterns.append('factory')
        if 'class.*Singleton' in code:
            patterns.append('singleton')
        if 'class.*Observer' in code:
            patterns.append('observer')
        if 'class.*Strategy' in code:
            patterns.append('strategy')
        
        return patterns
    
    def _calculate_test_complexity(self, code: str) -> int:
        """Calculate test complexity score (1-100)"""
        base_score = 20
        
        # Add complexity for each function
        functions = len(re.findall(r'def\s+\w+', code))
        base_score += functions * 5
        
        # Add complexity for conditions
        conditions = len(re.findall(r'if\s+', code))
        base_score += conditions * 3
        
        # Add complexity for loops
        loops = len(re.findall(r'for\s+|while\s+', code))
        base_score += loops * 4
        
        # Add complexity for error handling
        if self._has_error_handling(code):
            base_score += 10
        
        # Add complexity for async operations
        if self._has_async_operations(code):
            base_score += 15
        
        return min(base_score, 100)
    
    def _extract_function_body(self, code: str, start_pos: int) -> str:
        """Extract function body (simplified implementation)"""
        lines = code[start_pos:].split('\n')
        body_lines = []
        indent_level = None
        
        for line in lines:
            if line.strip() == '':
                continue
            
            current_indent = len(line) - len(line.lstrip())
            
            if indent_level is None and line.strip():
                indent_level = current_indent
            
            if line.strip() and current_indent < indent_level:
                break
            
            body_lines.append(line)
            
            if len(body_lines) > 20:  # Limit body extraction
                break
        
        return '\n'.join(body_lines)
    
    def _extract_java_method_body(self, code: str, start_pos: int) -> str:
        """Extract Java method body using brace matching"""
        remaining_code = code[start_pos:]
        brace_count = 1
        body_end = 0
        
        for i, char in enumerate(remaining_code):
            if char == '{':
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0:
                    body_end = i
                    break
        
        return remaining_code[:body_end] if body_end > 0 else remaining_code[:500]
    
    def _parse_java_parameters(self, params_str: str) -> List[Dict[str, str]]:
        """Parse Java method parameters"""
        if not params_str.strip():
            return []
        
        params = []
        for param in params_str.split(','):
            param = param.strip()
            parts = param.split()
            if len(parts) >= 2:
                param_type = parts[0]
                param_name = parts[1]
                params.append({'name': param_name, 'type': param_type})
            elif len(parts) == 1:
                params.append({'name': parts[0], 'type': 'unknown'})
        
        return params
    
    def _parse_parameters(self, params_str: str) -> List[Dict[str, str]]:
        """Parse function parameters"""
        if not params_str.strip():
            return []
        
        params = []
        for param in params_str.split(','):
            param = param.strip()
            if '=' in param:
                name, default = param.split('=', 1)
                params.append({'name': name.strip(), 'default': default.strip(), 'type': 'unknown'})
            else:
                params.append({'name': param, 'type': 'unknown'})
        
        return params
    
    def _parse_js_parameters(self, params_str: str) -> List[Dict[str, str]]:
        """Parse JavaScript function parameters"""
        return self._parse_parameters(params_str)  # Similar logic for now
    
    def _calculate_function_complexity(self, func_body: str) -> str:
        """Calculate complexity for a specific function"""
        return self._calculate_complexity(func_body)
    
    def _find_function_calls(self, func_body: str) -> List[str]:
        """Find function calls within a function body"""
        calls = re.findall(r'(\w+)\s*\(', func_body)
        return list(set(calls))  # Remove duplicates
    
    def _estimate_test_cases_needed(self, func_body: str) -> int:
        """Estimate number of test cases needed for a function"""
        base_cases = 3  # positive, negative, edge case
        
        # Add cases for each condition
        conditions = len(re.findall(r'if\s+', func_body))
        base_cases += conditions
        
        # Add cases for each loop
        loops = len(re.findall(r'for\s+|while\s+', func_body))
        base_cases += loops
        
        # Add cases for error handling
        if 'try:' in func_body or 'except:' in func_body:
            base_cases += 2
        
        return base_cases
    
    def _extract_class_methods(self, code: str, start_pos: int) -> List[str]:
        """Extract methods from a class"""
        class_body = self._extract_function_body(code, start_pos)
        methods = re.findall(r'def\s+(\w+)', class_body)
        return methods
    
    def _extract_class_attributes(self, code: str, start_pos: int) -> List[str]:
        """Extract attributes from a class"""
        class_body = self._extract_function_body(code, start_pos)
        attributes = re.findall(r'self\.(\w+)\s*=', class_body)
        return list(set(attributes))
    
    def _infer_type(self, value: str) -> str:
        """Infer variable type from value"""
        value = value.strip()
        
        if value.startswith('"') or value.startswith("'"):
            return 'string'
        elif value.isdigit():
            return 'int'
        elif '.' in value and value.replace('.', '').isdigit():
            return 'float'
        elif value.lower() in ['true', 'false']:
            return 'boolean'
        elif value.startswith('[') and value.endswith(']'):
            return 'array'
        elif value.startswith('{') and value.endswith('}'):
            return 'object'
        else:
            return 'unknown'