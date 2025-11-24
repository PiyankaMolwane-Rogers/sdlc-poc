"""
Debug Logger for BRD Generation
Tracks every function call, input, output, and prompt
"""

import json
import time
from datetime import datetime

class BRDDebugLogger:
    """Comprehensive logger for BRD generation process"""
    
    def __init__(self, log_file="brd_generation_debug.log"):
        self.log_file = log_file
        self.start_time = time.time()
        self.step_counter = 0
        self.clear_log()
    
    def clear_log(self):
        """Clear previous log"""
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write("="*100 + "\n")
            f.write(f"BRD GENERATION DEBUG LOG - {datetime.now()}\n")
            f.write("="*100 + "\n\n")
    
    def log_step(self, step_name, data):
        """Log a step with data"""
        self.step_counter += 1
        elapsed = time.time() - self.start_time
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write("\n" + "="*100 + "\n")
            f.write(f"STEP {self.step_counter}: {step_name}\n")
            f.write(f"Time: {elapsed:.2f}s\n")
            f.write("="*100 + "\n\n")
            
            if isinstance(data, dict):
                for key, value in data.items():
                    f.write(f"{key}:\n")
                    if isinstance(value, str) and len(value) > 500:
                        f.write(f"{value[:500]}...\n[TRUNCATED - Total length: {len(value)} chars]\n\n")
                    else:
                        f.write(f"{value}\n\n")
            else:
                f.write(f"{data}\n\n")
    
    def log_function_call(self, function_name, inputs, outputs=None):
        """Log function call with inputs and outputs"""
        self.step_counter += 1
        elapsed = time.time() - self.start_time
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write("\n" + "-"*100 + "\n")
            f.write(f"FUNCTION CALL {self.step_counter}: {function_name}()\n")
            f.write(f"Time: {elapsed:.2f}s\n")
            f.write("-"*100 + "\n\n")
            
            f.write("INPUTS:\n")
            if isinstance(inputs, dict):
                for key, value in inputs.items():
                    if isinstance(value, str) and len(value) > 300:
                        f.write(f"  {key}: {value[:300]}... [Length: {len(value)}]\n")
                    else:
                        f.write(f"  {key}: {value}\n")
            else:
                f.write(f"  {inputs}\n")
            
            if outputs is not None:
                f.write("\nOUTPUTS:\n")
                if isinstance(outputs, str) and len(outputs) > 500:
                    f.write(f"{outputs[:500]}...\n[TRUNCATED - Total length: {len(outputs)} chars]\n")
                else:
                    f.write(f"{outputs}\n")
            
            f.write("\n")
    
    def log_prompt(self, prompt_type, prompt_content, response=None):
        """Log LLM prompt and response"""
        self.step_counter += 1
        elapsed = time.time() - self.start_time
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write("\n" + "🤖"*50 + "\n")
            f.write(f"LLM CALL {self.step_counter}: {prompt_type}\n")
            f.write(f"Time: {elapsed:.2f}s\n")
            f.write("🤖"*50 + "\n\n")
            
            f.write("PROMPT SENT TO LLM:\n")
            f.write("-"*100 + "\n")
            f.write(f"{prompt_content}\n")
            f.write("-"*100 + "\n\n")
            
            if response:
                f.write("LLM RESPONSE:\n")
                f.write("-"*100 + "\n")
                if len(response) > 1000:
                    f.write(f"{response[:1000]}...\n[TRUNCATED - Total length: {len(response)} chars]\n")
                else:
                    f.write(f"{response}\n")
                f.write("-"*100 + "\n\n")
    
    def log_summary(self, final_output):
        """Log final summary"""
        elapsed = time.time() - self.start_time
        
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write("\n" + "="*100 + "\n")
            f.write("FINAL SUMMARY\n")
            f.write("="*100 + "\n\n")
            f.write(f"Total Time: {elapsed:.2f}s\n")
            f.write(f"Total Steps: {self.step_counter}\n")
            f.write(f"Output Length: {len(final_output)} characters\n\n")
            f.write("FINAL OUTPUT:\n")
            f.write("-"*100 + "\n")
            if len(final_output) > 2000:
                f.write(f"{final_output[:2000]}...\n[TRUNCATED - See full output in response]\n")
            else:
                f.write(f"{final_output}\n")
            f.write("-"*100 + "\n")

# Global logger instance
debug_logger = None

def init_debug_logger():
    """Initialize debug logger"""
    global debug_logger
    debug_logger = BRDDebugLogger()
    return debug_logger

def get_debug_logger():
    """Get debug logger instance"""
    global debug_logger
    if debug_logger is None:
        debug_logger = init_debug_logger()
    return debug_logger
