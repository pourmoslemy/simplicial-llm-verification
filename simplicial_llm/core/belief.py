"""
Core belief representation with semantic matching and enhanced contradiction detection.
"""

from dataclasses import dataclass, field
from typing import Optional, Set, Dict, Any
from enum import Enum
import hashlib
import re


class BeliefType(Enum):
    """انواع مختلف belief"""
    FACTUAL = "factual"           # پایه‌ای: "X = True"
    LOGICAL = "logical"           # ترکیبی: "A AND B = True"
    PROBABILISTIC = "probabilistic"  # احتمالی: "P(X) = 0.8"
    TEMPORAL = "temporal"         # زمانی: "X at time T"


@dataclass
class Proposition:
    """
    یک proposition - بیان قابل ارزیابی
    
    Examples:
        - "capital_of_France_is_Paris"
        - "A AND B"
        - "temperature > 20"
    """
    text: str
    prop_type: BeliefType = BeliefType.FACTUAL
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __hash__(self):
        return hash(self.text)
    
    def __eq__(self, other):
        if not isinstance(other, Proposition):
            return False
        return self.text == other.text
    
    def __repr__(self):
        return f"Prop({self.text})"
    
    def normalize(self) -> str:
        """نرمال‌سازی text برای مقایسه بهتر"""
        # حذف فاصله‌های اضافی
        normalized = re.sub(r'\s+', ' ', self.text.strip())
        # lowercase
        normalized = normalized.lower()
        return normalized
    
    def get_atoms(self) -> Set[str]:
        """
        استخراج atomic propositions از یک proposition ترکیبی
        
        Example:
            "A AND B" -> {"A", "B"}
            "NOT (X OR Y)" -> {"X", "Y"}
        """
        atoms = set()
        
        # حذف عملگرهای منطقی
        text = self.text
        for op in ['AND', 'OR', 'NOT', '(', ')', 'IMPLIES', 'IFF']:
            text = text.replace(op, ' ')
        
        # استخراج کلمات
        tokens = text.split()
        for token in tokens:
            token = token.strip()
            if token and token not in ['True', 'False', 'true', 'false']:
                atoms.add(token)
        
        return atoms
    
    def is_atomic(self) -> bool:
        """آیا این proposition atomic است (یعنی ترکیبی نیست)"""
        logical_ops = ['AND', 'OR', 'NOT', 'IMPLIES', 'IFF']
        return not any(op in self.text for op in logical_ops)
    
    def semantic_similarity(self, other: 'Proposition') -> float:
        """
        محاسبه شباهت معنایی دو proposition
        
        Returns: float between 0 (completely different) and 1 (identical)
        
        در حال حاضر: exact matching و string similarity ساده
        آینده: می‌توان از embedding models استفاده کرد
        """
        if self.text == other.text:
            return 1.0
        
        # Normalized comparison
        if self.normalize() == other.normalize():
            return 0.95
        
        # Token overlap
        tokens1 = set(self.normalize().split())
        tokens2 = set(other.normalize().split())
        
        if not tokens1 or not tokens2:
            return 0.0
        
        overlap = len(tokens1 & tokens2)
        total = len(tokens1 | tokens2)
        
        jaccard = overlap / total if total > 0 else 0.0
        
        return jaccard * 0.7  # scale down for partial match


@dataclass
class Belief:
    """
    یک belief از یک agent
    
    Belief = Agent asserts that Proposition has Value with Confidence
    """
    agent_id: int
    proposition: Proposition
    value: bool
    confidence: float = 1.0
    timestamp: Optional[float] = None
    source: Optional[str] = None  # کجا تولید شده (task, reasoning step, etc.)
    
    def __hash__(self):
        return hash((self.agent_id, self.proposition, self.value))
    
    def __eq__(self, other):
        if not isinstance(other, Belief):
            return False
        return (self.agent_id == other.agent_id and 
                self.proposition == other.proposition and 
                self.value == other.value)
    
    def __repr__(self):
        conf_str = f", conf={self.confidence:.2f}" if self.confidence < 1.0 else ""
        return f"Belief(agent={self.agent_id}, {self.proposition.text}={self.value}{conf_str})"
    
    def contradicts(self, other: 'Belief', threshold: float = 0.9) -> bool:
        """
        آیا با belief دیگری تناقض دارد؟
        
        Args:
            other: belief دیگر
            threshold: حداقل similarity برای اینکه دو proposition "یکی" در نظر گرفته شوند
        
        Returns:
            True اگر تناقض وجود داشته باشد
        """
        # اگر propositions مشابه هستند اما values متفاوت
        similarity = self.proposition.semantic_similarity(other.proposition)
        
        if similarity >= threshold:
            return self.value != other.value
        
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """تبدیل به dictionary برای serialization"""
        return {
            'agent_id': self.agent_id,
            'proposition': self.proposition.text,
            'prop_type': self.proposition.prop_type.value,
            'value': self.value,
            'confidence': self.confidence,
            'timestamp': self.timestamp,
            'source': self.source,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Belief':
        """ساخت از dictionary"""
        prop = Proposition(
            text=data['proposition'],
            prop_type=BeliefType(data.get('prop_type', 'factual'))
        )
        return cls(
            agent_id=data['agent_id'],
            proposition=prop,
            value=data['value'],
            confidence=data.get('confidence', 1.0),
            timestamp=data.get('timestamp'),
            source=data.get('source'),
        )


class LogicalEvaluator:
    """ارزیابی consistency منطقی یک مجموعه beliefs"""
    
    @staticmethod
    def evaluate(beliefs: list[Belief]) -> Optional[str]:
        """
        بررسی logical consistency
        
        Returns:
            None اگر consistent، وگرنه string توضیح inconsistency
        """
        # ساخت truth assignment
        truth_values = {}
        
        for b in beliefs:
            prop_text = b.proposition.normalize()
            
            if prop_text in truth_values:
                if truth_values[prop_text] != b.value:
                    return f"Contradiction: {prop_text}"
            else:
                truth_values[prop_text] = b.value
        
        # بررسی قوانین منطقی
        for b in beliefs:
            error = LogicalEvaluator._check_logical_rules(b, truth_values)
            if error:
                return error
        
        return None
    
    @staticmethod
    def _check_logical_rules(belief: Belief, truth_values: Dict[str, bool]) -> Optional[str]:
        """بررسی قوانین منطقی برای یک belief"""
        prop_text = belief.proposition.text
        value = belief.value
        
        # AND rule
        if " AND " in prop_text:
            parts = [p.strip() for p in prop_text.split(" AND ")]
            if all(p.lower() in truth_values for p in parts):
                expected = all(truth_values[p.lower()] for p in parts)
                if value != expected:
                    return f"AND violation: {prop_text} = {value}, but parts = {[truth_values[p.lower()] for p in parts]}"
        
        # OR rule
        elif " OR " in prop_text:
            parts = [p.strip() for p in prop_text.split(" OR ")]
            if all(p.lower() in truth_values for p in parts):
                expected = any(truth_values[p.lower()] for p in parts)
                if value != expected:
                    return f"OR violation: {prop_text} = {value}, but parts = {[truth_values[p.lower()] for p in parts]}"
        
        # NOT rule
        elif prop_text.startswith("NOT "):
            base = prop_text[4:].strip().lower()
            if base in truth_values:
                expected = not truth_values[base]
                if value != expected:
                    return f"NOT violation: {prop_text} = {value}, but {base} = {truth_values[base]}"
        
        # IMPLIES rule (A IMPLIES B = NOT A OR B)
        elif " IMPLIES " in prop_text:
            parts = [p.strip().lower() for p in prop_text.split(" IMPLIES ")]
            if len(parts) == 2 and all(p in truth_values for p in parts):
                a, b = parts[0], parts[1]
                expected = (not truth_values[a]) or truth_values[b]
                if value != expected:
                    return f"IMPLIES violation: {prop_text} = {value}"
        
        return None


def create_belief(agent_id: int, proposition_text: str, value: bool, 
                  confidence: float = 1.0, **kwargs) -> Belief:
    """Helper function برای ساخت سریع belief"""
    prop = Proposition(text=proposition_text)
    return Belief(agent_id=agent_id, proposition=prop, value=value, 
                  confidence=confidence, **kwargs)
