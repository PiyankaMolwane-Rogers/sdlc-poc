"""
Complete Functionality Tester
Tests: AI Page Analysis, Universal Processing, AI Section Filtering, 
Smart Context Processing, Enhanced Prompts, and New Context Analysis
"""

import os
import sys
import json
import time
from typing import Dict, Any, List

# Mock APIM for testing (replace with real APIM when ready)
def mock_apim_adapter_view(prompt_input):
    """Mock APIM adapter for testing"""
    print(f"\n🤖 MOCK APIM CALL:")
    print(f"   Prompt length: {len(prompt_input)} characters")
    print(f"   Prompt preview: {prompt_input[:200]}...")
    
    # Simulate AI response based on prompt content
    if "language" in prompt_input.lower():
        return '{"primary_language": "english", "secondary_languages": [], "is_multilingual": false, "confidence": 0.9}'
    elif "security" in prompt_input.lower():
        return '{"is_safe": true, "threat_level": "none", "confidence": 0.8}'
    elif "content" in prompt_input.lower():
        return '{"category": "specific", "specificity": "high", "confidence": 0.85}'
    elif "page" in prompt_input.lower():
        return '{"useful": true, "reason": "Contains technical specifications", "confidence": 0.9}'
    elif "section" in prompt_input.lower():
        return 'EXCELLENT|Contains specific API endpoints and validation rules'
    else:
        return "Generated test case scenarios based on the provided context and document content."

class CompleteFunctionalityTester:
    """Complete testing framework for all functionalities"""
    
    def __init__(self):
        self.test_results = {}
        
    def test_complete_pipeline(self, file_path: str, context: str, document_type: str = "hld"):
        """Test the complete pipeline with real file and context"""
        
        print("🧪 COMPLETE FUNCTIONALITY TESTING FRAMEWORK")
        print("=" * 80)
        print(f"📁 File: {file_path}")
        print(f"📝 Context: {context}")
        print(f"📋 Document Type: {document_type}")
        print("=" * 80)
        
        # STEP 1: AI Page Analysis
        print("\n🔍 STEP 1: AI PAGE ANALYSIS")
        print("-" * 40)
        page_analysis_result = self.test_ai_page_analysis(file_path, context)
        
        # STEP 2: Universal Document Processing
        print("\n📄 STEP 2: UNIVERSAL DOCUMENT PROCESSING")
        print("-" * 40)
        universal_processing_result = self.test_universal_processing(file_path, page_analysis_result)
        
        # STEP 3: AI Section Filtering
        print("\n🎯 STEP 3: AI SECTION FILTERING")
        print("-" * 40)
        section_filtering_result = self.test_ai_section_filtering(universal_processing_result['sections'], context)
        
        # STEP 4: Smart Context Processing
        print("\n🧠 STEP 4: SMART CONTEXT PROCESSING")
        print("-" * 40)
        context_processing_result = self.test_smart_context_processing(context, page_analysis_result.get('filtered_content', ''))
        
        # STEP 5: Enhanced Prompt Generation
        print("\n📝 STEP 5: ENHANCED PROMPT GENERATION")
        print("-" * 40)
        prompt_result = self.test_enhanced_prompt_generation(context_processing_result, section_filtering_result, document_type)
        
        # STEP 6: New Context Analysis Functionality
        print("\n🔍 STEP 6: NEW CONTEXT ANALYSIS FUNCTIONALITY")
        print("-" * 40)
        new_context_result = self.test_new_context_analysis(context, {'type': document_type, 'file_path': file_path})
        
        # STEP 7: Final Integration Test
        print("\n🎯 STEP 7: INTEGRATION TEST")
        print("-" * 40)
        integration_result = self.test_integration(
            page_analysis_result, universal_processing_result, section_filtering_result,
            context_processing_result, prompt_result, new_context_result
        )
        
        # STEP 8: Summary
        print("\n📊 TESTING SUMMARY")
        print("=" * 80)
        self.print_testing_summary()
        
        return integration_result
    
    def test_ai_page_analysis(self, file_path: str, context: str) -> Dict[str, Any]:
        """Test AI Page Analysis functionality"""
        
        print(f"📥 INPUT:")
        print(f"   File Path: {file_path}")
        print(f"   Context: {context[:100]}...")
        print(f"   File exists: {os.path.exists(file_path) if file_path else False}")
        
        try:
            # Simulate reading document pages
            if file_path and os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # Simulate page splitting
                pages = [content[i:i+2000] for i in range(0, len(content), 2000)]
                print(f"   📄 Document split into {len(pages)} pages")
                
                useful_pages = []
                for i, page in enumerate(pages[:3]):  # Test first 3 pages
                    print(f"\n   🔍 Analyzing Page {i+1}:")
                    print(f"      Page length: {len(page)} characters")
                    print(f"      Page preview: {page[:100]}...")
                    
                    # AI analysis prompt
                    page_prompt = f"""Analyze if this page is useful for test case generation:
                    
CONTEXT: {context}
PAGE_CONTENT: {page[:500]}

Is this page useful? Respond with JSON:
{{"useful": true/false, "reason": "explanation", "confidence": 0.0-1.0}}"""
                    
                    print(f"      🤖 Calling AI for page analysis...")
                    ai_response = mock_apim_adapter_view(page_prompt)
                    print(f"      📤 AI Response: {ai_response}")
                    
                    try:
                        page_analysis = json.loads(ai_response)
                        if page_analysis.get('useful', True):
                            useful_pages.append(page)
                            print(f"      ✅ Page {i+1}: USEFUL - {page_analysis.get('reason', 'No reason')}")
                        else:
                            print(f"      ❌ Page {i+1}: NOT USEFUL - {page_analysis.get('reason', 'No reason')}")
                    except:
                        useful_pages.append(page)  # Fallback
                        print(f"      ⚠️ Page {i+1}: JSON parse failed, including by default")
                
                filtered_content = "\n\n=== PAGE BREAK ===\n\n".join(useful_pages)
                
                result = {
                    'total_pages': len(pages),
                    'useful_pages': len(useful_pages),
                    'filtered_content': filtered_content,
                    'success': True
                }
                
            else:
                print(f"   ❌ File not found or invalid path")
                result = {
                    'total_pages': 0,
                    'useful_pages': 0,
                    'filtered_content': '',
                    'success': False,
                    'error': 'File not found'
                }
        
        except Exception as e:
            print(f"   ❌ Error in AI page analysis: {e}")
            result = {
                'success': False,
                'error': str(e)
            }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Total Pages: {result.get('total_pages', 0)}")
        print(f"   Useful Pages: {result.get('useful_pages', 0)}")
        print(f"   Filtered Content Length: {len(result.get('filtered_content', ''))}")
        
        self.test_results['ai_page_analysis'] = result
        return result
    
    def test_universal_processing(self, file_path: str, page_analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Test Universal Document Processing"""
        
        print(f"📥 INPUT:")
        print(f"   File Path: {file_path}")
        print(f"   Page Analysis Success: {page_analysis_result.get('success', False)}")
        print(f"   Filtered Content Available: {len(page_analysis_result.get('filtered_content', '')) > 0}")
        
        try:
            # Use filtered content if available, otherwise original file
            if page_analysis_result.get('filtered_content'):
                content_to_process = page_analysis_result['filtered_content']
                print(f"   ✅ Using AI-filtered content ({len(content_to_process)} chars)")
            elif file_path and os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content_to_process = f.read()
                print(f"   ⚠️ Using original file content ({len(content_to_process)} chars)")
            else:
                content_to_process = "No content available"
                print(f"   ❌ No content available for processing")
            
            # Simulate section extraction
            print(f"\n   🔍 Extracting sections from content...")
            
            # Simple section detection (simulate heading-based extraction)
            sections = []
            lines = content_to_process.split('\n')
            current_section = {'heading': 'Introduction', 'paragraphs': []}
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Simple heading detection
                if (len(line) < 100 and 
                    (line.isupper() or 
                     line.startswith(('1.', '2.', '3.', '4.', '5.')) or
                     any(word in line.lower() for word in ['section', 'chapter', 'overview', 'requirements', 'api', 'authentication']))):
                    
                    # Save previous section
                    if current_section['paragraphs']:
                        sections.append(current_section)
                    
                    # Start new section
                    current_section = {'heading': line, 'paragraphs': []}
                    print(f"      📋 Found section: {line}")
                else:
                    current_section['paragraphs'].append(line)
            
            # Add last section
            if current_section['paragraphs']:
                sections.append(current_section)
            
            # Limit sections for testing
            sections = sections[:10]  # Max 10 sections
            
            result = {
                'sections': sections,
                'total_sections': len(sections),
                'processing_method': 'ai_filtered' if page_analysis_result.get('filtered_content') else 'original_file',
                'success': True
            }
            
        except Exception as e:
            print(f"   ❌ Error in universal processing: {e}")
            result = {
                'sections': [],
                'success': False,
                'error': str(e)
            }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Total Sections: {result.get('total_sections', 0)}")
        print(f"   Processing Method: {result.get('processing_method', 'unknown')}")
        
        # Show first few sections
        for i, section in enumerate(result.get('sections', [])[:3]):
            print(f"   Section {i+1}: {section['heading']} ({len(section['paragraphs'])} paragraphs)")
        
        self.test_results['universal_processing'] = result
        return result
    
    def test_ai_section_filtering(self, sections: List[Dict[str, Any]], context: str) -> Dict[str, Any]:
        """Test AI Section Filtering"""
        
        print(f"📥 INPUT:")
        print(f"   Total Sections: {len(sections)}")
        print(f"   Context: {context[:100]}...")
        
        try:
            filtered_sections = []
            
            for i, section in enumerate(sections):
                print(f"\n   🔍 Analyzing Section {i+1}: {section['heading']}")
                
                section_content = '\n'.join(section.get('paragraphs', []))[:1000]  # Limit for efficiency
                print(f"      Content length: {len(section_content)} characters")
                print(f"      Content preview: {section_content[:100]}...")
                
                # AI section analysis
                section_prompt = f"""Analyze this section for test case generation:

CONTEXT: {context}
SECTION: {section['heading']}
CONTENT: {section_content}

Rate suitability for test case generation:
- EXCELLENT: Specific requirements, APIs, workflows
- GOOD: Functional requirements, business rules
- POOR: Background info, non-testable content

Format: RATING|REASON"""
                
                print(f"      🤖 Calling AI for section analysis...")
                ai_response = mock_apim_adapter_view(section_prompt)
                print(f"      📤 AI Response: {ai_response}")
                
                # Parse AI response
                if '|' in ai_response:
                    rating, reason = ai_response.split('|', 1)
                    rating = rating.strip().upper()
                    reason = reason.strip()
                else:
                    rating = 'GOOD'  # Default
                    reason = ai_response.strip()
                
                if rating in ['EXCELLENT', 'GOOD']:
                    filtered_sections.append({
                        'section': section,
                        'ai_rating': rating,
                        'ai_reason': reason,
                        'priority': 1 if rating == 'EXCELLENT' else 2
                    })
                    print(f"      ✅ Section {i+1}: {rating} - INCLUDED")
                else:
                    print(f"      ❌ Section {i+1}: {rating} - FILTERED OUT")
            
            # Sort by priority
            filtered_sections.sort(key=lambda x: x['priority'])
            
            result = {
                'original_sections': len(sections),
                'filtered_sections': len(filtered_sections),
                'sections_data': filtered_sections,
                'success': True
            }
            
        except Exception as e:
            print(f"   ❌ Error in AI section filtering: {e}")
            result = {
                'original_sections': len(sections),
                'filtered_sections': 0,
                'sections_data': [],
                'success': False,
                'error': str(e)
            }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Original Sections: {result.get('original_sections', 0)}")
        print(f"   Filtered Sections: {result.get('filtered_sections', 0)}")
        print(f"   Filter Rate: {(result.get('filtered_sections', 0) / max(result.get('original_sections', 1), 1) * 100):.1f}%")
        
        self.test_results['ai_section_filtering'] = result
        return result
    
    def test_smart_context_processing(self, context: str, document_preview: str) -> Dict[str, Any]:
        """Test Smart Context Processing"""
        
        print(f"📥 INPUT:")
        print(f"   Context: {context}")
        print(f"   Context Length: {len(context)} characters")
        print(f"   Document Preview Available: {len(document_preview) > 0}")
        print(f"   Document Preview Length: {len(document_preview)} characters")
        
        try:
            # Step 1: Basic context analysis
            print(f"\n   🔍 Step 1: Basic Context Analysis")
            context_lower = context.lower()
            
            # Language detection
            languages = []
            if any(word in context for word in ['générer', 'cas', 'test']):
                languages.append('french')
            if any(char in context for char in 'प्रमाणीकरण'):
                languages.append('hindi')
            if not languages:
                languages.append('english')
            
            print(f"      Detected languages: {languages}")
            
            # Content type analysis
            if any(word in context_lower for word in ['section', 'chapter', 'authentication', 'api']):
                content_type = 'specific'
                specificity = 'high'
            elif any(word in context_lower for word in ['generate', 'create', 'test cases']):
                content_type = 'generic'
                specificity = 'low'
            else:
                content_type = 'unknown'
                specificity = 'medium'
            
            print(f"      Content type: {content_type}, Specificity: {specificity}")
            
            # Step 2: AI-enhanced analysis
            print(f"\n   🔍 Step 2: AI-Enhanced Analysis")
            
            ai_context_prompt = f"""Analyze this context comprehensively:

CONTEXT: "{context}"
DOCUMENT_PREVIEW: "{document_preview[:500]}"

Provide analysis in JSON:
{{"language": "primary language", "content_type": "generic|specific|targeted", "clarity": "clear|ambiguous", "confidence": 0.0-1.0}}"""
            
            print(f"      🤖 Calling AI for context analysis...")
            ai_response = mock_apim_adapter_view(ai_context_prompt)
            print(f"      📤 AI Response: {ai_response}")
            
            try:
                ai_analysis = json.loads(ai_response)
            except:
                ai_analysis = {
                    'language': languages[0],
                    'content_type': content_type,
                    'clarity': 'clear',
                    'confidence': 0.7
                }
            
            # Step 3: Enhanced context generation
            print(f"\n   🔍 Step 3: Enhanced Context Generation")
            
            enhanced_context = context
            enhancements = []
            
            if ai_analysis.get('content_type') == 'specific':
                enhancements.append("Focus on specific requirements mentioned")
            if len(languages) > 1:
                enhancements.append(f"Generate in multiple languages: {', '.join(languages)}")
            if 'authentication' in context_lower:
                enhancements.append("Emphasize security and authentication testing")
            
            if enhancements:
                enhanced_context += "\n\nENHANCEMENTS:\n" + "\n".join(f"- {e}" for e in enhancements)
            
            print(f"      Applied {len(enhancements)} enhancements")
            
            result = {
                'original_context': context,
                'enhanced_context': enhanced_context,
                'detected_languages': languages,
                'content_type': ai_analysis.get('content_type', content_type),
                'clarity': ai_analysis.get('clarity', 'clear'),
                'enhancements_applied': len(enhancements),
                'ai_confidence': ai_analysis.get('confidence', 0.7),
                'success': True
            }
            
        except Exception as e:
            print(f"   ❌ Error in smart context processing: {e}")
            result = {
                'original_context': context,
                'enhanced_context': context,
                'success': False,
                'error': str(e)
            }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Languages: {result.get('detected_languages', [])}")
        print(f"   Content Type: {result.get('content_type', 'unknown')}")
        print(f"   Clarity: {result.get('clarity', 'unknown')}")
        print(f"   Enhancements: {result.get('enhancements_applied', 0)}")
        print(f"   AI Confidence: {result.get('ai_confidence', 0):.2f}")
        
        self.test_results['smart_context_processing'] = result
        return result
    
    def test_enhanced_prompt_generation(self, context_result: Dict[str, Any], section_result: Dict[str, Any], document_type: str) -> Dict[str, Any]:
        """Test Enhanced Prompt Generation"""
        
        print(f"📥 INPUT:")
        print(f"   Context Processing Success: {context_result.get('success', False)}")
        print(f"   Section Filtering Success: {section_result.get('success', False)}")
        print(f"   Document Type: {document_type}")
        print(f"   Filtered Sections: {section_result.get('filtered_sections', 0)}")
        
        try:
            enhanced_context = context_result.get('enhanced_context', '')
            filtered_sections = section_result.get('sections_data', [])
            
            print(f"\n   🔍 Generating Enhanced Prompts...")
            
            # Base prompt based on document type
            if document_type == 'hld':
                base_prompt = """Generate comprehensive test cases for HLD document.
Focus on technical specifications and API validation."""
            elif document_type == 'user_story':
                base_prompt = """Generate test cases for user stories.
Focus on acceptance criteria and user workflows."""
            else:
                base_prompt = """Generate test cases for the provided document.
Focus on functional requirements and validation."""
            
            print(f"      Base prompt: {base_prompt[:100]}...")
            
            # Enhance with context insights
            context_enhancements = []
            if context_result.get('detected_languages'):
                languages = context_result['detected_languages']
                if len(languages) > 1:
                    context_enhancements.append(f"Generate in languages: {', '.join(languages)}")
                elif languages[0] != 'english':
                    context_enhancements.append(f"Generate in {languages[0]}")
            
            if context_result.get('content_type') == 'specific':
                context_enhancements.append("Focus on specific requirements mentioned in context")
            
            print(f"      Context enhancements: {len(context_enhancements)}")
            
            # Enhance with section insights
            section_enhancements = []
            excellent_sections = [s for s in filtered_sections if s.get('ai_rating') == 'EXCELLENT']
            if excellent_sections:
                section_names = [s['section']['heading'] for s in excellent_sections[:3]]
                section_enhancements.append(f"Prioritize sections: {', '.join(section_names)}")
            
            print(f"      Section enhancements: {len(section_enhancements)}")
            
            # Build final enhanced prompt
            enhanced_prompt = base_prompt
            
            if context_enhancements:
                enhanced_prompt += "\n\nCONTEXT REQUIREMENTS:\n" + "\n".join(f"- {e}" for e in context_enhancements)
            
            if section_enhancements:
                enhanced_prompt += "\n\nSECTION PRIORITIES:\n" + "\n".join(f"- {e}" for e in section_enhancements)
            
            enhanced_prompt += f"\n\nENHANCED CONTEXT:\n{enhanced_context}"
            
            result = {
                'base_prompt': base_prompt,
                'enhanced_prompt': enhanced_prompt,
                'context_enhancements': len(context_enhancements),
                'section_enhancements': len(section_enhancements),
                'total_enhancements': len(context_enhancements) + len(section_enhancements),
                'prompt_length': len(enhanced_prompt),
                'success': True
            }
            
        except Exception as e:
            print(f"   ❌ Error in enhanced prompt generation: {e}")
            result = {
                'base_prompt': '',
                'enhanced_prompt': '',
                'success': False,
                'error': str(e)
            }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Context Enhancements: {result.get('context_enhancements', 0)}")
        print(f"   Section Enhancements: {result.get('section_enhancements', 0)}")
        print(f"   Total Enhancements: {result.get('total_enhancements', 0)}")
        print(f"   Final Prompt Length: {result.get('prompt_length', 0)} characters")
        
        self.test_results['enhanced_prompt_generation'] = result
        return result
    
    def test_new_context_analysis(self, context: str, document_info: Dict[str, Any]) -> Dict[str, Any]:
        """Test New Context Analysis Functionality"""
        
        print(f"📥 INPUT:")
        print(f"   Context: {context}")
        print(f"   Document Info: {document_info}")
        
        try:
            print(f"\n   🔍 Running New Context Analysis...")
            
            # Comprehensive context analysis
            analysis_prompt = f"""Perform comprehensive context analysis:

CONTEXT: "{context}"
DOCUMENT_INFO: {document_info}

Analyze ALL aspects in JSON:
{{
    "language_analysis": {{"primary_language": "language", "confidence": 0.0-1.0}},
    "content_analysis": {{"category": "generic|specific", "confidence": 0.0-1.0}},
    "security_analysis": {{"is_safe": true/false, "confidence": 0.0-1.0}},
    "compatibility_analysis": {{"is_compatible": true/false, "confidence": 0.0-1.0}},
    "final_recommendation": {{"action": "PROCESS|REJECT", "processing_mode": "universal|context_aware"}}
}}"""
            
            print(f"      🤖 Calling AI for comprehensive analysis...")
            ai_response = mock_apim_adapter_view(analysis_prompt)
            print(f"      📤 AI Response: {ai_response}")
            
            try:
                comprehensive_analysis = json.loads(ai_response)
            except:
                # Fallback analysis
                comprehensive_analysis = {
                    "language_analysis": {"primary_language": "english", "confidence": 0.8},
                    "content_analysis": {"category": "specific", "confidence": 0.7},
                    "security_analysis": {"is_safe": True, "confidence": 0.9},
                    "compatibility_analysis": {"is_compatible": True, "confidence": 0.8},
                    "final_recommendation": {"action": "PROCESS", "processing_mode": "context_aware"}
                }
            
            # Extract results
            language_result = comprehensive_analysis.get('language_analysis', {})
            content_result = comprehensive_analysis.get('content_analysis', {})
            security_result = comprehensive_analysis.get('security_analysis', {})
            compatibility_result = comprehensive_analysis.get('compatibility_analysis', {})
            recommendation = comprehensive_analysis.get('final_recommendation', {})
            
            print(f"      Language: {language_result.get('primary_language', 'unknown')}")
            print(f"      Content: {content_result.get('category', 'unknown')}")
            print(f"      Security: {'SAFE' if security_result.get('is_safe', True) else 'UNSAFE'}")
            print(f"      Compatibility: {'COMPATIBLE' if compatibility_result.get('is_compatible', True) else 'INCOMPATIBLE'}")
            print(f"      Recommendation: {recommendation.get('action', 'PROCESS')}")
            
            result = {
                'language_analysis': language_result,
                'content_analysis': content_result,
                'security_analysis': security_result,
                'compatibility_analysis': compatibility_result,
                'final_recommendation': recommendation,
                'overall_confidence': sum([
                    language_result.get('confidence', 0.5),
                    content_result.get('confidence', 0.5),
                    security_result.get('confidence', 0.5),
                    compatibility_result.get('confidence', 0.5)
                ]) / 4,
                'success': True
            }
            
        except Exception as e:
            print(f"   ❌ Error in new context analysis: {e}")
            result = {
                'success': False,
                'error': str(e)
            }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Overall Confidence: {result.get('overall_confidence', 0):.2f}")
        print(f"   Final Action: {result.get('final_recommendation', {}).get('action', 'UNKNOWN')}")
        print(f"   Processing Mode: {result.get('final_recommendation', {}).get('processing_mode', 'UNKNOWN')}")
        
        self.test_results['new_context_analysis'] = result
        return result
    
    def test_integration(self, *args) -> Dict[str, Any]:
        """Test integration of all functionalities"""
        
        print(f"📥 INPUT: Results from all 6 functionalities")
        
        # Check success of all components
        all_results = args
        successful_components = sum(1 for result in all_results if result.get('success', False))
        total_components = len(all_results)
        
        print(f"   Successful Components: {successful_components}/{total_components}")
        
        # Integration success criteria
        integration_success = successful_components >= (total_components * 0.8)  # 80% success rate
        
        result = {
            'total_components': total_components,
            'successful_components': successful_components,
            'success_rate': (successful_components / total_components * 100) if total_components > 0 else 0,
            'integration_success': integration_success,
            'ready_for_production': integration_success and successful_components >= 5
        }
        
        print(f"\n📤 OUTPUT:")
        print(f"   Success Rate: {result['success_rate']:.1f}%")
        print(f"   Integration Success: {result['integration_success']}")
        print(f"   Ready for Production: {result['ready_for_production']}")
        
        self.test_results['integration'] = result
        return result
    
    def print_testing_summary(self):
        """Print comprehensive testing summary"""
        
        print(f"Component Results:")
        for component, result in self.test_results.items():
            status = "✅ PASS" if result.get('success', False) else "❌ FAIL"
            print(f"   {component}: {status}")
            if not result.get('success', False) and 'error' in result:
                print(f"      Error: {result['error']}")
        
        # Overall assessment
        successful = sum(1 for r in self.test_results.values() if r.get('success', False))
        total = len(self.test_results)
        
        print(f"\n🎯 OVERALL ASSESSMENT:")
        print(f"   Success Rate: {successful}/{total} ({successful/total*100:.1f}%)")
        
        if successful/total >= 0.8:
            print("   🎉 READY FOR INTEGRATION!")
        elif successful/total >= 0.6:
            print("   ⚠️ NEEDS MINOR FIXES")
        else:
            print("   🚨 NEEDS MAJOR WORK")

# Main execution
if __name__ == "__main__":
    print("🚀 FUNCTIONALITY TESTER READY")
    print("Please provide:")
    print("1. File path to test document")
    print("2. Context for testing")
    print("3. Document type (hld/user_story/test_scenario)")
    print()
    
    # Get user input
    file_path = input("📁 Enter file path: ").strip()
    context = input("📝 Enter context: ").strip()
    doc_type = input("📋 Enter document type (hld/user_story/test_scenario) [default: hld]: ").strip() or "hld"
    
    print("\n" + "="*80)
    print("🧪 STARTING FUNCTIONALITY TESTING...")
    print("="*80)
    
    # Run tests
    tester = CompleteFunctionalityTester()
    result = tester.test_complete_pipeline(file_path, context, doc_type)
    
    print("\n" + "="*80)
    print("🏁 TESTING COMPLETED!")
    print("="*80)