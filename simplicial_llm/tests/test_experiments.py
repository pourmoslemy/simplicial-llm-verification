"""
Test Suite for Experiments Module
==================================

تست‌های واحد برای benchmarks و scenarios
"""

import pytest
import time
from simplicial_llm.experiments.benchmarks import (
    BenchmarkResult,
    PairwiseChecker,
    DatasetGenerator,
    BenchmarkRunner,
)
from simplicial_llm.experiments.advanced_scenarios import AdvancedScenarios
from simplicial_llm.core.belief import create_belief


class TestBenchmarkResult:
    """تست BenchmarkResult metrics"""
    
    def test_perfect_precision_recall(self):
        """تست precision/recall با detection کامل"""
        result = BenchmarkResult(
            scenario_name="test",
            n_agents=5,
            n_beliefs=10,
            k_order=3,
            runtime_ms=1.5,
            memory_simplices=10,
            detected_inconsistencies=5,
            true_inconsistencies=5,
            false_positives=0,
            false_negatives=0,
            max_simplex_size=3,
            total_checks=10,
        )
        
        assert result.precision == 1.0
        assert result.recall == 1.0
        assert result.f1_score == 1.0
    
    def test_partial_detection(self):
        """تست با detection ناقص"""
        result = BenchmarkResult(
            scenario_name="test",
            n_agents=5,
            n_beliefs=10,
            k_order=3,
            runtime_ms=1.5,
            memory_simplices=10,
            detected_inconsistencies=3,
            true_inconsistencies=5,
            false_positives=1,
            false_negatives=2,
            max_simplex_size=3,
            total_checks=10,
        )
        
        # TP = detected - FP = 3 - 1 = 2
        # Precision = TP / (TP + FP) = 2 / 3
        # Recall = TP / (TP + FN) = 2 / 4 = 0.5
        assert abs(result.precision - 2/3) < 0.001
        assert result.recall == 0.5
        assert abs(result.f1_score - 0.571) < 0.01


class TestPairwiseChecker:
    """تست PairwiseChecker baseline"""
    
    def test_consistent_beliefs(self):
        """تست با beliefs سازگار"""
        beliefs = [
            create_belief(1, "A", True),
            create_belief(2, "A", True),
            create_belief(3, "B", False),
        ]
        
        checker = PairwiseChecker()
        is_consistent, pairs = checker.check_consistency(beliefs)
        
        assert is_consistent
        assert len(pairs) == 0
        assert checker.check_count == 3  # 3 choose 2
    
    def test_inconsistent_pair(self):
        """تست با یک pair متناقض"""
        beliefs = [
            create_belief(1, "A", True),
            create_belief(2, "A", False),
            create_belief(3, "B", True),
        ]
        
        checker = PairwiseChecker()
        is_consistent, pairs = checker.check_consistency(beliefs)
        
        assert not is_consistent
        assert len(pairs) == 1
        assert pairs[0][0].value != pairs[0][1].value
    
    def test_misses_higher_order(self):
        """تست که pairwise higher-order را نمی‌بیند"""
        beliefs = [
            create_belief(1, "A", True),
            create_belief(2, "B", True),
            create_belief(3, "A AND B", False),  # Contradiction!
        ]
        
        checker = PairwiseChecker()
        is_consistent, pairs = checker.check_consistency(beliefs)
        
        # Pairwise thinks it's consistent (all different propositions)
        assert is_consistent
        assert len(pairs) == 0


class TestDatasetGenerator:
    """تست DatasetGenerator"""
    
    def test_generate_consistent(self):
        """تست تولید consistent dataset"""
        beliefs = DatasetGenerator.generate_consistent(n_agents=5, n_beliefs=3)
        
        # Should have 5 agents * 3 beliefs = 15 total beliefs
        assert len(beliefs) == 15
        
        # Group by proposition
        by_prop = {}
        for b in beliefs:
            prop = b.proposition.text
            if prop not in by_prop:
                by_prop[prop] = []
            by_prop[prop].append(b)
        
        # Each proposition should have 5 beliefs (one per agent)
        assert len(by_prop) == 3
        for prop_beliefs in by_prop.values():
            assert len(prop_beliefs) == 5
            # All should have same value (consistent)
            values = [b.value for b in prop_beliefs]
            assert len(set(values)) == 1
    
    def test_generate_pairwise_inconsistent(self):
        """تست تولید pairwise inconsistent dataset"""
        beliefs, inconsistent_count = DatasetGenerator.generate_pairwise_inconsistent(
            n_agents=3, n_beliefs=5
        )
        
        assert len(beliefs) == 15  # 3 agents * 5 beliefs
        assert inconsistent_count >= 0
    
    def test_generate_mixed(self):
        """تست تولید mixed dataset"""
        beliefs, inconsistent_count = DatasetGenerator.generate_mixed(
            n_agents=5, n_beliefs=10, inconsistency_rate=0.3
        )
        
        assert len(beliefs) == 50  # 5 agents * 10 beliefs
        assert inconsistent_count == 3  # 30% of 10


class TestBenchmarkRunner:
    """تست BenchmarkRunner"""
    
    def test_scalability_benchmark_runs(self):
        """تست که scalability benchmark اجرا می‌شود"""
        runner = BenchmarkRunner(use_optimized=True)
        results = runner.run_scalability_benchmark(
            agent_counts=[2, 5],
            beliefs_per_agent=3
        )
        
        assert len(results) == 2
        assert results[0].n_agents == 2
        assert results[1].n_agents == 5
        assert all(r.runtime_ms > 0 for r in results)
    
    def test_detection_rate_benchmark_runs(self):
        """تست که detection rate benchmark اجرا می‌شود"""
        runner = BenchmarkRunner(use_optimized=True)
        results = runner.run_detection_rate_benchmark(
            n_agents=5,
            inconsistency_rates=[0.0, 0.5]
        )
        
        assert len(results) == 2
        assert results[0].metadata["inconsistency_rate"] == 0.0
        assert results[1].metadata["inconsistency_rate"] == 0.5
    
    def test_comparison_benchmark_runs(self):
        """تست که comparison benchmark اجرا می‌شود"""
        runner = BenchmarkRunner(use_optimized=True)
        result = runner.run_comparison_benchmark(n_agents=4)
        
        assert "pairwise" in result
        assert "simplicial" in result
        assert "true_inconsistencies" in result
        
        # Simplicial should detect, pairwise should not
        assert result["simplicial"]["detected"] > result["pairwise"]["detected"]


class TestAdvancedScenarios:
    """تست Advanced Scenarios"""
    
    def test_xor_inconsistency(self):
        """تست XOR scenario"""
        beliefs, true_count, k_order = AdvancedScenarios.xor_inconsistency()
        
        assert len(beliefs) > 0
        assert true_count == 1
        assert k_order == 4
    
    def test_nested_implication(self):
        """تست nested implication scenario"""
        beliefs, true_count, k_order = AdvancedScenarios.nested_implication()
        
        assert len(beliefs) == 5
        assert true_count == 1
        assert k_order == 5
    
    def test_distributed_knowledge(self):
        """تست distributed knowledge scenario"""
        beliefs, true_count, k_order = AdvancedScenarios.distributed_knowledge_inconsistency()
        
        assert len(beliefs) == 3
        assert true_count == 1
        assert k_order == 3
    
    def test_generate_k_way(self):
        """تست generic k-way generator"""
        for k in [3, 4, 5]:
            beliefs, true_count, k_order = AdvancedScenarios.generate_k_way_inconsistency(k)
            
            assert len(beliefs) == k
            assert true_count == 1
            assert k_order == k
            
            # Check structure: k-1 individual propositions + 1 conjunction
            individual_props = [b for b in beliefs if "AND" not in b.proposition.text]
            conjunction_props = [b for b in beliefs if "AND" in b.proposition.text]
            
            assert len(individual_props) == k - 1
            assert len(conjunction_props) == 1


class TestIntegration:
    """Integration tests با real execution"""
    
    def test_full_benchmark_pipeline(self):
        """تست full pipeline از dataset تا result"""
        # Generate data
        beliefs = DatasetGenerator.generate_consistent(n_agents=3, n_beliefs=2)
        
        # Run through optimized complex
        from simplicial_llm.core.complex_optimized import OptimizedSimplicialComplex
        
        complex = OptimizedSimplicialComplex()
        inconsistencies = 0
        
        start = time.time()
        for belief in beliefs:
            result = complex.add_belief(belief)
            if not result.is_consistent:
                inconsistencies += 1
        runtime = (time.time() - start) * 1000
        
        # Should be consistent (no inconsistencies)
        assert inconsistencies == 0
        assert runtime < 100  # Should be fast
    
    def test_benchmark_result_export(self):
        """تست که results قابل serialize هستند"""
        import json
        
        result = BenchmarkResult(
            scenario_name="test",
            n_agents=5,
            n_beliefs=10,
            k_order=3,
            runtime_ms=1.5,
            memory_simplices=10,
            detected_inconsistencies=5,
            true_inconsistencies=5,
            false_positives=0,
            false_negatives=0,
            max_simplex_size=3,
            total_checks=10,
            metadata={"test": "value"}
        )
        
        # Convert to dict for JSON serialization
        result_dict = {
            "scenario_name": result.scenario_name,
            "n_agents": result.n_agents,
            "runtime_ms": result.runtime_ms,
            "precision": result.precision,
            "recall": result.recall,
            "f1_score": result.f1_score,
        }
        
        # Should be serializable
        json_str = json.dumps(result_dict)
        assert len(json_str) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
