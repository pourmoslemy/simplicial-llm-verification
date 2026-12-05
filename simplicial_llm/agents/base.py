"""
Abstract LLM Agent Interface and Multi-Agent Orchestration
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import time

from ..core.belief import Belief, Proposition, create_belief


@dataclass
class AgentConfig:
    """تنظیمات یک LLM agent"""
    agent_id: int
    model: str = "gpt-4"  # e.g., "gpt-4", "claude-3-opus"
    temperature: float = 0.7
    max_tokens: int = 1000
    system_prompt: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentResponse:
    """پاسخ یک LLM agent"""
    agent_id: int
    raw_text: str
    beliefs: List[Belief]
    response_time_ms: float
    tokens_used: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class LLMAgent(ABC):
    """
    Abstract base class برای LLM agents
    
    هر provider (OpenAI, Anthropic, etc.) این را implement می‌کند
    """
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.call_count = 0
        self.total_time_ms = 0.0
    
    @abstractmethod
    async def generate(self, prompt: str, context: Optional[Dict] = None) -> AgentResponse:
        """
        تولید پاسخ از LLM
        
        Args:
            prompt: prompt ورودی
            context: اطلاعات اضافی (تاریخچه، etc.)
        
        Returns:
            AgentResponse شامل text و extracted beliefs
        """
        pass
    
    @abstractmethod
    def parse_beliefs(self, text: str) -> List[Belief]:
        """
        استخراج beliefs از text تولید شده
        
        Args:
            text: متن خروجی LLM
        
        Returns:
            لیست beliefs استخراج شده
        """
        pass
    
    def get_statistics(self) -> Dict[str, Any]:
        """آمار agent"""
        return {
            'agent_id': self.config.agent_id,
            'model': self.config.model,
            'call_count': self.call_count,
            'total_time_ms': self.total_time_ms,
            'avg_time_ms': self.total_time_ms / self.call_count if self.call_count > 0 else 0,
        }


class MockLLMAgent(LLMAgent):
    """
    Mock LLM agent برای testing
    
    از پاسخ‌های از پیش تعریف شده استفاده می‌کند
    """
    
    def __init__(self, config: AgentConfig, 
                 responses: Optional[List[str]] = None):
        super().__init__(config)
        self.responses = responses or []
        self.response_index = 0
    
    async def generate(self, prompt: str, context: Optional[Dict] = None) -> AgentResponse:
        """تولید پاسخ mock"""
        start_time = time.time()
        
        # اگر response از پیش تعریف شده داریم
        if self.response_index < len(self.responses):
            text = self.responses[self.response_index]
            self.response_index += 1
        else:
            text = f"Mock response from Agent {self.config.agent_id}"
        
        # استخراج beliefs
        beliefs = self.parse_beliefs(text)
        
        response_time = (time.time() - start_time) * 1000
        self.call_count += 1
        self.total_time_ms += response_time
        
        return AgentResponse(
            agent_id=self.config.agent_id,
            raw_text=text,
            beliefs=beliefs,
            response_time_ms=response_time
        )
    
    def parse_beliefs(self, text: str) -> List[Belief]:
        """
        استخراج beliefs از text
        
        Format مورد انتظار:
            BELIEF: proposition = value
            
        مثال:
            BELIEF: capital_of_France_is_Paris = True
            BELIEF: temperature_above_20 = False
        """
        beliefs = []
        
        for line in text.split('\n'):
            line = line.strip()
            
            if line.startswith('BELIEF:'):
                # حذف "BELIEF:"
                belief_str = line[7:].strip()
                
                # پارس کردن "proposition = value"
                if '=' in belief_str:
                    parts = belief_str.split('=')
                    if len(parts) == 2:
                        prop_text = parts[0].strip()
                        value_str = parts[1].strip().lower()
                        
                        value = value_str in ['true', '1', 'yes']
                        
                        belief = create_belief(
                            agent_id=self.config.agent_id,
                            proposition_text=prop_text,
                            value=value,
                            source="mock_llm"
                        )
                        beliefs.append(belief)
        
        return beliefs


class StructuredLLMAgent(LLMAgent):
    """
    LLM Agent که از structured output استفاده می‌کند
    
    در حال حاضر: simple pattern matching
    آینده: JSON schema, function calling, etc.
    """
    
    def __init__(self, config: AgentConfig, 
                 response_generator=None):
        super().__init__(config)
        self.response_generator = response_generator
    
    async def generate(self, prompt: str, context: Optional[Dict] = None) -> AgentResponse:
        """تولید پاسخ structured"""
        start_time = time.time()
        
        # استفاده از generator اگر موجود است
        if self.response_generator:
            text = self.response_generator(prompt, self.config.agent_id)
        else:
            text = self._default_generate(prompt)
        
        beliefs = self.parse_beliefs(text)
        
        response_time = (time.time() - start_time) * 1000
        self.call_count += 1
        self.total_time_ms += response_time
        
        return AgentResponse(
            agent_id=self.config.agent_id,
            raw_text=text,
            beliefs=beliefs,
            response_time_ms=response_time
        )
    
    def _default_generate(self, prompt: str) -> str:
        """تولید پاسخ پیش‌فرض"""
        return f"Agent {self.config.agent_id} processed: {prompt[:50]}..."
    
    def parse_beliefs(self, text: str) -> List[Belief]:
        """استخراج beliefs از structured output"""
        # مشابه MockLLMAgent
        beliefs = []
        
        for line in text.split('\n'):
            line = line.strip()
            
            if line.startswith('BELIEF:'):
                belief_str = line[7:].strip()
                
                if '=' in belief_str:
                    parts = belief_str.split('=')
                    if len(parts) == 2:
                        prop_text = parts[0].strip()
                        value_str = parts[1].strip().lower()
                        value = value_str in ['true', '1', 'yes']
                        
                        belief = create_belief(
                            agent_id=self.config.agent_id,
                            proposition_text=prop_text,
                            value=value,
                            source="structured_llm"
                        )
                        beliefs.append(belief)
        
        return beliefs


class MultiAgentOrchestrator:
    """
    هماهنگ‌کننده multi-agent system
    
    وظایف:
    - مدیریت agents
    - توزیع tasks
    - جمع‌آوری و یکپارچه‌سازی پاسخ‌ها
    - بررسی consistency
    """
    
    def __init__(self, agents: List[LLMAgent], 
                 enable_consistency_check: bool = True):
        self.agents = {agent.config.agent_id: agent for agent in agents}
        self.enable_consistency_check = enable_consistency_check
        self.execution_history: List[Dict] = []
    
    async def execute_task(self, 
                          task: str, 
                          agent_ids: Optional[List[int]] = None,
                          context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        اجرای یک task توسط چند agent
        
        Args:
            task: توضیح task
            agent_ids: کدام agents باید اجرا کنند (None = همه)
            context: context اضافی
        
        Returns:
            نتایج شامل پاسخ‌ها و وضعیت consistency
        """
        start_time = time.time()
        
        # انتخاب agents
        if agent_ids is None:
            selected_agents = list(self.agents.values())
        else:
            selected_agents = [self.agents[aid] for aid in agent_ids 
                              if aid in self.agents]
        
        # اجرای موازی (در حال حاضر: sequential، می‌توان parallel کرد)
        responses = []
        all_beliefs = []
        
        for agent in selected_agents:
            response = await agent.generate(task, context)
            responses.append(response)
            all_beliefs.extend(response.beliefs)
        
        # بررسی consistency
        consistency_result = None
        if self.enable_consistency_check and all_beliefs:
            from ..core.complex import SimplicialBeliefComplex
            
            complex = SimplicialBeliefComplex(enable_logging=False)
            
            for belief in all_beliefs:
                result = complex.add_belief(belief)
                if not result.is_consistent:
                    consistency_result = {
                        'status': 'inconsistent',
                        'reason': result.reason,
                        'conflicting_belief': belief.to_dict(),
                    }
                    break
            
            if consistency_result is None:
                consistency_result = {
                    'status': 'consistent',
                    'num_beliefs': len(all_beliefs),
                    'structure': complex.get_statistics(),
                }
        
        execution_time = (time.time() - start_time) * 1000
        
        # نتیجه
        result = {
            'task': task,
            'num_agents': len(selected_agents),
            'responses': [
                {
                    'agent_id': r.agent_id,
                    'text': r.raw_text,
                    'beliefs': [b.to_dict() for b in r.beliefs],
                    'response_time_ms': r.response_time_ms,
                }
                for r in responses
            ],
            'consistency': consistency_result,
            'execution_time_ms': execution_time,
        }
        
        # ثبت در history
        self.execution_history.append(result)
        
        return result
    
    def get_agent_statistics(self) -> Dict[int, Dict]:
        """آمار تمام agents"""
        return {
            agent_id: agent.get_statistics() 
            for agent_id, agent in self.agents.items()
        }
    
    def print_summary(self):
        """چاپ خلاصه اجراها"""
        print("\n" + "═" * 70)
        print("Multi-Agent System Summary")
        print("═" * 70)
        
        print(f"\n👥 Agents: {len(self.agents)}")
        for agent_id, agent in self.agents.items():
            stats = agent.get_statistics()
            print(f"  Agent {agent_id} ({agent.config.model}): "
                  f"{stats['call_count']} calls, "
                  f"avg {stats['avg_time_ms']:.1f}ms")
        
        print(f"\n📋 Tasks executed: {len(self.execution_history)}")
        
        consistent_count = sum(
            1 for exec_result in self.execution_history
            if exec_result.get('consistency', {}).get('status') == 'consistent'
        )
        
        if self.execution_history:
            print(f"  Consistent: {consistent_count}/{len(self.execution_history)} "
                  f"({consistent_count/len(self.execution_history):.1%})")
