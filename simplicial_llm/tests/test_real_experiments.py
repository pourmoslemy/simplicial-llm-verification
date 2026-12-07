"""
Tests for Real LLM Experiments
===============================

Test suite for real_llm_runner and tasks modules
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch

from simplicial_llm.experiments.real_llm_runner import (
    RealLLMExperiment,
    ExperimentResult,
    CostTracker,
)
from simplicial_llm.experiments.tasks import (
    MultiHopQATask,
    CodeGenerationTask,
    PlanningTask,
    TASKS,
    get_task,
    generate_all_tasks,
)
from simplicial_llm.core.belief import Belief


class TestCostTracker:
    """Test CostTracker functionality"""
    
    def test_initialization(self):
        """Test cost tracker initializes correctly"""
        tracker = CostTracker()
        assert tracker.total_tokens == 0
        assert tracker.total_calls == 0
        assert tracker.total_cost_usd == 0.0
    
    def test_add_call_gpt4(self):
        """Test adding GPT-4 API call"""
        tracker = CostTracker()
        tracker.add_call("gpt-4", input_tokens=1000, output_tokens=500)
        
        assert tracker.total_calls == 1
        assert tracker.total_tokens == 1500
        # 1000 * 0.03 / 1000 + 500 * 0.06 / 1000 = 0.03 + 0.03 = 0.06
        assert abs(tracker.total_cost_usd - 0.06) < 0.001
    
    def test_add_call_gpt35(self):
        """Test adding GPT-3.5 API call"""
        tracker = CostTracker()
        tracker.add_call("gpt-3.5-turbo", input_tokens=1000, output_tokens=500)
        
        assert tracker.total_calls == 1
        # 1000 * 0.0015 / 1000 + 500 * 0.002 / 1000 = 0.0025
        assert abs(tracker.total_cost_usd - 0.0025) < 0.0001
    
    def test_estimate_tokens(self):
        """Test token estimation"""
        tracker = CostTracker()
        text = "This is a test" * 100  # 1400 chars
        tokens = tracker.estimate_tokens(text)
        
        # ~4 chars per token = 350 tokens
        assert 300 < tokens < 400
    
    def test_get_summary(self):
        """Test cost summary generation"""
        tracker = CostTracker()
        tracker.add_call("gpt-4", 1000, 500)
        tracker.add_call("gpt-4", 2000, 1000)
        
        summary = tracker.get_summary()
        assert summary["total_calls"] == 2
        assert summary["total_tokens"] == 4500
        assert summary["avg_tokens_per_call"] == 2250


class TestExperimentResult:
    """Test ExperimentResult functionality"""
    
    def test_initialization(self):
        """Test experiment result creation"""
        result = ExperimentResult(
            experiment_id="test_001",
            task_name="test_task",
            timestamp="2024-01-01T00:00:00",
            n_agents=3,
            model="gpt-4",
            total_beliefs=10,
            detected_inconsistencies=[],
            runtime_ms=100.5,
            api_calls=3,
            total_tokens=1000,
            total_cost_usd=0.05,
        )
        
        assert result.experiment_id == "test_001"
        assert result.task_name == "test_task"
        assert result.n_agents == 3
        assert result.total_beliefs == 10
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        result = ExperimentResult(
            experiment_id="test_001",
            task_name="test_task",
            timestamp="2024-01-01T00:00:00",
            n_agents=3,
            model="gpt-4",
            total_beliefs=10,
            detected_inconsistencies=[],
            runtime_ms=100.5,
            api_calls=3,
            total_tokens=1000,
            total_cost_usd=0.05,
        )
        
        d = result.to_dict()
        assert isinstance(d, dict)
        assert d["experiment_id"] == "test_001"
        assert d["n_agents"] == 3
    
    def test_compute_metrics_perfect(self):
        """Test metric computation with perfect detection"""
        result = ExperimentResult(
            experiment_id="test_001",
            task_name="test_task",
            timestamp="2024-01-01T00:00:00",
            n_agents=3,
            model="gpt-4",
            total_beliefs=10,
            detected_inconsistencies=[{"simplex": ["A", "B"], "size": 2}],
            runtime_ms=100.5,
            api_calls=3,
            total_tokens=1000,
            total_cost_usd=0.05,
            true_inconsistencies=1,
            false_positives=0,
            false_negatives=0,
        )
        
        result.compute_metrics()
        
        assert result.precision == 1.0
        assert result.recall == 1.0
        assert result.f1_score == 1.0
    
    def test_compute_metrics_with_fp(self):
        """Test metric computation with false positives"""
        result = ExperimentResult(
            experiment_id="test_001",
            task_name="test_task",
            timestamp="2024-01-01T00:00:00",
            n_agents=3,
            model="gpt-4",
            total_beliefs=10,
            detected_inconsistencies=[
                {"simplex": ["A", "B"], "size": 2},
                {"simplex": ["C", "D"], "size": 2},
            ],
            runtime_ms=100.5,
            api_calls=3,
            total_tokens=1000,
            total_cost_usd=0.05,
            true_inconsistencies=1,
            false_positives=1,
            false_negatives=0,
        )
        
        result.compute_metrics()
        
        # 1 TP, 1 FP, 0 FN
        # Precision = 1/2 = 0.5
        # Recall = 1/1 = 1.0
        # F1 = 2 * 0.5 * 1.0 / 1.5 = 0.667
        assert result.precision == 0.5
        assert result.recall == 1.0
        assert abs(result.f1_score - 0.667) < 0.01


class TestTasks:
    """Test task generation"""
    
    def test_multihop_qa_generation(self):
        """Test MultiHopQA task generation"""
        cases = MultiHopQATask.generate_test_cases(n_cases=10)
        
        assert len(cases) == 10
        for case in cases:
            assert "prompt" in case
            assert "ground_truth_inconsistencies" in case
            assert "metadata" in case
            assert isinstance(case["prompt"], str)
            assert len(case["prompt"]) > 0
    
    def test_code_generation_generation(self):
        """Test CodeGenerationTask generation"""
        cases = CodeGenerationTask.generate_test_cases(n_cases=10)
        
        assert len(cases) == 10
        for case in cases:
            assert "prompt" in case
            assert "ground_truth_inconsistencies" in case
            assert isinstance(case["ground_truth_inconsistencies"], int)
    
    def test_planning_generation(self):
        """Test PlanningTask generation"""
        cases = PlanningTask.generate_test_cases(n_cases=10)
        
        assert len(cases) == 10
        for case in cases:
            assert "prompt" in case
            assert "BELIEF:" in case["prompt"]  # Format instruction
    
    def test_get_task(self):
        """Test get_task function"""
        task = get_task("multihop_qa")
        assert task == MultiHopQATask
        
        task = get_task("code_generation")
        assert task == CodeGenerationTask
        
        task = get_task("planning")
        assert task == PlanningTask
    
    def test_get_task_invalid(self):
        """Test get_task with invalid name"""
        with pytest.raises(ValueError):
            get_task("invalid_task")
    
    def test_generate_all_tasks(self):
        """Test generate_all_tasks function"""
        all_cases = generate_all_tasks(n_cases_per_task=5)
        
        assert len(all_cases) == 3
        assert "multihop_qa" in all_cases
        assert "code_generation" in all_cases
        assert "planning" in all_cases
        
        for task_name, cases in all_cases.items():
            assert len(cases) == 5
    
    def test_task_registry(self):
        """Test TASKS registry"""
        assert len(TASKS) == 3
        assert "multihop_qa" in TASKS
        assert "code_generation" in TASKS
        assert "planning" in TASKS


class TestRealLLMExperiment:
    """Test RealLLMExperiment class"""
    
    @pytest.fixture
    def mock_agents(self):
        """Create mock agents"""
        agents = []
        for i in range(3):
            agent = Mock()
            agent.agent_id = f"agent_{i}"
            agent.get_beliefs = AsyncMock(return_value=[
                Belief(f"prop_{i}_1", True, f"agent_{i}"),
                Belief(f"prop_{i}_2", False, f"agent_{i}"),
            ])
            agents.append(agent)
        return agents
    
    def test_initialization(self):
        """Test experiment initialization"""
        experiment = RealLLMExperiment(
            task_name="test_task",
            model="gpt-4",
            api_key="test_key",
            n_runs=10,
            n_agents=3,
        )
        
        assert experiment.task_name == "test_task"
        assert experiment.model == "gpt-4"
        assert experiment.n_runs == 10
        assert experiment.n_agents == 3
        assert len(experiment.agents) == 3
    
    @pytest.mark.asyncio
    async def test_run_single_experiment(self, mock_agents):
        """Test running single experiment"""
        experiment = RealLLMExperiment(
            task_name="test_task",
            model="gpt-4",
            api_key="test_key",
            n_runs=1,
            n_agents=3,
        )
        
        # Replace agents with mocks
        experiment.agents = mock_agents
        
        result = await experiment.run_single_experiment(
            experiment_id="test_001",
            prompt="Test prompt",
            ground_truth_inconsistencies=0,
        )
        
        assert result.experiment_id == "test_001"
        assert result.task_name == "test_task"
        assert result.total_beliefs == 6  # 3 agents * 2 beliefs
        assert result.api_calls == 3
    
    def test_compute_aggregate_metrics_empty(self):
        """Test aggregate metrics with no results"""
        experiment = RealLLMExperiment(
            task_name="test_task",
            model="gpt-4",
            api_key="test_key",
        )
        
        metrics = experiment.compute_aggregate_metrics()
        assert metrics == {}
    
    def test_compute_aggregate_metrics(self):
        """Test aggregate metrics computation"""
        experiment = RealLLMExperiment(
            task_name="test_task",
            model="gpt-4",
            api_key="test_key",
        )
        
        # Add mock results
        for i in range(5):
            result = ExperimentResult(
                experiment_id=f"test_{i:03d}",
                task_name="test_task",
                timestamp="2024-01-01T00:00:00",
                n_agents=3,
                model="gpt-4",
                total_beliefs=10,
                detected_inconsistencies=[{"simplex": ["A", "B"], "size": 2}] * i,
                runtime_ms=100.0 + i * 10,
                api_calls=3,
                total_tokens=1000,
                total_cost_usd=0.05,
            )
            experiment.results.append(result)
        
        metrics = experiment.compute_aggregate_metrics()
        
        assert metrics["total_runs"] == 5
        assert "runtime" in metrics
        assert "detection" in metrics
        assert metrics["runtime"]["mean_ms"] == 120.0  # 100 + 110 + 120 + 130 + 140 / 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
