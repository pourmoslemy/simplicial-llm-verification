"""
LLM API Clients
===============

Integration با OpenAI و Anthropic APIs
"""

import os
import time
from typing import List, Dict, Optional, AsyncIterator
from dataclasses import dataclass
import asyncio

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

from ..agents.base import LLMAgent, AgentConfig, AgentResponse
from ..core.belief import Belief, create_belief


@dataclass
class APIConfig:
    """تنظیمات API"""
    api_key: Optional[str] = None
    max_retries: int = 3
    timeout_seconds: int = 30
    rate_limit_delay: float = 0.1  # ثانیه بین calls


class OpenAIAgent(LLMAgent):
    """
    Agent با OpenAI API (GPT-4, GPT-3.5-turbo)
    """
    
    def __init__(self, config: AgentConfig, api_config: Optional[APIConfig] = None):
        super().__init__(config)
        
        if not OPENAI_AVAILABLE:
            raise ImportError("openai package not installed. Run: pip install openai")
        
        self.api_config = api_config or APIConfig()
        
        # API key از environment یا config
        api_key = self.api_config.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key required. Set OPENAI_API_KEY env var or pass api_config")
        
        self.client = openai.AsyncOpenAI(api_key=api_key)
        self.tokens_used = 0
    
    async def generate(self, prompt: str, context: Optional[Dict] = None) -> AgentResponse:
        """تولید پاسخ با OpenAI API"""
        start_time = time.time()
        
        # ساخت messages
        messages = []
        if self.config.system_prompt:
            messages.append({"role": "system", "content": self.config.system_prompt})
        
        # اضافه کردن context
        if context and 'history' in context:
            for msg in context['history']:
                messages.append(msg)
        
        messages.append({"role": "user", "content": prompt})
        
        # API call با retry
        for attempt in range(self.api_config.max_retries):
            try:
                response = await self.client.chat.completions.create(
                    model=self.config.model or "gpt-4",
                    messages=messages,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens,
                    timeout=self.api_config.timeout_seconds,
                )
                
                # استخراج پاسخ
                raw_text = response.choices[0].message.content
                tokens = response.usage.total_tokens if response.usage else 0
                self.tokens_used += tokens
                
                # Parse beliefs
                beliefs = self.parse_beliefs(raw_text)
                
                response_time = (time.time() - start_time) * 1000
                self.call_count += 1
                self.total_time_ms += response_time
                
                # Rate limiting
                await asyncio.sleep(self.api_config.rate_limit_delay)
                
                return AgentResponse(
                    agent_id=self.config.agent_id,
                    raw_text=raw_text,
                    beliefs=beliefs,
                    response_time_ms=response_time,
                    tokens_used=tokens,
                )
                
            except Exception as e:
                if attempt == self.api_config.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)  # Exponential backoff
        
        raise RuntimeError("Max retries exceeded")
    
    def parse_beliefs(self, text: str) -> List[Belief]:
        """
        استخراج beliefs از output
        
        Format انتظاری:
        BELIEF: proposition = value
        BELIEF: proposition = value [confidence]
        """
        beliefs = []
        
        for line in text.split('\n'):
            line = line.strip()
            if not line.startswith('BELIEF:'):
                continue
            
            # حذف BELIEF:
            content = line[7:].strip()
            
            # Parse: prop = value [confidence]
            if '=' not in content:
                continue
            
            parts = content.split('=')
            if len(parts) != 2:
                continue
            
            prop_text = parts[0].strip()
            value_part = parts[1].strip()
            
            # Parse value و confidence
            confidence = 1.0
            if '[' in value_part and ']' in value_part:
                value_str = value_part[:value_part.index('[')].strip()
                conf_str = value_part[value_part.index('[')+1:value_part.index(']')].strip()
                try:
                    confidence = float(conf_str)
                except:
                    pass
            else:
                value_str = value_part
            
            # Parse boolean value
            value = None
            if value_str.lower() in ['true', '1', 'yes']:
                value = True
            elif value_str.lower() in ['false', '0', 'no']:
                value = False
            else:
                continue
            
            belief = create_belief(
                agent_id=self.config.agent_id,
                proposition_text=prop_text,
                value=value,
                confidence=confidence
            )
            beliefs.append(belief)
        
        return beliefs


class AnthropicAgent(LLMAgent):
    """
    Agent با Anthropic API (Claude)
    """
    
    def __init__(self, config: AgentConfig, api_config: Optional[APIConfig] = None):
        super().__init__(config)
        
        if not ANTHROPIC_AVAILABLE:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")
        
        self.api_config = api_config or APIConfig()
        
        # API key
        api_key = self.api_config.api_key or os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("Anthropic API key required. Set ANTHROPIC_API_KEY env var")
        
        self.client = anthropic.AsyncAnthropic(api_key=api_key)
        self.tokens_used = 0
    
    async def generate(self, prompt: str, context: Optional[Dict] = None) -> AgentResponse:
        """تولید پاسخ با Claude API"""
        start_time = time.time()
        
        # ساخت messages
        messages = []
        
        # Context history
        if context and 'history' in context:
            for msg in context['history']:
                messages.append(msg)
        
        messages.append({"role": "user", "content": prompt})
        
        # API call
        for attempt in range(self.api_config.max_retries):
            try:
                response = await self.client.messages.create(
                    model=self.config.model or "claude-3-5-sonnet-20241022",
                    max_tokens=self.config.max_tokens or 1024,
                    temperature=self.config.temperature,
                    system=self.config.system_prompt or "",
                    messages=messages,
                )
                
                # استخراج پاسخ
                raw_text = response.content[0].text
                tokens = response.usage.input_tokens + response.usage.output_tokens
                self.tokens_used += tokens
                
                # Parse beliefs
                beliefs = self.parse_beliefs(raw_text)
                
                response_time = (time.time() - start_time) * 1000
                self.call_count += 1
                self.total_time_ms += response_time
                
                # Rate limiting
                await asyncio.sleep(self.api_config.rate_limit_delay)
                
                return AgentResponse(
                    agent_id=self.config.agent_id,
                    raw_text=raw_text,
                    beliefs=beliefs,
                    response_time_ms=response_time,
                    tokens_used=tokens,
                )
                
            except Exception as e:
                if attempt == self.api_config.max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)
        
        raise RuntimeError("Max retries exceeded")
    
    def parse_beliefs(self, text: str) -> List[Belief]:
        """استخراج beliefs - مشابه OpenAI"""
        beliefs = []
        
        for line in text.split('\n'):
            line = line.strip()
            if not line.startswith('BELIEF:'):
                continue
            
            content = line[7:].strip()
            if '=' not in content:
                continue
            
            parts = content.split('=')
            if len(parts) != 2:
                continue
            
            prop_text = parts[0].strip()
            value_part = parts[1].strip()
            
            confidence = 1.0
            if '[' in value_part and ']' in value_part:
                value_str = value_part[:value_part.index('[')].strip()
                conf_str = value_part[value_part.index('[')+1:value_part.index(']')].strip()
                try:
                    confidence = float(conf_str)
                except:
                    pass
            else:
                value_str = value_part
            
            value = None
            if value_str.lower() in ['true', '1', 'yes']:
                value = True
            elif value_str.lower() in ['false', '0', 'no']:
                value = False
            else:
                continue
            
            belief = create_belief(
                agent_id=self.config.agent_id,
                proposition_text=prop_text,
                value=value,
                confidence=confidence
            )
            beliefs.append(belief)
        
        return beliefs
