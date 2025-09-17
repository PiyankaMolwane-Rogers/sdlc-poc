"""
Performance Test Generator Module
Generates performance-focused test cases and benchmarks
"""

from typing import Dict, List, Any
import re

class PerformanceTestGenerator:
    def __init__(self):
        self.performance_patterns = {
            'loops': [r'for\s+.*in.*:', r'while\s+.*:', r'forEach\s*\(', r'map\s*\(', r'filter\s*\('],
            'recursion': [r'def\s+(\w+).*:\s*.*\1\s*\(', r'function\s+(\w+).*{\s*.*\1\s*\('],
            'database_queries': [r'SELECT.*FROM', r'INSERT.*INTO', r'UPDATE.*SET', r'DELETE.*FROM'],
            'file_operations': [r'open\s*\(', r'read\s*\(', r'write\s*\(', r'file\s*\('],
            'network_calls': [r'requests\.', r'fetch\s*\(', r'http\s*\(', r'ajax\s*\('],
            'sorting_algorithms': [r'sort\s*\(', r'sorted\s*\(', r'\.sort\s*\('],
            'data_structures': [r'list\s*\(', r'dict\s*\(', r'set\s*\(', r'array\s*\('],
            'async_operations': [r'async\s+', r'await\s+', r'Promise\s*\(', r'setTimeout\s*\(']
        }
        
        self.complexity_thresholds = {
            'time_complexity': {
                'O(1)': 'constant',
                'O(log n)': 'logarithmic', 
                'O(n)': 'linear',
                'O(n log n)': 'linearithmic',
                'O(n²)': 'quadratic',
                'O(2^n)': 'exponential'
            },
            'space_complexity': {
                'O(1)': 'constant',
                'O(log n)': 'logarithmic',
                'O(n)': 'linear',
                'O(n²)': 'quadratic'
            }
        }
    
    def generate_performance_tests(self, analysis: Dict) -> Dict[str, Any]:
        """Generate comprehensive performance test cases"""
        performance_tests = {
            'benchmark_tests': self._generate_benchmark_tests(analysis),
            'load_tests': self._generate_load_tests(analysis),
            'stress_tests': self._generate_stress_tests(analysis),
            'memory_tests': self._generate_memory_tests(analysis),
            'concurrency_tests': self._generate_concurrency_tests(analysis),
            'performance_metrics': self._define_performance_metrics(analysis),
            'performance_analysis': self._analyze_performance_characteristics(analysis),
            'optimization_recommendations': self._generate_optimization_recommendations(analysis)
        }
        
        return performance_tests
    
    def _generate_benchmark_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate benchmark test cases"""
        benchmark_tests = []
        
        for function in analysis.get('functions', []):
            func_name = function['name']
            func_body = function.get('body', '')
            
            # Determine if function needs performance testing
            if self._is_performance_critical(func_body):
                benchmark_tests.append({
                    'test_id': f'PERF_BENCH_{func_name}_001',
                    'test_title': f'Benchmark {func_name} performance',
                    'test_category': 'Performance - Benchmark',
                    'test_objective': f'Measure baseline performance characteristics of {func_name}',
                    'performance_type': 'Benchmark',
                    'complexity_analysis': self._analyze_complexity(func_body),
                    'test_scenarios': [
                        {
                            'scenario': 'Small Dataset',
                            'input_size': '10-100 items',
                            'expected_time': '< 10ms',
                            'expected_memory': '< 1MB'
                        },
                        {
                            'scenario': 'Medium Dataset', 
                            'input_size': '1K-10K items',
                            'expected_time': '< 100ms',
                            'expected_memory': '< 10MB'
                        },
                        {
                            'scenario': 'Large Dataset',
                            'input_size': '100K-1M items',
                            'expected_time': '< 1s',
                            'expected_memory': '< 100MB'
                        }
                    ],
                    'test_steps': [
                        f"Initialize performance monitoring tools",
                        f"Prepare test datasets of varying sizes",
                        f"Execute {func_name} with each dataset",
                        "Measure execution time and memory usage",
                        "Record CPU utilization during execution",
                        "Calculate performance metrics and statistics",
                        "Compare results against baseline thresholds"
                    ],
                    'expected_results': [
                        "Execution time scales predictably with input size",
                        "Memory usage remains within acceptable limits",
                        "CPU utilization is efficient",
                        "No memory leaks detected",
                        "Performance meets SLA requirements"
                    ],
                    'performance_tools': [
                        'JMeter', 'Apache Bench', 'wrk', 'Artillery',
                        'Memory profilers', 'CPU profilers'
                    ],
                    'automation_feasibility': 'High',
                    'estimated_effort': '4-6 hours'
                })
        
        return benchmark_tests
    
    def _generate_load_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate load test cases"""
        load_tests = []
        
        # API load tests
        if analysis.get('has_api_endpoints', False):
            load_tests.append({
                'test_id': 'PERF_LOAD_API_001',
                'test_title': 'API endpoint load testing',
                'test_category': 'Performance - Load Testing',
                'test_objective': 'Verify API performance under expected load conditions',
                'load_patterns': [
                    {
                        'pattern': 'Steady Load',
                        'description': 'Constant number of concurrent users',
                        'users': '100-500 concurrent users',
                        'duration': '30 minutes',
                        'ramp_up': '5 minutes'
                    },
                    {
                        'pattern': 'Peak Load',
                        'description': 'Maximum expected production load',
                        'users': '1000-2000 concurrent users',
                        'duration': '15 minutes',
                        'ramp_up': '10 minutes'
                    },
                    {
                        'pattern': 'Spike Load',
                        'description': 'Sudden increase in load',
                        'users': '0 to 1000 users in 1 minute',
                        'duration': '10 minutes',
                        'ramp_up': '1 minute'
                    }
                ],
                'performance_metrics': [
                    'Response time (95th percentile < 500ms)',
                    'Throughput (> 1000 requests/second)',
                    'Error rate (< 0.1%)',
                    'CPU utilization (< 80%)',
                    'Memory usage (< 80% of available)'
                ],
                'test_tools': ['JMeter', 'Gatling', 'Artillery', 'k6'],
                'monitoring_tools': ['Grafana', 'Prometheus', 'New Relic', 'DataDog']
            })
        
        # Database load tests
        if analysis.get('has_database_operations', False):
            load_tests.append({
                'test_id': 'PERF_LOAD_DB_001',
                'test_title': 'Database operations load testing',
                'test_category': 'Performance - Database Load',
                'test_objective': 'Verify database performance under concurrent operations',
                'test_scenarios': [
                    {
                        'scenario': 'Read-Heavy Load',
                        'description': '80% reads, 20% writes',
                        'concurrent_connections': '100-500',
                        'duration': '30 minutes'
                    },
                    {
                        'scenario': 'Write-Heavy Load',
                        'description': '20% reads, 80% writes',
                        'concurrent_connections': '50-200',
                        'duration': '20 minutes'
                    },
                    {
                        'scenario': 'Mixed Workload',
                        'description': '50% reads, 30% writes, 20% updates',
                        'concurrent_connections': '200-800',
                        'duration': '45 minutes'
                    }
                ],
                'performance_targets': [
                    'Query response time < 100ms (95th percentile)',
                    'Transaction throughput > 500 TPS',
                    'Connection pool utilization < 80%',
                    'Database CPU < 70%',
                    'Lock wait time < 10ms'
                ]
            })
        
        return load_tests
    
    def _generate_stress_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate stress test cases"""
        stress_tests = []
        
        stress_tests.append({
            'test_id': 'PERF_STRESS_001',
            'test_title': 'System stress testing',
            'test_category': 'Performance - Stress Testing',
            'test_objective': 'Determine system breaking point and recovery behavior',
            'stress_scenarios': [
                {
                    'scenario': 'CPU Stress',
                    'description': 'High CPU utilization testing',
                    'method': 'Increase concurrent operations until CPU > 95%',
                    'duration': '15 minutes',
                    'recovery_test': 'Verify system recovery after load reduction'
                },
                {
                    'scenario': 'Memory Stress',
                    'description': 'Memory exhaustion testing',
                    'method': 'Increase data processing until memory > 90%',
                    'duration': '10 minutes',
                    'recovery_test': 'Check for memory leaks and proper cleanup'
                },
                {
                    'scenario': 'I/O Stress',
                    'description': 'Disk and network I/O saturation',
                    'method': 'High volume file operations and network requests',
                    'duration': '20 minutes',
                    'recovery_test': 'Verify I/O performance returns to normal'
                }
            ],
            'failure_criteria': [
                'System becomes unresponsive',
                'Error rate exceeds 5%',
                'Response time exceeds 10 seconds',
                'Memory usage exceeds 95%',
                'System crashes or requires restart'
            ],
            'recovery_criteria': [
                'System returns to normal operation within 5 minutes',
                'No data corruption occurs',
                'All services restart successfully',
                'Performance metrics return to baseline'
            ]
        })
        
        return stress_tests
    
    def _generate_memory_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate memory performance test cases"""
        memory_tests = []
        
        for function in analysis.get('functions', []):
            func_name = function['name']
            func_body = function.get('body', '')
            
            if self._has_memory_intensive_operations(func_body):
                memory_tests.append({
                    'test_id': f'PERF_MEM_{func_name}_001',
                    'test_title': f'Memory usage analysis for {func_name}',
                    'test_category': 'Performance - Memory Testing',
                    'test_objective': f'Analyze memory allocation and deallocation patterns in {func_name}',
                    'memory_test_types': [
                        {
                            'type': 'Memory Leak Detection',
                            'description': 'Verify no memory leaks occur during repeated executions',
                            'test_method': f'Execute {func_name} 1000 times and monitor memory growth',
                            'success_criteria': 'Memory usage returns to baseline after execution'
                        },
                        {
                            'type': 'Memory Allocation Patterns',
                            'description': 'Analyze memory allocation and garbage collection',
                            'test_method': 'Profile memory allocation during function execution',
                            'success_criteria': 'Efficient memory allocation with minimal fragmentation'
                        },
                        {
                            'type': 'Large Dataset Handling',
                            'description': 'Test memory usage with large datasets',
                            'test_method': f'Execute {func_name} with datasets of 1MB, 10MB, 100MB',
                            'success_criteria': 'Memory usage scales linearly with data size'
                        }
                    ],
                    'memory_tools': [
                        'Valgrind (C/C++)',
                        'JProfiler (Java)',
                        'memory_profiler (Python)',
                        'Chrome DevTools (JavaScript)'
                    ],
                    'expected_results': [
                        'No memory leaks detected',
                        'Memory usage within expected bounds',
                        'Efficient garbage collection',
                        'Proper resource cleanup'
                    ]
                })
        
        return memory_tests
    
    def _generate_concurrency_tests(self, analysis: Dict) -> List[Dict[str, Any]]:
        """Generate concurrency test cases"""
        concurrency_tests = []
        
        if analysis.get('has_async_operations', False):
            concurrency_tests.append({
                'test_id': 'PERF_CONC_001',
                'test_title': 'Concurrent operations testing',
                'test_category': 'Performance - Concurrency',
                'test_objective': 'Verify system behavior under concurrent access',
                'concurrency_scenarios': [
                    {
                        'scenario': 'Thread Safety',
                        'description': 'Multiple threads accessing shared resources',
                        'test_method': 'Execute operations with 10-100 concurrent threads',
                        'validation': 'Verify data integrity and no race conditions'
                    },
                    {
                        'scenario': 'Deadlock Detection',
                        'description': 'Test for potential deadlock situations',
                        'test_method': 'Create scenarios with multiple resource locks',
                        'validation': 'Ensure no deadlocks occur under normal operations'
                    },
                    {
                        'scenario': 'Resource Contention',
                        'description': 'Multiple processes competing for resources',
                        'test_method': 'High concurrency with shared resource access',
                        'validation': 'Fair resource allocation and no starvation'
                    }
                ],
                'concurrency_tools': [
                    'Thread sanitizers',
                    'Race condition detectors',
                    'Deadlock analyzers',
                    'Concurrency testing frameworks'
                ]
            })
        
        return concurrency_tests
    
    def _define_performance_metrics(self, analysis: Dict) -> Dict[str, Any]:
        """Define performance metrics and SLAs"""
        metrics = {
            'response_time_metrics': {
                'average_response_time': '< 200ms',
                'p95_response_time': '< 500ms',
                'p99_response_time': '< 1000ms',
                'max_response_time': '< 5000ms'
            },
            'throughput_metrics': {
                'requests_per_second': '> 1000 RPS',
                'transactions_per_second': '> 500 TPS',
                'concurrent_users': '> 1000 users',
                'data_processing_rate': '> 1MB/s'
            },
            'resource_utilization': {
                'cpu_utilization': '< 80%',
                'memory_utilization': '< 80%',
                'disk_io_utilization': '< 70%',
                'network_utilization': '< 60%'
            },
            'reliability_metrics': {
                'error_rate': '< 0.1%',
                'availability': '> 99.9%',
                'mean_time_to_recovery': '< 5 minutes',
                'mean_time_between_failures': '> 30 days'
            },
            'scalability_metrics': {
                'horizontal_scaling': 'Linear performance improvement',
                'vertical_scaling': 'Efficient resource utilization',
                'load_balancing': 'Even distribution across instances'
            }
        }
        
        # Adjust metrics based on code characteristics
        if analysis.get('performance_critical', False):
            metrics['response_time_metrics']['average_response_time'] = '< 100ms'
            metrics['response_time_metrics']['p95_response_time'] = '< 250ms'
        
        if analysis.get('has_database_operations', False):
            metrics['database_metrics'] = {
                'query_response_time': '< 50ms',
                'connection_pool_utilization': '< 80%',
                'database_cpu': '< 70%',
                'lock_wait_time': '< 10ms'
            }
        
        return metrics
    
    def _analyze_performance_characteristics(self, analysis: Dict) -> Dict[str, Any]:
        """Analyze performance characteristics of the code"""
        characteristics = {
            'complexity_analysis': {},
            'bottleneck_identification': [],
            'scalability_assessment': {},
            'optimization_opportunities': []
        }
        
        for function in analysis.get('functions', []):
            func_name = function['name']
            func_body = function.get('body', '')
            
            # Analyze algorithmic complexity
            complexity = self._analyze_complexity(func_body)
            characteristics['complexity_analysis'][func_name] = complexity
            
            # Identify potential bottlenecks
            bottlenecks = self._identify_bottlenecks(func_body)
            if bottlenecks:
                characteristics['bottleneck_identification'].extend([
                    {'function': func_name, 'bottlenecks': bottlenecks}
                ])
            
            # Assess scalability
            scalability = self._assess_scalability(func_body)
            characteristics['scalability_assessment'][func_name] = scalability
            
            # Find optimization opportunities
            optimizations = self._find_optimization_opportunities(func_body)
            if optimizations:
                characteristics['optimization_opportunities'].extend([
                    {'function': func_name, 'optimizations': optimizations}
                ])
        
        return characteristics
    
    def _generate_optimization_recommendations(self, analysis: Dict) -> List[Dict[str, str]]:
        """Generate performance optimization recommendations"""
        recommendations = []
        
        # General performance recommendations
        recommendations.append({
            'category': 'Caching',
            'title': 'Implement Intelligent Caching',
            'description': 'Add caching layers for frequently accessed data and computations',
            'priority': 'High',
            'implementation': 'Use Redis, Memcached, or application-level caching',
            'expected_improvement': '30-70% response time reduction'
        })
        
        recommendations.append({
            'category': 'Database Optimization',
            'title': 'Optimize Database Queries',
            'description': 'Add indexes, optimize queries, and implement connection pooling',
            'priority': 'High',
            'implementation': 'Query optimization, proper indexing, connection pooling',
            'expected_improvement': '40-80% database response time improvement'
        })
        
        # Specific recommendations based on analysis
        if analysis.get('has_loops', False):
            recommendations.append({
                'category': 'Algorithm Optimization',
                'title': 'Optimize Loop Performance',
                'description': 'Review loop implementations for efficiency improvements',
                'priority': 'Medium',
                'implementation': 'Use vectorization, parallel processing, or algorithm improvements',
                'expected_improvement': '20-50% execution time reduction'
            })
        
        if analysis.get('has_async_operations', False):
            recommendations.append({
                'category': 'Concurrency',
                'title': 'Optimize Async Operations',
                'description': 'Improve async/await patterns and parallel processing',
                'priority': 'Medium',
                'implementation': 'Use proper async patterns, thread pools, and non-blocking I/O',
                'expected_improvement': '25-60% throughput improvement'
            })
        
        return recommendations
    
    # Helper methods
    def _is_performance_critical(self, code: str) -> bool:
        """Check if code contains performance-critical operations"""
        critical_patterns = [
            r'for.*in.*range\(\d{3,}\)',  # Large loops
            r'while.*true',  # Infinite loops
            r'sort\s*\(',  # Sorting operations
            r'search\s*\(',  # Search operations
            r'query\s*\(',  # Database queries
            r'recursive'  # Recursive functions
        ]
        return any(re.search(pattern, code, re.IGNORECASE) for pattern in critical_patterns)
    
    def _has_memory_intensive_operations(self, code: str) -> bool:
        """Check if code has memory-intensive operations"""
        memory_patterns = [
            r'list\s*\(',
            r'dict\s*\(',
            r'array\s*\(',
            r'buffer\s*\(',
            r'malloc\s*\(',
            r'new\s+\w+\['
        ]
        return any(re.search(pattern, code, re.IGNORECASE) for pattern in memory_patterns)
    
    def _analyze_complexity(self, code: str) -> Dict[str, str]:
        """Analyze algorithmic complexity"""
        complexity = {
            'time_complexity': 'O(1)',
            'space_complexity': 'O(1)',
            'analysis': 'Constant time and space complexity'
        }
        
        # Simple heuristic-based complexity analysis
        if re.search(r'for.*for', code):  # Nested loops
            complexity['time_complexity'] = 'O(n²)'
            complexity['analysis'] = 'Quadratic time due to nested loops'
        elif re.search(r'for.*in', code):  # Single loop
            complexity['time_complexity'] = 'O(n)'
            complexity['analysis'] = 'Linear time due to single loop'
        elif re.search(r'sort\s*\(', code):  # Sorting
            complexity['time_complexity'] = 'O(n log n)'
            complexity['analysis'] = 'Linearithmic time due to sorting'
        
        # Space complexity analysis
        if re.search(r'list\s*\(.*range', code):
            complexity['space_complexity'] = 'O(n)'
        elif re.search(r'dict\s*\(', code):
            complexity['space_complexity'] = 'O(n)'
        
        return complexity
    
    def _identify_bottlenecks(self, code: str) -> List[str]:
        """Identify potential performance bottlenecks"""
        bottlenecks = []
        
        if re.search(r'for.*for.*for', code):
            bottlenecks.append('Triple nested loops - O(n³) complexity')
        
        if re.search(r'SELECT.*FROM.*WHERE.*IN\s*\(SELECT', code):
            bottlenecks.append('Nested SQL queries - potential N+1 problem')
        
        if re.search(r'requests\.get.*for.*in', code):
            bottlenecks.append('HTTP requests in loop - network latency multiplication')
        
        if re.search(r'open\s*\(.*for.*in', code):
            bottlenecks.append('File operations in loop - I/O bottleneck')
        
        return bottlenecks
    
    def _assess_scalability(self, code: str) -> Dict[str, str]:
        """Assess scalability characteristics"""
        scalability = {
            'horizontal_scalability': 'Good',
            'vertical_scalability': 'Good',
            'bottlenecks': []
        }
        
        if re.search(r'global\s+\w+', code):
            scalability['horizontal_scalability'] = 'Poor'
            scalability['bottlenecks'].append('Global state prevents horizontal scaling')
        
        if re.search(r'singleton', code, re.IGNORECASE):
            scalability['horizontal_scalability'] = 'Limited'
            scalability['bottlenecks'].append('Singleton pattern limits scalability')
        
        return scalability
    
    def _find_optimization_opportunities(self, code: str) -> List[str]:
        """Find optimization opportunities"""
        opportunities = []
        
        if re.search(r'for.*in.*if', code):
            opportunities.append('Use list comprehension or filter for better performance')
        
        if re.search(r'\.append\s*\(.*for.*in', code):
            opportunities.append('Consider using list comprehension instead of append in loop')
        
        if re.search(r'len\s*\(.*\)\s*==\s*0', code):
            opportunities.append('Use "not list" instead of "len(list) == 0"')
        
        if re.search(r'range\s*\(\s*len\s*\(', code):
            opportunities.append('Use enumerate() instead of range(len())')
        
        return opportunities