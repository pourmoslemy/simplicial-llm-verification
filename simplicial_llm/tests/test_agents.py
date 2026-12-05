"""
Test suite for Multi-Agent System
"""

import pytest
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from simplicial_llm.agents import (
    AgentConfig,
    MockLLMAgent,
    StructuredLLMAgent,
    MultiAgentOrchestrator,
)
from simplicial_llm.core import create_belief


class TestAgentConfig:
    """تست‌های AgentConfig"""
    
    def test_config_creation(self):
        """تست ساخت config"""
        config = AgentConfig(
            agent_id=1,
            model="gpt-4",
            temperature=0.5,
        )
        
        assert config.agent_id == 1
        assert config.model == "gpt-4"
        assert config.temperature == 0.5
        assert config.max_tokens == 1000  # default


class TestMockLLMAgent:
    """تست‌های MockLLMAgent"""
    
    @pytest.mark.asyncio
    async def test_mock_agent_basic(self):
        """تست basic functionality"""
        config = AgentConfig(agent_id=1, model="mock")
        agent = MockLLMAgent(config)
        
        response = await agent.generate("Test prompt")
        
        assert response.agent_id == 1
        assert response.raw_text is not None
        assert isinstance(response.beliefs, list)
    
    @pytest.mark.asyncio
    async def test_mock_agent_predefined_responses(self):
        """تست با پاسخ‌های از پیش تعریف شده"""
        config = AgentConfig(agent_id=1, model="mock")
        responses = [
            "BELIEF: X = True",
            "BELIEF: Y = False",
        ]
        agent = MockLLMAgent(config, responses=responses)
        
        # اولین call
        response1 = await agent.generate("prompt 1")
        assert response1.raw_text == "BELIEF: X = True"
        assert len(response1.beliefs) == 1
        assert response1.beliefs[0].proposition.text == "X"
        assert response1.beliefs[0].value == True
        
        # دومین call
        response2 = await agent.generate("prompt 2")
        assert response2.raw_text == "BELIEF: Y = False"
        assert len(response2.beliefs) == 1
        assert response2.beliefs[0].proposition.text == "Y"
        assert response2.beliefs[0].value == False
    
    @pytest.mark.asyncio
    async def test_mock_agent_belief_parsing(self):
        """تست parse کردن beliefs"""
        config = AgentConfig(agent_id=1, model="mock")
        responses = [
            """
            Some text before
            BELIEF: capital_of_France_is_Paris = True
            More text
            BELIEF: temperature_above_20 = False
            """
        ]
        agent = MockLLMAgent(config, responses=responses)
        
        response = await agent.generate("test")
        
        assert len(response.beliefs) == 2
        assert response.beliefs[0].proposition.text == "capital_of_France_is_Paris"
        assert response.beliefs[0].value == True
        assert response.beliefs[1].proposition.text == "temperature_above_20"
        assert response.beliefs[1].value == False
    
    def test_mock_agent_statistics(self):
        """تست آمار agent"""
        config = AgentConfig(agent_id=1, model="mock")
        agent = MockLLMAgent(config)
        
        async def run():
            await agent.generate("test 1")
            await agent.generate("test 2")
        
        asyncio.run(run())
        
        stats = agent.get_statistics()
        assert stats['call_count'] == 2
        assert stats['agent_id'] == 1


class TestStructuredLLMAgent:
    """تست‌های StructuredLLMAgent"""
    
    @pytest.mark.asyncio
    async def test_structured_agent_with_generator(self):
        """تست با custom generator"""
        def custom_generator(prompt, agent_id):
            return f"BELIEF: answer = True\nAgent {agent_id} responding"
        
        config = AgentConfig(agent_id=1, model="structured")
        agent = StructuredLLMAgent(config, response_generator=custom_generator)
        
        response = await agent.generate("What is the answer?")
        
        assert "Agent 1" in response.raw_text
        assert len(response.beliefs) == 1
        assert response.beliefs[0].proposition.text == "answer"


class TestMultiAgentOrchestrator:
    """تست‌های MultiAgentOrchestrator"""
    
    @pytest.mark.asyncio
    async def test_orchestrator_basic(self):
        """تست basic orchestration"""
        agents = [
            MockLLMAgent(
                AgentConfig(agent_id=1, model="mock"),
                responses=["BELIEF: X = True"]
            ),
            MockLLMAgent(
                AgentConfig(agent_id=2, model="mock"),
                responses=["BELIEF: Y = True"]
            ),
        ]
        
        orchestrator = MultiAgentOrchestrator(agents)
        result = await orchestrator.execute_task("Test task")
        
        assert result['num_agents'] == 2
        assert len(result['responses']) == 2
        assert result['consistency']['status'] == 'consistent'
    
    @pytest.mark.asyncio
    async def test_orchestrator_inconsistency_detection(self):
        """تست تشخیص inconsistency"""
        agents = [
            MockLLMAgent(
                AgentConfig(agent_id=1, model="mock"),
                responses=["BELIEF: X = True"]
            ),
            MockLLMAgent(
                AgentConfig(agent_id=2, model="mock"),
                responses=["BELIEF: X = False"]  # تناقض!
            ),
        ]
        
        orchestrator = MultiAgentOrchestrator(agents)
        result = await orchestrator.execute_task("Test task")
        
        assert result['consistency']['status'] == 'inconsistent'
        assert 'conflicting_belief' in result['consistency']
    
    @pytest.mark.asyncio
    async def test_orchestrator_selective_agents(self):
        """تست اجرا با subset از agents"""
        agents = [
            MockLLMAgent(AgentConfig(agent_id=1, model="mock")),
            MockLLMAgent(AgentConfig(agent_id=2, model="mock")),
            MockLLMAgent(AgentConfig(agent_id=3, model="mock")),
        ]
        
        orchestrator = MultiAgentOrchestrator(agents)
        result = await orchestrator.execute_task(
            "Test task",
            agent_ids=[1, 2]  # فقط agents 1 و 2
        )
        
        assert result['num_agents'] == 2
        assert len(result['responses']) == 2
    
    @pytest.mark.asyncio
    async def test_orchestrator_higher_order_inconsistency(self):
        """
        تست کلیدی: تشخیص higher-order inconsistency
        
        Agent 1: A = True
        Agent 2: B = True  
        Agent 3: A AND B = False
        
        Pairwise consistent اما collectively inconsistent
        """
        agents = [
            MockLLMAgent(
                AgentConfig(agent_id=1, model="mock"),
                responses=["BELIEF: A = True"]
            ),
            MockLLMAgent(
                AgentConfig(agent_id=2, model="mock"),
                responses=["BELIEF: B = True"]
            ),
            MockLLMAgent(
                AgentConfig(agent_id=3, model="mock"),
                responses=["BELIEF: A AND B = False"]
            ),
        ]
        
        orchestrator = MultiAgentOrchestrator(agents)
        result = await orchestrator.execute_task("Reasoning task")
        
        # باید inconsistency تشخیص داده شود
        assert result['consistency']['status'] == 'inconsistent'
        assert 'AND violation' in result['consistency']['reason']
    
    @pytest.mark.asyncio
    async def test_orchestrator_no_consistency_check(self):
        """تست با consistency checking غیرفعال"""
        agents = [
            MockLLMAgent(
                AgentConfig(agent_id=1, model="mock"),
                responses=["BELIEF: X = True"]
            ),
            MockLLMAgent(
                AgentConfig(agent_id=2, model="mock"),
                responses=["BELIEF: X = False"]
            ),
        ]
        
        orchestrator = MultiAgentOrchestrator(
            agents,
            enable_consistency_check=False
        )
        result = await orchestrator.execute_task("Test task")
        
        # consistency check نباید اجرا شده باشد
        assert result['consistency'] is None
    
    def test_orchestrator_statistics(self):
        """تست آمار orchestrator"""
        agents = [
            MockLLMAgent(AgentConfig(agent_id=1, model="mock")),
            MockLLMAgent(AgentConfig(agent_id=2, model="mock")),
        ]
        
        orchestrator = MultiAgentOrchestrator(agents)
        
        async def run():
            await orchestrator.execute_task("Task 1")
            await orchestrator.execute_task("Task 2")
        
        asyncio.run(run())
        
        stats = orchestrator.get_agent_statistics()
        assert len(stats) == 2
        assert stats[1]['call_count'] == 2
        assert stats[2]['call_count'] == 2


class TestEndToEnd:
    """تست‌های end-to-end"""
    
    @pytest.mark.asyncio
    async def test_multi_round_reasoning(self):
        """
        تست multi-round reasoning با consistency checking
        
        Round 1: Agents بر روی facts توافق می‌کنند
        Round 2: یک agent نتیجه‌گیری متناقض می‌کند
        """
        # Round 1: Facts
        agents_r1 = [
            MockLLMAgent(
                AgentConfig(agent_id=1, model="mock"),
                responses=["BELIEF: Paris_is_capital_of_France = True"]
            ),
            MockLLMAgent(
                AgentConfig(agent_id=2, model="mock"),
                responses=["BELIEF: Paris_is_in_Europe = True"]
            ),
        ]
        
        orchestrator = MultiAgentOrchestrator(agents_r1)
        result_r1 = await orchestrator.execute_task("What are the facts?")
        
        assert result_r1['consistency']['status'] == 'consistent'
        
        # Round 2: Reasoning
        agents_r2 = [
            MockLLMAgent(
                AgentConfig(agent_id=3, model="mock"),
                responses=[
                    "BELIEF: Paris_is_capital_of_France = True\n"
                    "BELIEF: Paris_is_in_Europe = True\n"
                    "BELIEF: Paris_is_capital_of_France AND Paris_is_in_Europe = False"
                ]
            ),
        ]
        
        orchestrator_r2 = MultiAgentOrchestrator(agents_r2)
        result_r2 = await orchestrator_r2.execute_task("What can we conclude?")
        
        # باید inconsistency تشخیص داده شود
        assert result_r2['consistency']['status'] == 'inconsistent'


if __name__ == "__main__":
    # اجرای تست‌ها
    pytest.main([__file__, "-v", "--tb=short"])
