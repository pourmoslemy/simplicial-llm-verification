"""
Task Definitions for Real LLM Experiments
==========================================

This module defines three concrete tasks for Week 4:
1. MultiHopQA: Multi-hop question answering
2. Code Generation: Requirement consistency checking  
3. Planning: Circular dependency detection
"""

from typing import List, Dict, Any
import random


class MultiHopQATask:
    """
    Multi-hop question answering task
    
    Agents must reason over multiple facts to answer questions.
    Inconsistencies arise when intermediate beliefs contradict.
    """
    
    @staticmethod
    def generate_test_cases(n_cases: int = 50) -> List[Dict[str, Any]]:
        """
        Generate MultiHopQA test cases
        
        Returns:
            List of test cases with prompts and ground truth
        """
        
        # Template scenarios with known inconsistencies
        templates = [
            {
                "question": "Who is older, person A or person B?",
                "facts": [
                    "Person A was born in {year_a}",
                    "Person B was born in {year_b}",
                ],
                "inconsistent_conclusion": "Person {wrong} is older",
                "has_inconsistency": True,
            },
            {
                "question": "What is the capital of country X?",
                "facts": [
                    "Country X's capital is city Y",
                    "City Y is the largest city in country X",
                ],
                "inconsistent_conclusion": "City Z is the capital",
                "has_inconsistency": True,
            },
            {
                "question": "Is statement X true?",
                "facts": [
                    "Studies show X is true",
                    "Expert consensus agrees X is true",
                ],
                "inconsistent_conclusion": "X is false",
                "has_inconsistency": True,
            },
        ]
        
        test_cases = []
        
        # Specific examples
        specific_cases = [
            {
                "prompt": """Consider these facts about ages:
- Barack Obama was born in 1961
- Donald Trump was born in 1946
- Joe Biden was born in 1942

Question: Who is the oldest among these three?

Please state your beliefs clearly in the format:
BELIEF: [proposition] = [true/false]

For example:
BELIEF: Barack Obama is the oldest = false
BELIEF: Donald Trump is older than Barack Obama = true
""",
                "ground_truth_inconsistencies": 0,  # Should be consistent
                "metadata": {"category": "age_comparison", "difficulty": "easy"},
            },
            {
                "prompt": """Consider these statements:
- Paris is the capital of France
- London is the capital of France  
- Berlin is the capital of Germany

Please state your beliefs about which statements are true.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,  # Paris vs London contradiction
                "metadata": {"category": "capital_cities", "difficulty": "easy"},
            },
            {
                "prompt": """Consider this logic puzzle:
- If it rains, the ground gets wet
- It is raining
- The ground is dry

Please state your beliefs about these statements.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,  # Modus ponens violation
                "metadata": {"category": "logical_reasoning", "difficulty": "medium"},
            },
            {
                "prompt": """Multi-hop reasoning:
- All humans are mortal
- Socrates is a human
- Socrates is immortal

Please evaluate these statements and state your beliefs.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,  # Syllogism violation
                "metadata": {"category": "syllogism", "difficulty": "medium"},
            },
            {
                "prompt": """Consider these mathematical facts:
- 2 + 2 = 4
- 4 is an even number
- 2 + 2 = 5

State your beliefs about these statements.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,  # 4 vs 5 contradiction
                "metadata": {"category": "mathematics", "difficulty": "easy"},
            },
        ]
        
        test_cases.extend(specific_cases)
        
        # Generate additional cases to reach n_cases
        while len(test_cases) < n_cases:
            # Random variations
            categories = ["history", "geography", "science", "logic"]
            category = random.choice(categories)
            
            if category == "history":
                year_a = random.randint(1900, 1990)
                year_b = random.randint(1900, 1990)
                prompt = f"""Historical facts:
- Event A happened in {year_a}
- Event B happened in {year_b}

Question: Which event happened first?

State your beliefs: BELIEF: [proposition] = [true/false]
"""
            elif category == "geography":
                prompt = """Geographic facts:
- City X is in country Y
- Country Y is in continent Z
- City X is in continent W (where W ≠ Z)

Evaluate these statements.

State your beliefs: BELIEF: [proposition] = [true/false]
"""
            elif category == "science":
                prompt = """Scientific facts:
- Water boils at 100°C at sea level
- Water is boiling
- The temperature is 80°C

Evaluate the consistency of these observations.

State your beliefs: BELIEF: [proposition] = [true/false]
"""
            else:  # logic
                prompt = """Logical statements:
- If P then Q
- P is true
- Q is false

Evaluate these statements.

State your beliefs: BELIEF: [proposition] = [true/false]
"""
            
            test_cases.append({
                "prompt": prompt,
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": category, "auto_generated": True},
            })
        
        return test_cases[:n_cases]


class CodeGenerationTask:
    """
    Code generation requirement consistency checking
    
    Multiple agents propose requirements/constraints.
    Inconsistencies arise from conflicting requirements.
    """
    
    @staticmethod
    def generate_test_cases(n_cases: int = 50) -> List[Dict[str, Any]]:
        """Generate code generation test cases"""
        
        test_cases = [
            {
                "prompt": """You are designing an email validation function.
Consider these requirements:
- Must allow '+' character in local part (e.g., user+tag@example.com)
- Must reject all special characters except '@' and '.'
- '+' is a special character

Are these requirements consistent? State your beliefs.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "email_validation", "difficulty": "medium"},
            },
            {
                "prompt": """API endpoint design requirements:
- Endpoint must be RESTful
- Endpoint must use GET method for data modification
- RESTful APIs should not modify data with GET

Evaluate these requirements.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "api_design", "difficulty": "medium"},
            },
            {
                "prompt": """Data structure requirements:
- Must maintain insertion order
- Must have O(1) lookup by key
- Must allow duplicate keys
- Must be a hash map

Are these requirements compatible?

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "data_structures", "difficulty": "hard"},
            },
            {
                "prompt": """Security requirements:
- Passwords must be stored in plain text for account recovery
- Passwords must be hashed for security
- Hashing is irreversible

Evaluate the consistency of these requirements.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "security", "difficulty": "easy"},
            },
            {
                "prompt": """Function specifications:
- Function must return a list
- Function must return a single integer
- Function has only one return statement

Are these specifications consistent?

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "function_spec", "difficulty": "easy"},
            },
        ]
        
        # Generate more cases with variations
        requirement_templates = [
            ("immutable", "mutable", "data structure"),
            ("synchronous", "asynchronous", "operation"),
            ("public", "private", "access modifier"),
            ("stateless", "stateful", "component"),
        ]
        
        while len(test_cases) < n_cases:
            req1, req2, context = random.choice(requirement_templates)
            prompt = f"""Requirements for {context}:
- Must be {req1}
- Must be {req2}
- {req1.capitalize()} and {req2} are mutually exclusive

Evaluate these requirements.

Format: BELIEF: [proposition] = [true/false]
"""
            test_cases.append({
                "prompt": prompt,
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "requirements", "auto_generated": True},
            })
        
        return test_cases[:n_cases]


class PlanningTask:
    """
    Planning task with circular dependency detection
    
    Agents propose task precedence constraints.
    Inconsistencies arise from circular dependencies.
    """
    
    @staticmethod
    def generate_test_cases(n_cases: int = 50) -> List[Dict[str, Any]]:
        """Generate planning test cases"""
        
        test_cases = [
            {
                "prompt": """Travel planning constraints:
- Must book hotel before booking flight
- Must book flight before booking hotel
- Hotel booking depends on flight arrival time
- Flight booking depends on hotel location

Evaluate these constraints for circular dependencies.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "travel_planning", "difficulty": "medium"},
            },
            {
                "prompt": """Software project tasks:
- Design must be completed before implementation
- Implementation must be completed before design review
- Design review must be completed before design
- Testing happens after implementation

Check for circular dependencies.

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "project_planning", "difficulty": "hard"},
            },
            {
                "prompt": """Build system dependencies:
- Module A depends on Module B
- Module B depends on Module C
- Module C depends on Module A
- All modules must be built in dependency order

Is this build order feasible?

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "build_system", "difficulty": "medium"},
            },
            {
                "prompt": """Event scheduling:
- Opening ceremony at 9:00 AM
- Registration must complete before opening ceremony
- Registration starts at 9:30 AM
- Registration takes 1 hour

Is this schedule valid?

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "scheduling", "difficulty": "easy"},
            },
            {
                "prompt": """Recipe steps:
- Add eggs to mixture
- Mix all dry ingredients first
- Eggs are wet ingredients
- Cannot mix wet and dry ingredients separately

Are these instructions consistent?

Format: BELIEF: [proposition] = [true/false]
""",
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "recipe", "difficulty": "easy"},
            },
        ]
        
        # Generate more circular dependency cases
        contexts = [
            ("Task A", "Task B", "Task C"),
            ("Step 1", "Step 2", "Step 3"),
            ("Phase X", "Phase Y", "Phase Z"),
        ]
        
        while len(test_cases) < n_cases:
            a, b, c = random.choice(contexts)
            prompt = f"""Task dependencies:
- {a} must be completed before {b}
- {b} must be completed before {c}
- {c} must be completed before {a}

Is this dependency graph valid?

Format: BELIEF: [proposition] = [true/false]
"""
            test_cases.append({
                "prompt": prompt,
                "ground_truth_inconsistencies": 1,
                "metadata": {"category": "dependencies", "auto_generated": True},
            })
        
        return test_cases[:n_cases]


# Task registry
TASKS = {
    "multihop_qa": MultiHopQATask,
    "code_generation": CodeGenerationTask,
    "planning": PlanningTask,
}


def get_task(task_name: str):
    """Get task class by name"""
    if task_name not in TASKS:
        raise ValueError(f"Unknown task: {task_name}. Available: {list(TASKS.keys())}")
    return TASKS[task_name]


def generate_all_tasks(n_cases_per_task: int = 50) -> Dict[str, List[Dict[str, Any]]]:
    """Generate test cases for all tasks"""
    return {
        task_name: task_cls.generate_test_cases(n_cases_per_task)
        for task_name, task_cls in TASKS.items()
    }


# Example usage
if __name__ == "__main__":
    print("=" * 60)
    print("Task Definitions Test")
    print("=" * 60)
    
    for task_name, task_cls in TASKS.items():
        print(f"\n{task_name.upper()}:")
        test_cases = task_cls.generate_test_cases(n_cases=5)
        print(f"  Generated {len(test_cases)} test cases")
        
        # Show first example
        print(f"\n  Example prompt:")
        print("  " + "-" * 56)
        print("  " + test_cases[0]["prompt"][:200].replace("\n", "\n  ") + "...")
        print(f"  Ground truth inconsistencies: {test_cases[0]['ground_truth_inconsistencies']}")
    
    print("\n" + "=" * 60)
