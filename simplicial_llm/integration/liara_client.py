"""
Liara AI Integration for Simplicial LLM Framework

Liara.ir provides access to multiple AI models through a unified API.
This module adapts our existing OpenAI-compatible agents to work with Liara.

Supported models:
- GPT-4, GPT-3.5-turbo (OpenAI)
- Gemini Pro (Google)
- Claude (Anthropic, if available)

Usage:
    agent = LiaraAgent(
        model="gpt-4",
        api_key="your_liara_api_key",
        agent_id="agent_1"
    )
"""

import os
from typing import Optional, Dict, Any, List
import logging

from .llm_clients import OpenAIAgent, APIConfig
from ..agents.base import AgentConfig

logger = logging.getLogger(__name__)


# Liara configuration
LIARA_CONFIG = {
    "base_url": "https://api.liara.ir/v1",  # Official Liara AI endpoint
    "supported_models": {
        "gpt-4": "gpt-4",
        "gpt-3.5-turbo": "gpt-3.5-turbo", 
        "gpt-4-turbo": "gpt-4-turbo-preview",
        "gemini-pro": "gemini-1.5-pro",
        "gemini-flash": "gemini-1.5-flash",
    },
    "default_model": "gpt-4",
    "rate_limit_delay": 1.0,  # seconds between requests
}


class LiaraAgent(OpenAIAgent):
    """
    Liara AI agent - compatible with OpenAI API structure.
    
    Liara uses the same API format as OpenAI, so we inherit from OpenAIAgent
    and just override the base_url.
    
    Example:
        >>> agent = LiaraAgent(
        ...     model="gpt-4",
        ...     api_key=os.getenv("LIARA_API_KEY"),
        ...     agent_id="liara_agent_1"
        ... )
        >>> beliefs = await agent.get_beliefs("What is 2+2?")
    """
    
    def __init__(
        self,
        model: str = "gpt-4",
        api_key: Optional[str] = None,
        agent_id: str = "liara_agent",
        temperature: float = 0.7,
        max_retries: int = 3,
        rate_limit_delay: float = 1.0,
        base_url: Optional[str] = None,
        system_prompt: Optional[str] = None,
        **kwargs
    ):
        """
        Initialize Liara agent.
        
        Args:
            model: Model name (gpt-4, gpt-3.5-turbo, gemini-pro, etc.)
            api_key: Liara API key (or set LIARA_API_KEY env var)
            agent_id: Unique identifier for this agent
            temperature: Sampling temperature (0.0 to 1.0)
            max_retries: Maximum retry attempts for API calls
            rate_limit_delay: Delay between API calls (seconds)
            base_url: Override base URL (defaults to Liara endpoint)
            system_prompt: System prompt for the agent
            **kwargs: Additional arguments passed to OpenAI client
        """
        # Get API key from environment if not provided
        if api_key is None:
            api_key = os.getenv("LIARA_API_KEY")
            if api_key is None:
                raise ValueError(
                    "Liara API key required. Set LIARA_API_KEY environment variable "
                    "or pass api_key parameter."
                )
        
        # Validate model
        if model not in LIARA_CONFIG["supported_models"]:
            logger.warning(
                f"Model '{model}' not in known Liara models. "
                f"Supported: {list(LIARA_CONFIG['supported_models'].keys())}"
            )
        
        # Map to Liara model name
        liara_model = LIARA_CONFIG["supported_models"].get(model, model)
        
        # Use Liara base URL
        if base_url is None:
            base_url = LIARA_CONFIG["base_url"]
        
        logger.info(
            f"Initializing Liara agent '{agent_id}' with model '{liara_model}' "
            f"at {base_url}"
        )
        
        # Create AgentConfig for parent class
        agent_config = AgentConfig(
            agent_id=agent_id,
            model=liara_model,
            temperature=temperature,
            system_prompt=system_prompt or (
                "You are a helpful AI assistant. When asked to evaluate statements, "
                "respond with beliefs in this format:\n"
                "BELIEF: [proposition] = [true/false] [optional confidence]"
            ),
        )
        
        # Create APIConfig for parent class
        api_config = APIConfig(
            api_key=api_key,
            max_retries=max_retries,
            rate_limit_delay=rate_limit_delay,
        )
        
        # Initialize parent OpenAIAgent with Liara configuration
        super().__init__(config=agent_config, api_config=api_config)
        
        # Override base_url for Liara endpoint
        import openai
        self.client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url,
            **kwargs
        )
        
        self.provider = "liara"
        self.base_url = base_url
        self.model = liara_model
    
    def __repr__(self) -> str:
        return (
            f"LiaraAgent(agent_id='{self.agent_id}', model='{self.model}', "
            f"base_url='{self.base_url}')"
        )


def create_liara_agent(
    agent_id: str,
    model: str = "gpt-4",
    api_key: Optional[str] = None,
    **kwargs
) -> LiaraAgent:
    """
    Factory function to create a Liara agent.
    
    Args:
        agent_id: Unique identifier for the agent
        model: Model name (gpt-4, gpt-3.5-turbo, gemini-pro)
        api_key: Liara API key (optional, reads from env)
        **kwargs: Additional arguments for LiaraAgent
    
    Returns:
        Configured LiaraAgent instance
    
    Example:
        >>> agent = create_liara_agent("agent_1", model="gpt-4")
        >>> beliefs = await agent.get_beliefs("Is the sky blue?")
    """
    return LiaraAgent(
        model=model,
        api_key=api_key,
        agent_id=agent_id,
        **kwargs
    )


def get_liara_config() -> Dict[str, Any]:
    """
    Get Liara configuration.
    
    Returns:
        Dictionary with Liara settings
    """
    return LIARA_CONFIG.copy()


def validate_liara_setup() -> bool:
    """
    Validate that Liara is properly configured.
    
    Returns:
        True if API key is set, False otherwise
    """
    api_key = os.getenv("LIARA_API_KEY")
    if api_key is None:
        logger.error(
            "LIARA_API_KEY environment variable not set. "
            "Get your API key from https://console.liara.ir/"
        )
        return False
    
    logger.info("✅ Liara API key found")
    return True


# Example usage and testing
if __name__ == "__main__":
    import asyncio
    
    async def test_liara():
        """Test Liara integration"""
        print("Testing Liara Integration\n")
        
        # Check configuration
        if not validate_liara_setup():
            print("❌ Setup validation failed")
            print("\nTo use Liara:")
            print("1. Get API key from https://console.liara.ir/")
            print("2. Set environment variable: export LIARA_API_KEY='your_key'")
            return
        
        print("✅ Setup validated\n")
        
        # Create agent
        try:
            agent = create_liara_agent(
                agent_id="test_agent",
                model="gpt-4",
                temperature=0.7
            )
            print(f"✅ Created agent: {agent}\n")
            
            # Test API call
            print("Testing API call with prompt: 'What is 2+2?'")
            beliefs = await agent.get_beliefs("What is 2+2?")
            
            print(f"\n✅ Received {len(beliefs)} beliefs:")
            for belief in beliefs:
                print(f"  - {belief}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
    
    # Run test
    asyncio.run(test_liara())
