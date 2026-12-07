"""
Test: LLM API Integration
==========================

تست OpenAI و Anthropic agents
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch

from simplicial_llm.agents.base import AgentConfig
from simplicial_llm.integration.llm_clients import (
    OpenAIAgent,
    AnthropicAgent,
    APIConfig,
    OPENAI_AVAILABLE,
    ANTHROPIC_AVAILABLE,
)
from simplicial_llm.core.belief import Belief


class TestOpenAIAgent:
    """تست OpenAI agent"""
    
    def test_initialization_without_key(self):
        """باید خطا بدهد اگر API key نباشد"""
        config = AgentConfig(agent_id="test", model="gpt-4")
        api_config = APIConfig(api_key=None)
        
        with patch.dict('os.environ', {}, clear=True):
            if OPENAI_AVAILABLE:
                with pytest.raises(ValueError, match="API key required"):
                    OpenAIAgent(config, api_config)
    
    def test_initialization_with_key(self):
        """با API key باید موفق شود"""
        config = AgentConfig(agent_id="test", model="gpt-4")
        api_config = APIConfig(api_key="test-key")
        
        if OPENAI_AVAILABLE:
            agent = OpenAIAgent(config, api_config)
            assert agent.config.agent_id == "test"
            assert agent.tokens_used == 0
    
    def test_parse_beliefs_basic(self):
        """تست parse کردن beliefs از text"""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        config = AgentConfig(agent_id="agent1", model="gpt-4")
        api_config = APIConfig(api_key="test-key")
        agent = OpenAIAgent(config, api_config)
        
        text = """
Some text here
BELIEF: The sky is blue = true
BELIEF: Water is dry = false [0.9]
More text
BELIEF: Invalid line without equals
        """
        
        beliefs = agent.parse_beliefs(text)
        
        assert len(beliefs) == 2
        assert beliefs[0].proposition.text == "The sky is blue"
        assert beliefs[0].value is True
        assert beliefs[0].confidence == 1.0
        
        assert beliefs[1].proposition.text == "Water is dry"
        assert beliefs[1].value is False
        assert beliefs[1].confidence == 0.9
    
    def test_parse_beliefs_various_formats(self):
        """تست فرمت‌های مختلف"""
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        config = AgentConfig(agent_id="agent1")
        api_config = APIConfig(api_key="test-key")
        agent = OpenAIAgent(config, api_config)
        
        text = """
BELIEF: Prop A = true
BELIEF: Prop B = false
BELIEF: Prop C = True
BELIEF: Prop D = False
BELIEF: Prop E = 1
BELIEF: Prop F = 0
BELIEF: Prop G = yes
BELIEF: Prop H = no
        """
        
        beliefs = agent.parse_beliefs(text)
        assert len(beliefs) == 8
        
        # Check values
        assert beliefs[0].value is True
        assert beliefs[1].value is False
        assert beliefs[2].value is True
        assert beliefs[3].value is False
        assert beliefs[4].value is True
        assert beliefs[5].value is False
        assert beliefs[6].value is True
        assert beliefs[7].value is False
    
    @pytest.mark.asyncio
    async def test_generate_with_mock(self):
        """تست generate با mock API"""
        pytest.skip("Mock test skipped due to jiter import issue")
        if not OPENAI_AVAILABLE:
            pytest.skip("OpenAI not available")
        
        config = AgentConfig(agent_id="agent1", model="gpt-4")
        api_config = APIConfig(api_key="test-key")
        agent = OpenAIAgent(config, api_config)
        
        # Mock response
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "BELIEF: Test = true"
        mock_response.usage = Mock()
        mock_response.usage.total_tokens = 100
        
        # Mock client
        agent.client.chat.completions.create = AsyncMock(return_value=mock_response)
        
        # Test
        response = await agent.generate("Test prompt")
        
        assert response.agent_id == "agent1"
        assert "BELIEF: Test = true" in response.raw_text
        assert len(response.beliefs) == 1
        assert response.beliefs[0].value is True
        assert response.tokens_used == 100


class TestAnthropicAgent:
    """تست Anthropic agent"""
    
    def test_initialization_without_key(self):
        """باید خطا بدهد اگر API key نباشد"""
        config = AgentConfig(agent_id="test", model="claude-3-5-sonnet-20241022")
        api_config = APIConfig(api_key=None)
        
        with patch.dict('os.environ', {}, clear=True):
            if ANTHROPIC_AVAILABLE:
                with pytest.raises(ValueError, match="API key required"):
                    AnthropicAgent(config, api_config)
    
    def test_parse_beliefs(self):
        """تست parse - باید مشابه OpenAI باشد"""
        if not ANTHROPIC_AVAILABLE:
            pytest.skip("Anthropic not available")
        
        config = AgentConfig(agent_id="agent1")
        api_config = APIConfig(api_key="test-key")
        agent = AnthropicAgent(config, api_config)
        
        text = "BELIEF: X = true\nBELIEF: Y = false [0.8]"
        beliefs = agent.parse_beliefs(text)
        
        assert len(beliefs) == 2
        assert beliefs[0].value is True
        assert beliefs[1].value is False
        assert beliefs[1].confidence == 0.8
    
    @pytest.mark.asyncio
    async def test_generate_with_mock(self):
        """تست generate با mock"""
        pytest.skip("Mock test skipped due to jiter import issue")
        if not ANTHROPIC_AVAILABLE:
            pytest.skip("Anthropic not available")
        
        config = AgentConfig(agent_id="agent1")
        api_config = APIConfig(api_key="test-key")
        agent = AnthropicAgent(config, api_config)
        
        # Mock response
        mock_response = Mock()
        mock_response.content = [Mock()]
        mock_response.content[0].text = "BELIEF: Claude test = true"
        mock_response.usage = Mock()
        mock_response.usage.input_tokens = 50
        mock_response.usage.output_tokens = 50
        
        # Mock client
        agent.client.messages.create = AsyncMock(return_value=mock_response)
        
        # Test
        response = await agent.generate("Test prompt")
        
        assert response.agent_id == "agent1"
        assert "BELIEF: Claude test = true" in response.raw_text
        assert response.tokens_used == 100


class TestAPIConfig:
    """تست API configuration"""
    
    def test_default_config(self):
        """تست default values"""
        config = APIConfig()
        assert config.api_key is None
        assert config.max_retries == 3
        assert config.timeout_seconds == 30
        assert config.rate_limit_delay == 0.1
    
    def test_custom_config(self):
        """تست custom values"""
        config = APIConfig(
            api_key="test-key",
            max_retries=5,
            timeout_seconds=60,
            rate_limit_delay=0.5
        )
        assert config.api_key == "test-key"
        assert config.max_retries == 5
        assert config.timeout_seconds == 60
        assert config.rate_limit_delay == 0.5
