"""
Advanced Benchmark Scenarios
=============================

سناریوهای پیچیده‌تر برای ارزیابی k-way inconsistencies
"""

from typing import List, Tuple
from ..core.belief import Belief, create_belief
import random


class AdvancedScenarios:
    """سناریوهای benchmark پیشرفته"""
    
    @staticmethod
    def xor_inconsistency(n_agents: int = 3) -> Tuple[List[Belief], int, int]:
        """
        XOR inconsistency: A ⊕ B ⊕ C = True
        اما A=True, B=True, C=True → تناقض
        
        Returns:
            (beliefs, true_inconsistencies, k_order)
        """
        beliefs = []
        
        # Agents agree on individual propositions
        beliefs.append(create_belief(1, "A", True))
        beliefs.append(create_belief(2, "B", True))
        beliefs.append(create_belief(3, "C", True))
        
        # But XOR constraint violated
        beliefs.append(create_belief(4, "A XOR B XOR C", True))
        
        return beliefs, 1, 4  # 4-way inconsistency
    
    @staticmethod
    def nested_implication() -> Tuple[List[Belief], int, int]:
        """
        Nested implication chain با inconsistency:
        A → B, B → C, C → D, but A=True and D=False
        
        Returns:
            (beliefs, true_inconsistencies, k_order)
        """
        beliefs = []
        
        # Implication chain
        beliefs.append(create_belief(1, "A implies B", True))
        beliefs.append(create_belief(2, "B implies C", True))
        beliefs.append(create_belief(3, "C implies D", True))
        
        # Contradictory endpoints
        beliefs.append(create_belief(4, "A", True))
        beliefs.append(create_belief(5, "D", False))
        
        return beliefs, 1, 5  # 5-way inconsistency
    
    @staticmethod
    def majority_voting_paradox(n_agents: int = 5) -> Tuple[List[Belief], int, int]:
        """
        Voting paradox: اکثریت روی هر pair موافق، اما globally inconsistent
        
        مثال: A>B, B>C, C>A (cyclic preferences)
        """
        beliefs = []
        
        # Cyclic preferences
        # Agents 1,2,3: A > B
        for i in range(1, 4):
            beliefs.append(create_belief(i, "A better than B", True))
        
        # Agents 2,3,4: B > C
        for i in range(2, 5):
            beliefs.append(create_belief(i, "B better than C", True))
        
        # Agents 3,4,5: C > A
        for i in range(3, 6):
            beliefs.append(create_belief(i, "C better than A", True))
        
        # Transitivity constraint violated
        beliefs.append(create_belief(6, "preferences are transitive", True))
        
        return beliefs, 1, n_agents + 1
    
    @staticmethod
    def distributed_knowledge_inconsistency() -> Tuple[List[Belief], int, int]:
        """
        هر agent یک piece از knowledge دارد، اما together inconsistent
        
        مثال:
        Agent1: "box is red" = True
        Agent2: "box is blue" = True  
        Agent3: "box has only one color" = True
        """
        beliefs = []
        
        beliefs.append(create_belief(1, "box is red", True))
        beliefs.append(create_belief(2, "box is blue", True))
        beliefs.append(create_belief(3, "box has only one color", True))
        
        return beliefs, 1, 3
    
    @staticmethod
    def planning_conflict(n_steps: int = 4) -> Tuple[List[Belief], int, int]:
        """
        Planning inconsistency: هر step locally valid، اما plan globally infeasible
        
        مثال:
        Step1: at(A)
        Step2: at(B) [requires move(A,B)]
        Step3: at(C) [requires move(B,C)]
        Step4: at(A) [requires move(C,A)]
        But: "total_time < 2" (can't do 3 moves in time < 2)
        """
        beliefs = []
        
        beliefs.append(create_belief(1, "at_step1_location_A", True))
        beliefs.append(create_belief(2, "at_step2_location_B", True))
        beliefs.append(create_belief(3, "at_step3_location_C", True))
        beliefs.append(create_belief(4, "at_step4_location_A", True))
        beliefs.append(create_belief(5, "each_move_takes_one_timestep", True))
        beliefs.append(create_belief(6, "total_time_less_than_2", True))
        
        return beliefs, 1, 6
    
    @staticmethod
    def partial_observability_conflict() -> Tuple[List[Belief], int, int]:
        """
        Multi-agent partial observability leading to inconsistency
        
        Agent1 sees: door is open
        Agent2 sees: door is closed
        Agent3 knows: door state is consistent across observations
        """
        beliefs = []
        
        beliefs.append(create_belief(1, "door_is_open", True, confidence=0.9))
        beliefs.append(create_belief(2, "door_is_closed", True, confidence=0.9))
        beliefs.append(create_belief(3, "door_state_is_consistent", True, confidence=1.0))
        
        return beliefs, 1, 3
    
    @staticmethod
    def resource_allocation_conflict(n_agents: int = 4) -> Tuple[List[Belief], int, int]:
        """
        Resource allocation conflict:
        Multiple agents need same exclusive resource
        
        Agent1: I_need_resource_R
        Agent2: I_need_resource_R
        Agent3: resource_R_is_exclusive (only one can have it)
        Agent4: both_Agent1_and_Agent2_will_get_R
        """
        beliefs = []
        
        beliefs.append(create_belief(1, "Agent1_needs_resource_R", True))
        beliefs.append(create_belief(2, "Agent2_needs_resource_R", True))
        beliefs.append(create_belief(3, "resource_R_is_exclusive", True))
        beliefs.append(create_belief(4, "both_agents_will_get_R", True))
        
        return beliefs, 1, 4
    
    @staticmethod
    def generate_k_way_inconsistency(k: int) -> Tuple[List[Belief], int, int]:
        """
        تولید generic k-way inconsistency
        
        Pattern: k-1 propositions با AND constraint
        P1=True, P2=True, ..., P(k-1)=True, but P1∧P2∧...∧P(k-1)=False
        
        Args:
            k: order of inconsistency
            
        Returns:
            (beliefs, true_inconsistencies, k_order)
        """
        beliefs = []
        
        # Individual propositions (all true)
        prop_names = []
        for i in range(1, k):
            prop_name = f"P{i}"
            prop_names.append(prop_name)
            beliefs.append(create_belief(i, prop_name, True))
        
        # Conjunction is false (contradiction!)
        conjunction = " AND ".join(prop_names)
        beliefs.append(create_belief(k, conjunction, False))
        
        return beliefs, 1, k


def run_advanced_benchmarks():
    """اجرای تمام سناریوهای پیشرفته"""
    from ..core.complex_optimized import OptimizedSimplicialComplex
    from .benchmarks import PairwiseChecker
    import time
    
    scenarios = [
        ("XOR Inconsistency", AdvancedScenarios.xor_inconsistency()),
        ("Nested Implication", AdvancedScenarios.nested_implication()),
        ("Majority Voting Paradox", AdvancedScenarios.majority_voting_paradox()),
        ("Distributed Knowledge", AdvancedScenarios.distributed_knowledge_inconsistency()),
        ("Planning Conflict", AdvancedScenarios.planning_conflict()),
        ("Partial Observability", AdvancedScenarios.partial_observability_conflict()),
        ("Resource Allocation", AdvancedScenarios.resource_allocation_conflict()),
    ]
    
    # Add k-way inconsistencies for k=3,4,5,6
    for k in [3, 4, 5, 6]:
        scenarios.append((f"{k}-way Generic", AdvancedScenarios.generate_k_way_inconsistency(k)))
    
    print("=" * 80)
    print("ADVANCED SCENARIOS: K-WAY INCONSISTENCY DETECTION")
    print("=" * 80)
    print(f"\n{'Scenario':<30} {'K-Order':<10} {'Pairwise':<12} {'Simplicial':<12} {'Advantage':<10}")
    print("-" * 80)
    
    results = []
    
    for name, (beliefs, true_count, k_order) in scenarios:
        # Pairwise check
        pairwise = PairwiseChecker()
        is_consistent, pairs = pairwise.check_consistency(beliefs)
        pairwise_detected = len(pairs)
        
        # Simplicial check
        complex = OptimizedSimplicialComplex()
        simplicial_detected = 0
        for belief in beliefs:
            result = complex.add_belief(belief)
            if not result.is_consistent:
                simplicial_detected += 1
                break  # First detection is enough
        
        advantage = "✅" if simplicial_detected > pairwise_detected else "❌"
        
        print(f"{name:<30} {k_order:<10} {pairwise_detected:<12} {simplicial_detected:<12} {advantage:<10}")
        
        results.append({
            "name": name,
            "k_order": k_order,
            "pairwise": pairwise_detected,
            "simplicial": simplicial_detected,
            "advantage": simplicial_detected > pairwise_detected,
        })
    
    print("-" * 80)
    
    # Summary statistics
    total = len(results)
    simplicial_wins = sum(1 for r in results if r["advantage"])
    
    print(f"\n📊 Summary:")
    print(f"   Total scenarios: {total}")
    print(f"   Simplicial advantage: {simplicial_wins}/{total} ({100*simplicial_wins/total:.1f}%)")
    print(f"   Average k-order: {sum(r['k_order'] for r in results)/total:.1f}")
    
    return results


if __name__ == "__main__":
    run_advanced_benchmarks()
