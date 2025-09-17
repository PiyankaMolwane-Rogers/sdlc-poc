/**
 * CRITICAL FIX: Node.js Data Loss Issue
 * 
 * PROBLEM: Node.js only processes 3 sections instead of 12 individual test cases
 * SOLUTION: Update Node.js to use structured_test_cases from Python
 */

// 1. IMMEDIATE FIX for tenant.controller.js (around line 150-180)

// REPLACE THIS CODE:
/*
if (data.output_response.formatted_excel_data) {
    console.log('Using pre-formatted Excel data from ML response');
    data.output_response.test_case_generation = data.output_response.formatted_excel_data;
} else if (data.output_response.test_case_generation) {
    console.log('=== RAW TEST CASE GENERATION DATA ===');
    console.log('Test Cases Count:', data.output_response.test_case_generation.length);
    
    // Format and log Excel output
    const { TestCaseFormatter } = require('../utils/test-case-formatter');
    const formatter = new TestCaseFormatter();
    const formattedData = formatter.formatForExcel(data);
    
    // Replace raw data with formatted data
    data.output_response.test_case_generation = formattedData.excelData;
}
*/

// WITH THIS FIXED CODE:
const fixedCode = `
// PRIORITY 1: Use structured_test_cases if available (contains all 12 test cases)
if (data.output_response.structured_test_cases && data.output_response.structured_test_cases.length > 0) {
    console.log('✅ USING STRUCTURED TEST CASES FROM PYTHON');
    console.log('Structured Test Cases Count:', data.output_response.structured_test_cases.length);
    
    // Use structured test cases directly - they're already in correct format
    data.output_response.test_case_generation = data.output_response.structured_test_cases;
    
    console.log('=== STRUCTURED TEST CASES DATA ===');
    console.log('Total Cases:', data.output_response.structured_test_cases.length);
    console.log('Sample Case:', JSON.stringify(data.output_response.structured_test_cases[0], null, 2));
    console.log('=== END STRUCTURED DATA ===');
}
// PRIORITY 2: Use formatted_excel_data if available
else if (data.output_response.formatted_excel_data) {
    console.log('Using pre-formatted Excel data from ML response');
    data.output_response.test_case_generation = data.output_response.formatted_excel_data;
} 
// PRIORITY 3: Process raw test_case_generation (fallback)
else if (data.output_response.test_case_generation) {
    console.log('⚠️ FALLBACK: Processing raw test_case_generation');
    console.log('Raw Sections Count:', data.output_response.test_case_generation.length);
    
    // Check if sections contain parsed_test_cases
    let totalParsedCases = 0;
    const allParsedCases = [];
    
    for (const section of data.output_response.test_case_generation) {
        if (section.parsed_test_cases && Array.isArray(section.parsed_test_cases)) {
            totalParsedCases += section.parsed_test_cases.length;
            allParsedCases.push(...section.parsed_test_cases);
        }
    }
    
    if (allParsedCases.length > 0) {
        console.log('✅ FOUND PARSED TEST CASES IN SECTIONS');
        console.log('Total Parsed Cases:', allParsedCases.length);
        
        // Use parsed test cases directly
        data.output_response.test_case_generation = allParsedCases;
    } else {
        console.log('⚠️ NO PARSED CASES FOUND, USING FORMATTER');
        
        // Format using existing formatter
        const { TestCaseFormatter } = require('../utils/test-case-formatter');
        const formatter = new TestCaseFormatter();
        const formattedData = formatter.formatForExcel(data);
        
        console.log('Formatted Cases Count:', formattedData.excelData.length);
        data.output_response.test_case_generation = formattedData.excelData;
    }
}
`;

console.log("CRITICAL FIX NEEDED:");
console.log("1. Replace the code in tenant.controller.js around line 150-180");
console.log("2. This will fix the data loss from 12 cases to 3 cases");
console.log("3. Node.js will now use structured_test_cases from Python");

module.exports = { fixedCode };