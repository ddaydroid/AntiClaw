"""Provider layer — LLM backends.

Import order = priority order for the router:
  1. LM Studio (local, primary)
  2. OpenAI   (fallback)
  3. Anthropic (fallback)
"""
