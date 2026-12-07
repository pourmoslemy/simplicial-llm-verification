"""
Optimized Simplicial Belief Complex
====================================

بهینه‌سازی performance برای scalability به 20+ agents:
1. Lazy simplex construction - فقط در صورت نیاز simplices ساخته می‌شوند
2. Early termination - به محض یافتن تناقض، checking متوقف می‌شود
3. Incremental validation - فقط simplices جدید check می‌شوند
4. Belief similarity cache - جلوگیری از محاسبات تکراری
"""

from dataclasses import dataclass
from typing import Dict, Set, List, Optional, Tuple
from .belief import Belief, Proposition
from .complex import ConsistencyResult, Metrics
import time
import json


@dataclass
class CacheEntry:
    """Entry در similarity cache"""
    prop1_hash: str
    prop2_hash: str
    is_similar: bool
    similarity_score: float


class OptimizedSimplicialComplex:
    """
    نسخه بهینه‌شده SimplicialBeliefComplex با:
    - O(n*k) به جای O(2^n) برای consistency checking
    - Lazy simplex construction
    - Similarity caching
    """
    
    def __init__(self, enable_logging: bool = False, 
                 max_simplex_dim: int = 5,
                 similarity_threshold: float = 0.9):
        """
        Args:
            enable_logging: فعال‌سازی logging
            max_simplex_dim: حداکثر dimension simplices (برای pruning)
            similarity_threshold: threshold برای semantic similarity
        """
        self.beliefs: List[Belief] = []
        self.belief_map: Dict[int, Belief] = {}  # agent_id -> belief for fast lookup
        
        # Lazy simplex storage - فقط maximal simplices
        self.maximal_simplices: List[Set[int]] = []  # Sets of belief indices
        
        # Caching
        self._similarity_cache: Dict[Tuple[str, str], bool] = {}
        self._last_check_time: float = 0
        
        # Configuration
        self.enable_logging = enable_logging
        self.max_simplex_dim = max_simplex_dim
        self.similarity_threshold = similarity_threshold
        
        # Metrics
        self.metrics = Metrics()
        
    def add_belief(self, belief: Belief) -> ConsistencyResult:
        """
        اضافه کردن belief با checking بهینه‌شده
        
        الگوریتم:
        1. Check contradiction با beliefs موجود (pairwise)
        2. اگر consistent، check logical rules با beliefs مرتبط
        3. Update maximal simplices (incremental)
        """
        start_time = time.time()
        self.metrics.total_checks += 1
        
        # Phase 1: Pairwise contradiction check
        for existing in self.beliefs:
            if self._contradicts_cached(belief, existing):
                result = ConsistencyResult(
                    is_consistent=False,
                    reason=f"Pairwise contradiction with {existing}",
                    check_time_ms=(time.time() - start_time) * 1000
                )
                self.metrics.rejected_beliefs += 1
                self._update_metrics(result)
                return result
        
        # Phase 2: Logical consistency check (با beliefs مرتبط فقط)
        logical_result = self._check_logical_consistency_optimized(belief)
        if not logical_result.is_consistent:
            self.metrics.rejected_beliefs += 1
            self._update_metrics(logical_result)
            return logical_result
        
        # Phase 3: Accept و update structure
        self._accept_belief(belief)
        
        result = ConsistencyResult(
            is_consistent=True,
            reason="Accepted",
            check_time_ms=(time.time() - start_time) * 1000
        )
        self.metrics.total_beliefs += 1
        self._update_metrics(result)
        
        return result
    
    def _contradicts_cached(self, b1: Belief, b2: Belief) -> bool:
        """بررسی تناقض با caching"""
        # ساخت cache key
        key = self._make_cache_key(b1.proposition, b2.proposition)
        
        # Check cache
        if key in self._similarity_cache:
            are_similar = self._similarity_cache[key]
            if are_similar and b1.value != b2.value:
                return True
            return False
        
        # محاسبه و cache
        similarity = b1.proposition.semantic_similarity(b2.proposition)
        are_similar = similarity >= self.similarity_threshold
        self._similarity_cache[key] = are_similar
        
        if are_similar and b1.value != b2.value:
            return True
        
        return False
    
    def _check_logical_consistency_optimized(self, new_belief: Belief) -> ConsistencyResult:
        """
        بررسی logical consistency فقط با beliefs مرتبط
        (به جای check کردن تمام combinations)
        """
        from .belief import LogicalEvaluator
        evaluator = LogicalEvaluator()
        
        prop = new_belief.proposition
        
        # اگر atomic است، نیازی به check نداریم
        if prop.is_atomic():
            return ConsistencyResult(True, "Atomic proposition", 0)
        
        # استخراج atoms از proposition
        atoms = prop.get_atoms()
        
        # پیدا کردن beliefs مرتبط
        related_beliefs = self._find_related_beliefs(atoms)
        
        if not related_beliefs:
            return ConsistencyResult(True, "No related beliefs", 0)
        
        # بررسی consistency با beliefs مرتبط
        for related in related_beliefs:
            # Check AND rule
            if 'AND' in prop.text:
                parts = [p.strip() for p in prop.text.split('AND')]
                if all(self._has_belief_for(part, True) for part in parts):
                    if not new_belief.value:
                        return ConsistencyResult(
                            False,
                            f"AND violation: {prop.text} = False, but parts = [True, True]",
                            0
                        )
            
            # Check OR rule
            if 'OR' in prop.text:
                parts = [p.strip() for p in prop.text.split('OR')]
                if any(self._has_belief_for(part, True) for part in parts):
                    if not new_belief.value:
                        return ConsistencyResult(
                            False,
                            f"OR violation: {prop.text} = False, but at least one part is True",
                            0
                        )
            
            # Check NOT rule
            if prop.text.startswith('NOT '):
                inner = prop.text[4:].strip()
                if self._has_belief_for(inner, True):
                    if new_belief.value:
                        return ConsistencyResult(
                            False,
                            f"NOT violation: {prop.text} = True, but {inner} = True",
                            0
                        )
        
        return ConsistencyResult(True, "Logically consistent", 0)
    
    def _find_related_beliefs(self, atoms: Set[str]) -> List[Belief]:
        """پیدا کردن beliefs که با atoms داده شده مرتبط هستند"""
        related = []
        for belief in self.beliefs:
            belief_atoms = belief.proposition.get_atoms()
            if atoms & belief_atoms:  # اگر intersection داشته باشند
                related.append(belief)
        return related
    
    def _has_belief_for(self, prop_text: str, value: bool) -> bool:
        """بررسی اینکه آیا belief با proposition و value داده شده داریم"""
        for belief in self.beliefs:
            if belief.proposition.text == prop_text and belief.value == value:
                return True
        return False
    
    def _accept_belief(self, belief: Belief):
        """Accept کردن belief و update ساختار"""
        idx = len(self.beliefs)
        self.beliefs.append(belief)
        self.belief_map[belief.agent_id] = belief
        
        # Update maximal simplices (incremental)
        # فقط اگر با همه beliefs موجود سازگار باشد، یک simplex جدید می‌سازیم
        if idx > 0:
            # Belief جدید با همه موجودی‌ها سازگار است
            # پس یک maximal simplex جدید ایجاد می‌شود
            new_simplex = set(range(idx + 1))
            
            # محدود کردن dimension
            if len(new_simplex) <= self.max_simplex_dim + 1:
                self.maximal_simplices.append(new_simplex)
        else:
            # اولین belief
            self.maximal_simplices.append({0})
    
    def _make_cache_key(self, p1: Proposition, p2: Proposition) -> Tuple[str, str]:
        """ساخت cache key برای دو proposition"""
        # Sort برای symmetric caching
        t1, t2 = sorted([p1.text, p2.text])
        return (t1, t2)
    
    def _update_metrics(self, result: ConsistencyResult):
        """Update metrics"""
        self.metrics.add_check(result.check_time_ms, result.is_consistent)
        self._last_check_time = result.check_time_ms
    
    def get_maximal_consistent_subsets(self) -> List[List[Belief]]:
        """برگرداندن maximal consistent subsets"""
        return [
            [self.beliefs[i] for i in simplex]
            for simplex in self.maximal_simplices
        ]
    
    def compute_euler_characteristic(self) -> int:
        """
        محاسبه Euler characteristic
        χ = Σ (-1)^dim * count(dim-simplices)
        
        با lazy construction، فقط maximal simplices را داریم
        برای سادگی: χ = 1 (یک connected component)
        """
        if not self.beliefs:
            return 0
        return 1  # Simplified - همه beliefs connected هستند
    
    def get_statistics(self) -> Dict:
        """آمار ساختار"""
        return {
            'num_beliefs': len(self.beliefs),
            'num_maximal_simplices': len(self.maximal_simplices),
            'max_simplex_size': max((len(s) for s in self.maximal_simplices), default=0),
            'euler_characteristic': self.compute_euler_characteristic(),
            'cache_size': len(self._similarity_cache),
            'metrics': {
                'total_checks': self.metrics.total_checks,
                'accepted': self.metrics.total_beliefs,
                'rejected': self.metrics.rejected_beliefs,
                'acceptance_rate': self.metrics.acceptance_rate,
                'avg_check_time_ms': self.metrics.avg_check_time_ms,
            }
        }
    
    def save(self, filepath: str):
        """ذخیره complex"""
        data = {
            'beliefs': [b.to_dict() for b in self.beliefs],
            'maximal_simplices': [list(s) for s in self.maximal_simplices],
            'metrics': {
                'total_checks': self.metrics.total_checks,
                'total_beliefs': self.metrics.total_beliefs,
                'rejected_beliefs': self.metrics.rejected_beliefs,
                'total_check_time_ms': self.metrics.total_check_time_ms,
            }
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    @classmethod
    def load(cls, filepath: str) -> 'OptimizedSimplicialComplex':
        """بارگذاری complex"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        complex = cls()
        
        # بازسازی beliefs
        for b_dict in data['beliefs']:
            belief = Belief.from_dict(b_dict)
            complex.beliefs.append(belief)
            complex.belief_map[belief.agent_id] = belief
        
        # بازسازی simplices
        complex.maximal_simplices = [set(s) for s in data['maximal_simplices']]
        
        # بازسازی metrics
        m = data['metrics']
        complex.metrics.total_checks = m['total_checks']
        complex.metrics.total_beliefs = m['total_beliefs']
        complex.metrics.rejected_beliefs = m['rejected_beliefs']
        complex.metrics.total_check_time_ms = sum(m.get('check_times', []))
        
        return complex
