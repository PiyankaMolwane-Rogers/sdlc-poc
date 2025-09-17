"""
Test Framework Generators
Generates executable test code for multiple testing frameworks
"""

from typing import Dict, List, Any
import json

class TestFrameworkGenerator:
    def __init__(self):
        self.framework_templates = {
            'junit5': self._get_junit5_templates(),
            'pytest': self._get_pytest_templates(),
            'jest': self._get_jest_templates(),
            'testng': self._get_testng_templates(),
            'nunit': self._get_nunit_templates(),
            'xunit': self._get_xunit_templates(),
            'mocha': self._get_mocha_templates(),
            'cypress': self._get_cypress_templates()
        }
    
    def generate_framework_tests(self, analysis: Dict, framework: str, test_types: List[str]) -> Dict[str, str]:
        """Generate executable test code for specified framework"""
        if framework not in self.framework_templates:
            return {'error': f'Framework {framework} not supported'}
        
        templates = self.framework_templates[framework]
        generated_tests = {}
        
        for function in analysis.get('functions', []):
            test_class = self._generate_test_class(function, analysis, framework, test_types)
            generated_tests[f"{function['name']}_test"] = test_class
        
        # Generate test suite
        test_suite = self._generate_test_suite(analysis, framework)
        generated_tests['test_suite'] = test_suite
        
        # Generate test configuration
        test_config = self._generate_test_config(analysis, framework)
        generated_tests['test_config'] = test_config
        
        return generated_tests
    
    def _generate_test_class(self, function: Dict, analysis: Dict, framework: str, test_types: List[str]) -> str:
        """Generate test class for a specific function"""
        if framework == 'junit5':
            return self._generate_junit5_test_class(function, analysis, test_types)
        elif framework == 'pytest':
            return self._generate_pytest_test_class(function, analysis, test_types)
        elif framework == 'jest':
            return self._generate_jest_test_class(function, analysis, test_types)
        elif framework == 'testng':
            return self._generate_testng_test_class(function, analysis, test_types)
        elif framework == 'nunit':
            return self._generate_nunit_test_class(function, analysis, test_types)
        elif framework == 'xunit':
            return self._generate_xunit_test_class(function, analysis, test_types)
        else:
            return f"// Test class for {function['name']} - {framework} not implemented"
    
    def _generate_junit5_test_class(self, function: Dict, analysis: Dict, test_types: List[str]) -> str:
        """Generate JUnit 5 test class"""
        class_name = f"{function['name'].title()}Test"
        
        test_methods = []
        
        # Positive test
        if 'unit' in test_types:
            test_methods.append(f"""
    @Test
    @DisplayName("Test {function['name']} with valid inputs")
    void test{function['name'].title()}ValidInput() {{
        // Arrange
        {self._generate_test_data_setup(function, 'positive', 'java')}
        
        // Act
        var result = {function['name']}({self._generate_method_call_params(function)});
        
        // Assert
        assertNotNull(result);
        {self._generate_assertions(function, 'positive', 'java')}
    }}""")
        
        # Negative test
        if 'unit' in test_types:
            test_methods.append(f"""
    @Test
    @DisplayName("Test {function['name']} with invalid inputs")
    void test{function['name'].title()}InvalidInput() {{
        // Arrange
        {self._generate_test_data_setup(function, 'negative', 'java')}
        
        // Act & Assert
        assertThrows(IllegalArgumentException.class, () -> {{
            {function['name']}({self._generate_method_call_params(function, 'invalid')});
        }});
    }}""")
        
        # Performance test
        if 'performance' in test_types:
            test_methods.append(f"""
    @Test
    @DisplayName("Test {function['name']} performance")
    @Timeout(value = 5, unit = TimeUnit.SECONDS)
    void test{function['name'].title()}Performance() {{
        // Arrange
        {self._generate_test_data_setup(function, 'performance', 'java')}
        
        // Act
        long startTime = System.nanoTime();
        var result = {function['name']}({self._generate_method_call_params(function)});
        long endTime = System.nanoTime();
        
        // Assert
        assertNotNull(result);
        assertTrue((endTime - startTime) < 1_000_000_000); // Less than 1 second
    }}""")
        
        return f"""
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Timeout;
import static org.junit.jupiter.api.Assertions.*;
import java.util.concurrent.TimeUnit;

@DisplayName("{function['name'].title()} Test Suite")
class {class_name} {{
    
    @BeforeEach
    void setUp() {{
        // Initialize test environment
    }}
    
    @AfterEach
    void tearDown() {{
        // Clean up test environment
    }}
    {''.join(test_methods)}
}}"""
    
    def _generate_pytest_test_class(self, function: Dict, analysis: Dict, test_types: List[str]) -> str:
        """Generate pytest test class"""
        test_methods = []
        
        # Positive test
        if 'unit' in test_types:
            test_methods.append(f"""
def test_{function['name']}_valid_input():
    \"\"\"Test {function['name']} with valid inputs\"\"\"
    # Arrange
    {self._generate_test_data_setup(function, 'positive', 'python')}
    
    # Act
    result = {function['name']}({self._generate_method_call_params(function)})
    
    # Assert
    assert result is not None
    {self._generate_assertions(function, 'positive', 'python')}""")
        
        # Negative test
        if 'unit' in test_types:
            test_methods.append(f"""
def test_{function['name']}_invalid_input():
    \"\"\"Test {function['name']} with invalid inputs\"\"\"
    # Arrange
    {self._generate_test_data_setup(function, 'negative', 'python')}
    
    # Act & Assert
    with pytest.raises(ValueError):
        {function['name']}({self._generate_method_call_params(function, 'invalid')})""")
        
        # Performance test
        if 'performance' in test_types:
            test_methods.append(f"""
def test_{function['name']}_performance():
    \"\"\"Test {function['name']} performance\"\"\"
    import time
    
    # Arrange
    {self._generate_test_data_setup(function, 'performance', 'python')}
    
    # Act
    start_time = time.time()
    result = {function['name']}({self._generate_method_call_params(function)})
    end_time = time.time()
    
    # Assert
    assert result is not None
    assert (end_time - start_time) < 1.0  # Less than 1 second""")
        
        return f"""
import pytest
import time
from unittest.mock import Mock, patch

class Test{function['name'].title()}:
    \"\"\"Test suite for {function['name']} function\"\"\"
    
    def setup_method(self):
        \"\"\"Set up test environment\"\"\"
        pass
    
    def teardown_method(self):
        \"\"\"Clean up test environment\"\"\"
        pass
    {''.join(test_methods)}"""
    
    def _generate_jest_test_class(self, function: Dict, analysis: Dict, test_types: List[str]) -> str:
        """Generate Jest test class"""
        test_methods = []
        
        # Positive test
        if 'unit' in test_types:
            test_methods.append(f"""
  test('{function['name']} should work with valid inputs', () => {{
    // Arrange
    {self._generate_test_data_setup(function, 'positive', 'javascript')}
    
    // Act
    const result = {function['name']}({self._generate_method_call_params(function)});
    
    // Assert
    expect(result).toBeDefined();
    {self._generate_assertions(function, 'positive', 'javascript')}
  }});""")
        
        # Negative test
        if 'unit' in test_types:
            test_methods.append(f"""
  test('{function['name']} should throw error with invalid inputs', () => {{
    // Arrange
    {self._generate_test_data_setup(function, 'negative', 'javascript')}
    
    // Act & Assert
    expect(() => {{
      {function['name']}({self._generate_method_call_params(function, 'invalid')});
    }}).toThrow();
  }});""")
        
        # Async test if needed
        if analysis.get('has_async_operations'):
            test_methods.append(f"""
  test('{function['name']} should handle async operations', async () => {{
    // Arrange
    {self._generate_test_data_setup(function, 'async', 'javascript')}
    
    // Act
    const result = await {function['name']}({self._generate_method_call_params(function)});
    
    // Assert
    expect(result).toBeDefined();
  }});""")
        
        return f"""
describe('{function['name']} Test Suite', () => {{
  beforeEach(() => {{
    // Set up test environment
  }});
  
  afterEach(() => {{
    // Clean up test environment
  }});
  {''.join(test_methods)}
}});"""
    
    def _generate_testng_test_class(self, function: Dict, analysis: Dict, test_types: List[str]) -> str:
        """Generate TestNG test class"""
        return f"""
import org.testng.annotations.*;
import static org.testng.Assert.*;

public class {function['name'].title()}Test {{
    
    @BeforeMethod
    public void setUp() {{
        // Initialize test environment
    }}
    
    @AfterMethod
    public void tearDown() {{
        // Clean up test environment
    }}
    
    @Test(description = "Test {function['name']} with valid inputs")
    public void test{function['name'].title()}ValidInput() {{
        // Test implementation
    }}
    
    @Test(description = "Test {function['name']} with invalid inputs", 
          expectedExceptions = IllegalArgumentException.class)
    public void test{function['name'].title()}InvalidInput() {{
        // Test implementation
    }}
}}"""
    
    def _generate_nunit_test_class(self, function: Dict, analysis: Dict, test_types: List[str]) -> str:
        """Generate NUnit test class"""
        return f"""
using NUnit.Framework;

[TestFixture]
public class {function['name'].title()}Tests
{{
    [SetUp]
    public void SetUp()
    {{
        // Initialize test environment
    }}
    
    [TearDown]
    public void TearDown()
    {{
        // Clean up test environment
    }}
    
    [Test]
    [Description("Test {function['name']} with valid inputs")]
    public void Test{function['name'].title()}ValidInput()
    {{
        // Test implementation
    }}
    
    [Test]
    [Description("Test {function['name']} with invalid inputs")]
    public void Test{function['name'].title()}InvalidInput()
    {{
        // Test implementation
    }}
}}"""
    
    def _generate_xunit_test_class(self, function: Dict, analysis: Dict, test_types: List[str]) -> str:
        """Generate xUnit test class"""
        return f"""
using Xunit;

public class {function['name'].title()}Tests
{{
    [Fact]
    public void Test{function['name'].title()}ValidInput()
    {{
        // Arrange
        
        // Act
        
        // Assert
    }}
    
    [Fact]
    public void Test{function['name'].title()}InvalidInput()
    {{
        // Arrange
        
        // Act & Assert
        Assert.Throws<ArgumentException>(() => {{
            // Test implementation
        }});
    }}
}}"""
    
    def _generate_test_data_setup(self, function: Dict, test_type: str, language: str) -> str:
        """Generate test data setup code"""
        if language == 'java':
            if test_type == 'positive':
                return "// Set up valid test data\nString validInput = \"test\";\nint validNumber = 42;"
            elif test_type == 'negative':
                return "// Set up invalid test data\nString invalidInput = null;\nint invalidNumber = -1;"
            else:
                return "// Set up test data"
        elif language == 'python':
            if test_type == 'positive':
                return "# Set up valid test data\nvalid_input = 'test'\nvalid_number = 42"
            elif test_type == 'negative':
                return "# Set up invalid test data\ninvalid_input = None\ninvalid_number = -1"
            else:
                return "# Set up test data"
        elif language == 'javascript':
            if test_type == 'positive':
                return "// Set up valid test data\nconst validInput = 'test';\nconst validNumber = 42;"
            elif test_type == 'negative':
                return "// Set up invalid test data\nconst invalidInput = null;\nconst invalidNumber = -1;"
            else:
                return "// Set up test data"
        
        return "// Set up test data"
    
    def _generate_method_call_params(self, function: Dict, param_type: str = 'valid') -> str:
        """Generate method call parameters"""
        params = function.get('parameters', [])
        if not params:
            return ""
        
        if param_type == 'invalid':
            return "null, -1"
        else:
            param_names = [param['name'] for param in params]
            return ", ".join(param_names)
    
    def _generate_assertions(self, function: Dict, test_type: str, language: str) -> str:
        """Generate assertion statements"""
        if language == 'java':
            return "// Add specific assertions based on expected behavior"
        elif language == 'python':
            return "# Add specific assertions based on expected behavior"
        elif language == 'javascript':
            return "// Add specific assertions based on expected behavior"
        
        return "// Add assertions"
    
    def _generate_test_suite(self, analysis: Dict, framework: str) -> str:
        """Generate test suite configuration"""
        if framework == 'junit5':
            return """
@Suite
@SelectClasses({
    // Add test classes here
})
public class TestSuite {
}"""
        elif framework == 'pytest':
            return """
# pytest.ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short --strict-markers
markers =
    unit: Unit tests
    integration: Integration tests
    performance: Performance tests
"""
        elif framework == 'jest':
            return """
// jest.config.js
module.exports = {
  testEnvironment: 'node',
  collectCoverage: true,
  coverageDirectory: 'coverage',
  testMatch: ['**/__tests__/**/*.js', '**/?(*.)+(spec|test).js'],
  coverageReporters: ['text', 'lcov', 'html']
};"""
        
        return "// Test suite configuration"
    
    def _generate_test_config(self, analysis: Dict, framework: str) -> str:
        """Generate test configuration files"""
        if framework == 'junit5':
            return """
<!-- pom.xml test dependencies -->
<dependencies>
    <dependency>
        <groupId>org.junit.jupiter</groupId>
        <artifactId>junit-jupiter</artifactId>
        <version>5.8.2</version>
        <scope>test</scope>
    </dependency>
    <dependency>
        <groupId>org.mockito</groupId>
        <artifactId>mockito-core</artifactId>
        <version>4.6.1</version>
        <scope>test</scope>
    </dependency>
</dependencies>"""
        elif framework == 'pytest':
            return """
# requirements-test.txt
pytest>=7.0.0
pytest-cov>=3.0.0
pytest-mock>=3.7.0
pytest-xdist>=2.5.0
pytest-html>=3.1.0"""
        elif framework == 'jest':
            return """
{
  "devDependencies": {
    "jest": "^28.1.0",
    "@types/jest": "^28.1.0",
    "jest-environment-node": "^28.1.0"
  },
  "scripts": {
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage"
  }
}"""
        
        return "# Test configuration"
    
    def _get_junit5_templates(self) -> Dict:
        """Get JUnit 5 templates"""
        return {
            'test_class': 'junit5_test_class_template',
            'test_method': 'junit5_test_method_template',
            'assertions': 'junit5_assertions_template'
        }
    
    def _get_pytest_templates(self) -> Dict:
        """Get pytest templates"""
        return {
            'test_class': 'pytest_test_class_template',
            'test_method': 'pytest_test_method_template',
            'assertions': 'pytest_assertions_template'
        }
    
    def _get_jest_templates(self) -> Dict:
        """Get Jest templates"""
        return {
            'test_class': 'jest_test_class_template',
            'test_method': 'jest_test_method_template',
            'assertions': 'jest_assertions_template'
        }
    
    def _get_testng_templates(self) -> Dict:
        """Get TestNG templates"""
        return {
            'test_class': 'testng_test_class_template',
            'test_method': 'testng_test_method_template',
            'assertions': 'testng_assertions_template'
        }
    
    def _get_nunit_templates(self) -> Dict:
        """Get NUnit templates"""
        return {
            'test_class': 'nunit_test_class_template',
            'test_method': 'nunit_test_method_template',
            'assertions': 'nunit_assertions_template'
        }
    
    def _get_xunit_templates(self) -> Dict:
        """Get xUnit templates"""
        return {
            'test_class': 'xunit_test_class_template',
            'test_method': 'xunit_test_method_template',
            'assertions': 'xunit_assertions_template'
        }
    
    def _get_mocha_templates(self) -> Dict:
        """Get Mocha templates"""
        return {
            'test_class': 'mocha_test_class_template',
            'test_method': 'mocha_test_method_template',
            'assertions': 'mocha_assertions_template'
        }
    
    def _get_cypress_templates(self) -> Dict:
        """Get Cypress templates"""
        return {
            'test_class': 'cypress_test_class_template',
            'test_method': 'cypress_test_method_template',
            'assertions': 'cypress_assertions_template'
        }