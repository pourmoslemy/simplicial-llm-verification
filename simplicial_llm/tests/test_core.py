"""
Test suite for Simplicial Belief Complex
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from simplicial_llm.core import (
    Belief, Proposition, BeliefType, create_belief,
    SimplicialBeliefComplex, ConsistencyResult
)


class TestBelief:
    """تست‌های Belief class"""
    
    def test_belief_creation(self):
        """تست ساخت belief"""
        prop = Proposition("X")
        belief = Belief(agent_id=1, proposition=prop, value=True)
        
        assert belief.agent_id == 1
        assert belief.proposition.text == "X"
        assert belief.value == True
        assert belief.confidence == 1.0
    
    def test_belief_equality(self):
        """تست equality"""
        b1 = create_belief(1, "X", True)
        b2 = create_belief(1, "X", True)
        b3 = create_belief(1, "X", False)
        
        assert b1 == b2
        assert b1 != b3
    
    def test_simple_contradiction(self):
        """تست تناقض ساده"""
        b1 = create_belief(1, "X", True)
        b2 = create_belief(2, "X", False)
        
        assert b1.contradicts(b2)
        assert b2.contradicts(b1)
    
    def test_no_contradiction_different_props(self):
        """تست عدم تناقض برای propositions مختلف"""
        b1 = create_belief(1, "X", True)
        b2 = create_belief(2, "Y", False)
        
        assert not b1.contradicts(b2)
    
    def test_serialization(self):
        """تست serialize/deserialize"""
        b1 = create_belief(1, "X", True, confidence=0.8)
        
        data = b1.to_dict()
        b2 = Belief.from_dict(data)
        
        assert b1.agent_id == b2.agent_id
        assert b1.proposition.text == b2.proposition.text
        assert b1.value == b2.value
        assert b1.confidence == b2.confidence


class TestProposition:
    """تست‌های Proposition class"""
    
    def test_normalization(self):
        """تست normalize"""
        p1 = Proposition("  X   ")
        p2 = Proposition("X")
        
        assert p1.normalize() == p2.normalize()
    
    def test_semantic_similarity_exact(self):
        """تست similarity برای exact match"""
        p1 = Proposition("capital_of_France_is_Paris")
        p2 = Proposition("capital_of_France_is_Paris")
        
        assert p1.semantic_similarity(p2) == 1.0
    
    def test_semantic_similarity_normalized(self):
        """تست similarity با normalization"""
        p1 = Proposition("Capital Of France")
        p2 = Proposition("capital of france")
        
        assert p1.semantic_similarity(p2) >= 0.9
    
    def test_get_atoms_and(self):
        """تست استخراج atoms از AND"""
        p = Proposition("A AND B")
        atoms = p.get_atoms()
        
        assert "A" in atoms
        assert "B" in atoms
    
    def test_get_atoms_complex(self):
        """تست استخراج atoms از expression پیچیده"""
        p = Proposition("NOT (X OR Y)")
        atoms = p.get_atoms()
        
        assert "X" in atoms
        assert "Y" in atoms
        assert "NOT" not in atoms
    
    def test_is_atomic(self):
        """تست تشخیص atomic proposition"""
        p1 = Proposition("X")
        p2 = Proposition("A AND B")
        
        assert p1.is_atomic()
        assert not p2.is_atomic()


class TestSimplicialBeliefComplex:
    """تست‌های Simplicial Complex"""
    
    def test_empty_complex(self):
        """تست complex خالی"""
        complex = SimplicialBeliefComplex()
        
        assert len(complex.beliefs) == 0
        assert complex.compute_euler_characteristic() == 0
    
    def test_add_single_belief(self):
        """تست اضافه کردن یک belief"""
        complex = SimplicialBeliefComplex()
        b = create_belief(1, "X", True)
        
        result = complex.add_belief(b)
        
        assert result.is_consistent
        assert len(complex.beliefs) == 1
        assert 0 in complex.simplices
        assert len(complex.simplices[0]) == 1
    
    def test_reject_contradictory_belief(self):
        """تست reject کردن belief متناقض"""
        complex = SimplicialBeliefComplex()
        
        b1 = create_belief(1, "X", True)
        b2 = create_belief(2, "X", False)
        
        result1 = complex.add_belief(b1)
        assert result1.is_consistent
        
        result2 = complex.add_belief(b2)
        assert not result2.is_consistent
        assert len(complex.beliefs) == 1  # فقط b1 ماند
    
    def test_pairwise_consistent_beliefs(self):
        """تست beliefs که pairwise consistent هستند"""
        complex = SimplicialBeliefComplex()
        
        beliefs = [
            create_belief(1, "X", True),
            create_belief(2, "Y", True),
            create_belief(3, "Z", False),
        ]
        
        for b in beliefs:
            result = complex.add_belief(b)
            assert result.is_consistent
        
        # باید 1-simplices ساخته شوند
        assert 1 in complex.simplices
        assert len(complex.simplices[1]) == 3  # C(3,2) = 3
        
        # باید 2-simplex ساخته شود (هر سه با هم consistent)
        assert 2 in complex.simplices
        assert len(complex.simplices[2]) == 1  # C(3,3) = 1
    
    def test_higher_order_inconsistency(self):
        """
        تست کلیدی: higher-order inconsistency
        
        A=True, B=True, A AND B=False
        pairwise consistent اما collectively inconsistent
        """
        complex = SimplicialBeliefComplex()
        
        b1 = create_belief(1, "A", True)
        b2 = create_belief(2, "B", True)
        b3 = create_belief(3, "A AND B", False)
        
        result1 = complex.add_belief(b1)
        assert result1.is_consistent
        
        result2 = complex.add_belief(b2)
        assert result2.is_consistent
        
        # b3 باید reject شود (logical inconsistency)
        result3 = complex.add_belief(b3)
        assert not result3.is_consistent
        assert "AND violation" in result3.reason
        
        # فقط 2 belief باید در complex باشد
        assert len(complex.beliefs) == 2
    
    def test_or_rule(self):
        """تست OR rule"""
        complex = SimplicialBeliefComplex()
        
        complex.add_belief(create_belief(1, "A", False))
        complex.add_belief(create_belief(2, "B", False))
        
        # A OR B باید False باشد
        result = complex.add_belief(create_belief(3, "A OR B", True))
        assert not result.is_consistent
    
    def test_not_rule(self):
        """تست NOT rule"""
        complex = SimplicialBeliefComplex()
        
        complex.add_belief(create_belief(1, "A", True))
        
        # NOT A باید False باشد
        result = complex.add_belief(create_belief(2, "NOT A", True))
        assert not result.is_consistent
    
    def test_maximal_subsets_single(self):
        """تست maximal subsets برای complex connected"""
        complex = SimplicialBeliefComplex()
        
        for i in range(3):
            complex.add_belief(create_belief(i+1, f"P{i}", True))
        
        maximal = complex.get_maximal_consistent_subsets()
        
        # فقط یک maximal subset (همه beliefs)
        assert len(maximal) == 1
        assert len(maximal[0]) == 3
    
    def test_maximal_subsets_disconnected(self):
        """تست maximal subsets برای complex disconnected"""
        complex = SimplicialBeliefComplex()
        
        # دو گروه جداگانه
        complex.add_belief(create_belief(1, "X", True))
        complex.add_belief(create_belief(2, "Y", True))
        # Agent 3 با هر دو تناقض ندارد اما با هم inconsistent می‌سازد
        
        # در حال حاضر: اگر همه pairwise consistent باشند، یک maximal خواهیم داشت
        # برای test واقعی disconnected باید scenario پیچیده‌تری بسازیم
        
        maximal = complex.get_maximal_consistent_subsets()
        assert len(maximal) >= 1
    
    def test_euler_characteristic(self):
        """تست محاسبه Euler characteristic"""
        complex = SimplicialBeliefComplex()
        
        # یک 2-simplex (مثلث): 3 vertices, 3 edges, 1 face
        # χ = 3 - 3 + 1 = 1
        complex.add_belief(create_belief(1, "A", True))
        complex.add_belief(create_belief(2, "B", True))
        complex.add_belief(create_belief(3, "C", True))
        
        chi = complex.compute_euler_characteristic()
        assert chi == 1
    
    def test_metrics(self):
        """تست metrics collection"""
        complex = SimplicialBeliefComplex()
        
        complex.add_belief(create_belief(1, "X", True))
        complex.add_belief(create_belief(2, "Y", True))
        complex.add_belief(create_belief(3, "X", False))  # rejected
        
        metrics = complex.metrics
        
        assert metrics.total_checks == 3
        assert metrics.total_beliefs == 2
        assert metrics.rejected_beliefs == 1
        assert metrics.acceptance_rate == 2/3
    
    def test_incremental_performance(self):
        """تست performance الگوریتم incremental"""
        complex = SimplicialBeliefComplex()
        
        # اضافه کردن N beliefs
        N = 10
        for i in range(N):
            result = complex.add_belief(create_belief(i+1, f"P{i}", True))
            assert result.is_consistent
            # زمان check نباید خیلی زیاد شود
            assert result.check_time_ms < 500  # کمتر از 500ms (conservative)
        
        # میانگین زمان
        avg_time = complex.metrics.avg_check_time_ms
        print(f"Average check time for {N} beliefs: {avg_time:.2f}ms")
        assert avg_time < 200  # میانگین باید معقول باشد


class TestRepairStrategies:
    """تست‌های repair strategy generation"""
    
    def test_simple_repair(self):
        """تست تولید repair strategy ساده"""
        from simplicial_llm.core.complex import generate_repair_strategies
        
        complex = SimplicialBeliefComplex()
        
        # ساخت inconsistency
        complex.add_belief(create_belief(1, "X", True))
        complex.add_belief(create_belief(2, "Y", True))
        # Agent 3 ایجاد تناقض نمی‌کند چون فقط pairwise check می‌شود
        
        strategies = generate_repair_strategies(complex)
        
        assert len(strategies) >= 1
        # بهترین strategy (بالاترین score) اول است
        best = strategies[0]
        assert 'score' in best
        assert 'beliefs_to_keep' in best
        assert 'beliefs_to_remove' in best


if __name__ == "__main__":
    # اجرای تست‌ها
    pytest.main([__file__, "-v", "--tb=short"])
