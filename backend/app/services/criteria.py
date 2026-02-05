import re
import json
from typing import Tuple

class CriteriaEvaluator:
    """Evaluates completion criteria for step outputs."""
    
    @staticmethod
    def evaluate(criteria_type: str, criteria_value: str, response: str) -> Tuple[bool, str]:
        """
        Evaluate if the response meets the completion criteria.
        
        Returns:
            Tuple of (passed: bool, message: str)
        """
        evaluators = {
            "contains": CriteriaEvaluator._evaluate_contains,
            "regex": CriteriaEvaluator._evaluate_regex,
            "json": CriteriaEvaluator._evaluate_json,
            "llm_judge": CriteriaEvaluator._evaluate_llm_judge,
        }
        
        evaluator = evaluators.get(criteria_type, CriteriaEvaluator._evaluate_default)
        return evaluator(criteria_value, response)
    
    @staticmethod
    def _evaluate_contains(value: str, response: str) -> Tuple[bool, str]:
        """Check if response contains the specified text."""
        if not value:
            return True, "No criteria value specified, auto-pass"
        
        contains = value.lower() in response.lower()
        if contains:
            return True, f'Found "{value}" in response'
        return False, f'"{value}" not found in response'
    
    @staticmethod
    def _evaluate_regex(pattern: str, response: str) -> Tuple[bool, str]:
        """Check if response matches the regex pattern."""
        if not pattern:
            return True, "No regex pattern specified, auto-pass"
        
        try:
            regex = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            match = regex.search(response)
            if match:
                return True, f"Regex matched: {match.group()[:50]}..."
            return False, "Regex pattern did not match"
        except re.error as e:
            return False, f"Invalid regex pattern: {str(e)}"
    
    @staticmethod
    def _evaluate_json(value: str, response: str) -> Tuple[bool, str]:
        """Check if response contains valid JSON."""
        # First try parsing the entire response
        try:
            json.loads(response)
            return True, "Response is valid JSON"
        except json.JSONDecodeError:
            pass
        
        # Try to find JSON in the response
        json_patterns = [
            r'\{[\s\S]*\}',  # Object
            r'\[[\s\S]*\]',  # Array
        ]
        
        for pattern in json_patterns:
            matches = re.findall(pattern, response)
            for match in matches:
                try:
                    json.loads(match)
                    return True, "Found valid JSON in response"
                except json.JSONDecodeError:
                    continue
        
        return False, "No valid JSON found in response"
    
    @staticmethod
    def _evaluate_llm_judge(criteria: str, response: str) -> Tuple[bool, str]:
        """
        Use LLM to judge if the response meets criteria.
        For simplicity, this checks if response is non-empty and substantial.
        In production, this would call another LLM.
        """
        if not response or len(response.strip()) < 10:
            return False, "Response too short or empty"
        
        # Basic quality checks
        if response.strip():
            return True, "LLM judge: Response appears valid"
        
        return False, "LLM judge: Response failed validation"
    
    @staticmethod
    def _evaluate_default(value: str, response: str) -> Tuple[bool, str]:
        """Default evaluator - always passes if response exists."""
        if response and response.strip():
            return True, "Response received (no specific criteria)"
        return False, "Empty response"

criteria_evaluator = CriteriaEvaluator()
