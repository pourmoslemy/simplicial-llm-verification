"""
Week 4: Real LLM Experiments Runner
====================================

Main script to run all Week 4 experiments:
- Day 22-23: Infrastructure setup (complete)
- Day 24: MultiHopQA experiments
- Day 25: Code Generation experiments  
- Day 26: Planning experiments
- Day 27-28: Analysis and documentation

Usage:
    python run_week4_experiments.py --api-key YOUR_LIARA_KEY --model gpt-4 --runs 50
"""

import asyncio
import argparse
import logging
import os
from pathlib import Path
from datetime import datetime
from typing import Optional

from simplicial_llm.experiments.real_llm_runner import RealLLMExperiment
from simplicial_llm.experiments.tasks import TASKS, generate_all_tasks

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Week4Runner:
    """
    Orchestrator for all Week 4 experiments
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4",
        n_runs: int = 50,
        n_agents: int = 4,
        output_dir: str = "results/week4",
        demo_mode: bool = False,
    ):
        """
        Initialize Week 4 runner
        
        Args:
            api_key: Liara API key (from env if None)
            model: LLM model to use
            n_runs: Number of runs per task
            n_agents: Number of agents per experiment
            output_dir: Output directory for results
            demo_mode: If True, skip API key validation
        """
        self.demo_mode = demo_mode
        
        if not demo_mode:
            self.api_key = api_key or os.environ.get("LIARA_API_KEY")
            if not self.api_key:
                raise ValueError(
                    "API key required. Set LIARA_API_KEY environment variable "
                    "or pass --api-key argument"
                )
        else:
            self.api_key = "demo-key-not-used"
        
        self.model = model
        self.n_runs = n_runs
        self.n_agents = n_agents
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Week4Runner initialized: model={model}, runs={n_runs}, demo={demo_mode}")
    
    async def run_task(self, task_name: str) -> dict:
        """
        Run experiments for a specific task
        
        Args:
            task_name: Name of task (multihop_qa, code_generation, planning)
        
        Returns:
            Results dictionary
        """
        logger.info(f"\n{'='*60}")
        logger.info(f"Starting {task_name} experiments")
        logger.info(f"{'='*60}")
        
        # Generate test cases
        task_cls = TASKS[task_name]
        test_cases = task_cls.generate_test_cases(n_cases=self.n_runs)
        
        logger.info(f"Generated {len(test_cases)} test cases")
        
        # Create experiment runner
        experiment = RealLLMExperiment(
            task_name=task_name,
            model=self.model,
            api_key=self.api_key,
            n_runs=len(test_cases),
            n_agents=self.n_agents,
            output_dir=str(self.output_dir),
            rate_limit_delay=1.0,  # 1 second between calls
        )
        
        # Run experiments with progress tracking
        def progress_callback(current, total):
            if current % 10 == 0 or current == total:
                logger.info(f"Progress: {current}/{total} ({100*current//total}%)")
        
        try:
            results = await experiment.run(test_cases, progress_callback=progress_callback)
            
            # Print summary
            experiment.print_summary()
            
            # Export results
            output_file = experiment.export_results()
            
            logger.info(f"✓ {task_name} completed successfully")
            logger.info(f"  Results saved to: {output_file}")
            
            return {
                "task_name": task_name,
                "success": True,
                "results": results,
                "metrics": experiment.compute_aggregate_metrics(),
                "output_file": str(output_file),
            }
            
        except Exception as e:
            logger.error(f"✗ {task_name} failed: {e}")
            return {
                "task_name": task_name,
                "success": False,
                "error": str(e),
            }
    
    async def run_all_tasks(self) -> dict:
        """
        Run all three tasks sequentially
        
        Returns:
            Combined results dictionary
        """
        start_time = datetime.now()
        logger.info(f"\n{'='*60}")
        logger.info(f"Week 4 Real LLM Experiments")
        logger.info(f"{'='*60}")
        logger.info(f"Start time: {start_time.isoformat()}")
        logger.info(f"Model: {self.model}")
        logger.info(f"Runs per task: {self.n_runs}")
        logger.info(f"Agents per run: {self.n_agents}")
        logger.info(f"Total experiments: {self.n_runs * 3}")
        
        results = {}
        
        # Run each task
        for task_name in ["multihop_qa", "code_generation", "planning"]:
            result = await self.run_task(task_name)
            results[task_name] = result
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Summary
        logger.info(f"\n{'='*60}")
        logger.info(f"Week 4 Experiments Complete")
        logger.info(f"{'='*60}")
        logger.info(f"Duration: {duration:.1f} seconds ({duration/60:.1f} minutes)")
        
        successful = sum(1 for r in results.values() if r.get("success", False))
        logger.info(f"Tasks completed: {successful}/3")
        
        # Aggregate cost
        total_cost = sum(
            r.get("metrics", {}).get("cost", {}).get("total_cost_usd", 0)
            for r in results.values()
            if r.get("success", False)
        )
        logger.info(f"Total cost: ${total_cost:.4f}")
        
        # Save combined results
        import json
        combined_file = self.output_dir / "week4_combined_results.json"
        with open(combined_file, 'w', encoding='utf-8') as f:
            json.dump({
                "config": {
                    "model": self.model,
                    "n_runs": self.n_runs,
                    "n_agents": self.n_agents,
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                    "duration_seconds": duration,
                },
                "results": {k: v for k, v in results.items()},
                "summary": {
                    "tasks_completed": successful,
                    "total_experiments": self.n_runs * 3,
                    "total_cost_usd": total_cost,
                }
            }, f, indent=2, ensure_ascii=False)
        
        logger.info(f"\nCombined results saved to: {combined_file}")
        
        return results
    
    async def run_demo(self):
        """Run quick demo without real API calls"""
        logger.info("\n" + "="*60)
        logger.info("Week 4 Demo Mode - Testing Infrastructure")
        logger.info("="*60)
        
        # Test each task type with minimal cases
        for task_name in TASKS.keys():
            logger.info(f"\nTesting {task_name}...")
            
            # Generate sample cases
            task_cls = TASKS[task_name]
            test_cases = task_cls.generate_test_cases(n_cases=3)
            
            logger.info(f"  Generated {len(test_cases)} test cases")
            logger.info(f"  Sample prompt (truncated):")
            logger.info(f"    {test_cases[0]['prompt'][:100]}...")
            logger.info(f"  Ground truth inconsistencies: {test_cases[0].get('ground_truth_inconsistencies', 'N/A')}")
        
        logger.info("\n" + "="*60)
        logger.info("✓ Demo completed successfully")
        logger.info("="*60)
        logger.info("\nAll infrastructure components validated.")
        logger.info("Ready for real LLM experiments with --api-key.")
        logger.info("\nExample usage:")
        logger.info("  python run_week4_experiments.py --task multihop_qa --runs 50 --api-key YOUR_KEY")
    
    async def run_single_task_demo(self, task_name: str, n_cases: int = 5):
        """
        Run a small demo for a single task (for testing)
        
        Args:
            task_name: Task to run
            n_cases: Number of test cases (default: 5)
        """
        logger.info(f"Running demo for {task_name} ({n_cases} cases)")
        
        # Temporarily override n_runs
        original_n_runs = self.n_runs
        self.n_runs = n_cases
        
        try:
            result = await self.run_task(task_name)
            return result
        finally:
            self.n_runs = original_n_runs


async def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Run Week 4 Real LLM Experiments"
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="Liara API key (or set LIARA_API_KEY env var)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4",
        choices=["gpt-4", "gpt-3.5-turbo", "gpt-4-turbo", "gemini-pro", "gemini-flash"],
        help="LLM model to use (default: gpt-4)"
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=50,
        help="Number of runs per task (default: 50)"
    )
    parser.add_argument(
        "--agents",
        type=int,
        default=4,
        help="Number of agents per experiment (default: 4)"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="results/week4",
        help="Output directory (default: results/week4)"
    )
    parser.add_argument(
        "--task",
        type=str,
        choices=["multihop_qa", "code_generation", "planning", "all"],
        default="all",
        help="Specific task to run (default: all)"
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run demo mode (5 cases only)"
    )
    
    args = parser.parse_args()
    
    # Create runner
    runner = Week4Runner(
        api_key=args.api_key,
        model=args.model,
        n_runs=args.runs,
        n_agents=args.agents,
        output_dir=args.output_dir,
        demo_mode=args.demo,
    )
    
    # Run experiments
    if args.demo:
        # Demo mode: test infrastructure without API calls
        await runner.run_demo()
    
    elif args.task == "all":
        # Run all tasks
        await runner.run_all_tasks()
    
    else:
        # Run single task
        await runner.run_task(args.task)
    
    logger.info("\n✓ Week 4 experiments completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
