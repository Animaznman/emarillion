"""
LLM request/response models.
"""

from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    """Schema for sending a prompt to the local LLM."""

    prompt: str = Field(..., min_length=1, description="The prompt text")
    model: str = Field(default="default", description="Model name to use")
    max_tokens: int = Field(default=1024, ge=1, description="Max tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    response_format: Optional[str] = Field(
        default=None,
        description="Expected response format: text, json",
    )


class LLMResponse(BaseModel):
    """Schema for an LLM response."""

    text: str = Field(..., description="Generated text")
    model: str = Field(..., description="Model that generated the response")
    tokens_used: int = Field(default=0, description="Number of tokens used")
    latency_ms: int = Field(default=0, description="Response latency in ms")


class ModelInfo(BaseModel):
    """Information about an available LLM model."""

    id: str = Field(..., description="Model identifier")
    name: str = Field(..., description="Human-readable model name")
    type: str = Field(..., description="Model type: llm, embedding, etc.")
    status: str = Field(..., description="Available, loading, error")
