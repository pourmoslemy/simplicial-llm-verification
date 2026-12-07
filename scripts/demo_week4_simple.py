"""
Week 4 Simple Demo - Core Infrastructure Test
==============================================

Tests core components without requiring API keys or external packages.
"""

import asyncio
import json
from pathlib import Path
from simplicial_llm.core.belief import Belief
from simplicial_llm.core.complex import SimplicialBeliefComplex
from simplicial_llm.experiments.tasks import MultiHopQATask, CodeGenerationTask, PlanningTask
from simplicial_llm.experiments.real_llm_runner import CostTracker, ExperimentResult


def demo_cost_tracker():
    """Demo: Cost tracking functionality"""
    print("=" * 60)
    print("Demo 1: Cost Tracker")
    print("=" * 60)
    
    tracker = CostTracker()
    
    # Simulate some API calls
    tracker.add_call(model="gpt-4", input_tokens=100, output_tokens=50)
    tracker.add_call(model="gpt-4", input_tokens=200, output_tokens=100)
    tracker.add_call(model="gpt-3.5-turbo", input_tokens=150, output_tokens=75)
    
    print(f"\nTotal API calls: {tracker.total_calls}")
    print(f"Total tokens: {tracker.total_tokens}")
    print(f"Total cost: ${tracker.total_cost_usd:.4f}")
    
    summary = tracker.get_summary()
    print(f"\nSummary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")


def demo_experiment_result():
    """Demo: Experiment result structure"""
    print("\n" + "=" * 60)
    print("Demo 2: Experiment Result")
    print("=" * 60)
    
    # Create experiment result
    result = ExperimentResult(
        experiment_id="exp_001",
        task_name="demo_task",
        timestamp="2024-12-05T10:00:00",
        n_agents=3,
        model="gpt-4",
        total_beliefs=3,
        detected_inconsistencies=[{"type": "contradiction", "desc": "A AND B -> False"}],
        runtime_ms=125.5,
        api_calls=3,
        total_tokens=450,
        total_cost_usd=0.015,
        true_inconsistencies=1,
        false_positives=0,
        false_negatives=0,
    )
    
    # Compute metrics
    result.compute_metrics()
    
    print(f"\nExperiment ID: {result.experiment_id}")
    print(f"Task: {result.task_name}")
    print(f"Model: {result.model}")
    print(f"Beliefs: {result.total_beliefs}")
    print(f"Inconsistencies detected: {len(result.detected_inconsistencies)}")
    print(f"Runtime: {result.runtime_ms:.2f}ms")
    print(f"API calls: {result.api_calls}")
    print(f"Cost: ${result.total_cost_usd:.4f}")
    
    # Test metrics
    print(f"\nMetrics:")
    print(f"  Precision: {result.precision:.3f}")
    print(f"  Recall: {result.recall:.3f}")
    print(f"  F1 Score: {result.f1_score:.3f}")
    
    # Test serialization
    result_dict = result.to_dict()
    print(f"\nSerialized keys: {list(result_dict.keys())[:5]}...")


def demo_tasks():
    """Demo: Task generation"""
    print("\n" + "=" * 60)
    print("Demo 3: Task Generation")
    print("=" * 60)
    
    # Test each task type
    tasks = {
        "MultiHopQA": MultiHopQATask,
        "CodeGeneration": CodeGenerationTask,
        "Planning": PlanningTask,
    }
    
    for task_name, task_class in tasks.items():
        print(f"\n{task_name}:")
        cases = task_class.generate_test_cases(n_cases=3)
        print(f"  Generated: {len(cases)} test cases")
        
        # Show first case
        first_case = cases[0]
        print(f"  Sample prompt (truncated):")
        print(f"    {first_case['prompt'][:100]}...")
        print(f"  Ground truth inconsistencies: {first_case.get('ground_truth_inconsistencies', 'N/A')}")


def demo_simplicial_checking():
    """Demo: Simplicial consistency checking"""
    print("\n" + "=" * 60)
    print("Demo 4: Simplicial Consistency Checking")
    print("=" * 60)
    
    # Create beliefs with intentional inconsistency
    from simplicial_llm.core.belief import Proposition
    
    beliefs = [
        Belief(
            agent_id=0,
            proposition=Proposition("A"),
            value=True,
            confidence=1.0,
            source="agent_0"
        ),
        Belief(
            agent_id=1,
            proposition=Proposition("B"),
            value=True,
            confidence=1.0,
            source="agent_1"
        ),
        Belief(
            agent_id=2,
            proposition=Proposition("A AND B"),
            value=False,  # Inconsistent!
            confidence=1.0,
            source="agent_2"
        ),
    ]
    
    print("\nBeliefs:")
    for b in beliefs:
        print(f"  {b.proposition.text} = {b.value} (from agent {b.agent_id})")
    
    # Create complex and add beliefs
    complex = SimplicialBeliefComplex()
    results = []
    for belief in beliefs:
        result = complex.add_belief(belief)
        results.append(result)
    
    print(f"\nConsistency results:")
    for i, result in enumerate(results):
        status = "✓ Accepted" if result.is_consistent else "✗ Rejected"
        print(f"  Belief {i}: {status}")
        if not result.is_consistent:
            print(f"    Reason: {result.reason}")
    
    stats = complex.get_statistics()
    print(f"\nComplex statistics:")
    print(f"  Accepted beliefs: {stats['num_beliefs']}")
    print(f"  Total simplices: {sum(stats['num_simplices_by_dim'].values())}")


def demo_batch_simulation():
    """Demo: Simulate batch experiment processing"""
    print("\n" + "=" * 60)
    print("Demo 5: Batch Experiment Simulation")
    print("=" * 60)
    
    # Generate test cases
    test_cases = MultiHopQATask.generate_test_cases(n_cases=10)
    
    print(f"\nSimulating {len(test_cases)} experiments...")
    
    results = []
    total_runtime = 0
    total_tokens = 0
    total_cost = 0.0
    
    for i, case in enumerate(test_cases):
        # Simulate experiment (in real scenario, would call LLM)
        import random
        
        runtime = random.uniform(50, 200)
        tokens = random.randint(200, 600)
        detected = random.randint(0, 2)
        cost = tokens * 0.03 / 1000  # Rough estimate
        expected = case.get('ground_truth_inconsistencies', 0)
        
        result = ExperimentResult(
            experiment_id=f"exp_{i:03d}",
            task_name="multihop_qa",
            timestamp="2024-12-05T10:00:00",
            n_agents=3,
            model="gpt-4",
            total_beliefs=random.randint(5, 10),
            detected_inconsistencies=[{"type": f"inc_{j}"} for j in range(detected)],
            runtime_ms=runtime,
            api_calls=3,
            total_tokens=tokens,
            total_cost_usd=cost,
            true_inconsistencies=expected,
            false_positives=max(0, detected - expected),
            false_negatives=max(0, expected - detected),
        )
        
        result.compute_metrics()
        results.append(result)
        total_runtime += runtime
        total_tokens += tokens
        total_cost += cost
        
        if (i + 1) % 5 == 0:
            print(f"  Progress: {i + 1}/{len(test_cases)}")
    
    print(f"\nBatch Results:")
    print(f"  Total experiments: {len(results)}")
    print(f"  Total runtime: {total_runtime:.2f}ms")
    print(f"  Average runtime: {total_runtime / len(results):.2f}ms")
    print(f"  Total tokens: {total_tokens}")
    print(f"  Total cost: ${total_cost:.4f}")
    
    # Aggregate metrics
    precisions = [r.precision for r in results if r.precision is not None]
    recalls = [r.recall for r in results if r.recall is not None]
    
    if precisions:
        print(f"  Average precision: {sum(precisions) / len(precisions):.3f}")
    if recalls:
        print(f"  Average recall: {sum(recalls) / len(recalls):.3f}")


def demo_export_results():
    """Demo: Result export to JSON"""
    print("\n" + "=" * 60)
    print("Demo 6: Result Export")
    print("=" * 60)
    
    # Create sample results
    results = []
    for i in range(5):
        result = ExperimentResult(
            experiment_id=f"exp_{i:03d}",
            task_name="demo_task",
            timestamp="2024-12-05T10:00:00",
            n_agents=3,
            model="gpt-4",
            total_beliefs=3 + i,
            detected_inconsistencies=[{"type": f"inc_{i}"}],
            runtime_ms=100.0 + i * 10,
            api_calls=3,
            total_tokens=400 + i * 50,
            total_cost_usd=0.01 + i * 0.001,
            true_inconsistencies=1,
        )
        result.compute_metrics()
        results.append(result)
    
    # Export to JSON
    output_dir = Path("results/demo")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_file = output_dir / "sample_results.json"
    
    export_data = {
        "metadata": {
            "task": "demo_task",
            "model": "mock-gpt-4",
            "n_runs": len(results),
            "n_agents": 3,
        },
        "results": [r.to_dict() for r in results],
        "summary": {
            "total_runtime_ms": sum(r.runtime_ms for r in results),
            "total_tokens": sum(r.total_tokens for r in results),
            "total_cost_usd": sum(r.total_cost_usd for r in results),
            "avg_precision": sum(r.precision for r in results if r.precision is not None) / len(results),
        }
    }
    
    with open(output_file, 'w') as f:
        json.dump(export_data, f, indent=2)
    
    print(f"\nExported results to: {output_file}")
    print(f"File size: {output_file.stat().st_size} bytes")
    
    # Verify by reading back
    with open(output_file, 'r') as f:
        loaded = json.load(f)
    
    print(f"Verified: {len(loaded['results'])} results loaded successfully")


def main():
    """Run all demos"""
    print("=" * 60)
    print("Week 4 Infrastructure Demo Suite")
    print("=" * 60)
    print("\nTesting core components without API calls...")
    
    try:
        demo_cost_tracker()
        demo_experiment_result()
        demo_tasks()
        demo_simplicial_checking()
        demo_batch_simulation()
        demo_export_results()
        
        print("\n" + "=" * 60)
        print("✓ All demos completed successfully!")
        print("=" * 60)
        print("\nWeek 4 infrastructure is ready for real LLM experiments.")
        print("Next step: Run with actual Liara API key.")
        
    except Exception as e:
        print(f"\n✗ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
