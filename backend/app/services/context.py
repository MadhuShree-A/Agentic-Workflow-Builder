import re
from typing import Optional

class ContextManager:
    """Manages context passing between workflow steps."""
    
    CONTEXT_PLACEHOLDER = "{{PREVIOUS_OUTPUT}}"
    STEP_OUTPUT_PLACEHOLDER = "{{STEP_{}_OUTPUT}}"
    
    @staticmethod
    def inject_context(prompt: str, previous_output: str, step_outputs: dict = None) -> str:
        """
        Inject context from previous steps into the current prompt.
        
        Args:
            prompt: The current step's prompt template
            previous_output: Output from the immediately previous step
            step_outputs: Dict of all previous step outputs {step_order: output}
        
        Returns:
            The prompt with context injected
        """
        result = prompt
        
        # Replace {{PREVIOUS_OUTPUT}} placeholder
        if ContextManager.CONTEXT_PLACEHOLDER in result:
            result = result.replace(
                ContextManager.CONTEXT_PLACEHOLDER, 
                previous_output or ""
            )
        elif previous_output:
            # If no placeholder but we have previous output, prepend it
            result = f"Previous step output:\n{previous_output}\n\n{result}"
        
        # Replace {{STEP_N_OUTPUT}} placeholders
        if step_outputs:
            for step_order, output in step_outputs.items():
                placeholder = ContextManager.STEP_OUTPUT_PLACEHOLDER.format(step_order)
                result = result.replace(placeholder, output or "")
        
        return result
    
    @staticmethod
    def extract_context(response: str, extraction_type: str = "full") -> str:
        """
        Extract relevant context from a step's response.
        
        Args:
            response: The full LLM response
            extraction_type: Type of extraction ("full", "code", "json", "summary")
        
        Returns:
            Extracted context string
        """
        if extraction_type == "full":
            return response
        
        if extraction_type == "code":
            return ContextManager._extract_code(response)
        
        if extraction_type == "json":
            return ContextManager._extract_json(response)
        
        if extraction_type == "summary":
            # For now, just return first 500 chars
            # In production, could use LLM to summarize
            return response[:500] + "..." if len(response) > 500 else response
        
        return response
    
    @staticmethod
    def _extract_code(response: str) -> str:
        """Extract code blocks from response."""
        # Match markdown code blocks
        code_pattern = r'```(?:\w+)?\n([\s\S]*?)```'
        matches = re.findall(code_pattern, response)
        
        if matches:
            return "\n\n".join(matches)
        
        # If no code blocks, return original
        return response
    
    @staticmethod
    def _extract_json(response: str) -> str:
        """Extract JSON from response."""
        import json
        
        # Try to find JSON objects or arrays
        patterns = [r'\{[\s\S]*\}', r'\[[\s\S]*\]']
        
        for pattern in patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                try:
                    # Validate it's proper JSON
                    json.loads(match)
                    return match
                except json.JSONDecodeError:
                    continue
        
        return response

context_manager = ContextManager()
