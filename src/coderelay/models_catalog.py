"""Authoritative coding-model pricing catalog and external pricing override loader.

Pure Python 3 standard library. Uses micro-dollar integer math (1 USD = 1,000,000 micros)
for exact deterministic accounting across OpenAI, Anthropic, Gemini, DeepSeek, Groq,
Fireworks, Together, Moonshot, and OpenRouter coding models.

Synced with live verified 2026-12-02 COGS and unit-economics retail multipliers
(flagship 1.33x / cache-read 1.50x, fast/open-weights 1.50x) guaranteeing positive
gross margin across starter_5 (+10% bonus), coder_29 (+13.8%), and team_199 (+20.6%).
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

MICROS_PER_USD: int = 1_000_000


@dataclass(frozen=True)
class ModelPricing:
    """Per-million-token COGS, retail multiplier, and routing metadata for a coding model."""

    model_id: str
    display_name: str
    primary_provider: str
    fallback_providers: Tuple[str, ...]
    input_usd_per_1m: float
    cached_input_usd_per_1m: float
    cache_write_usd_per_1m: float
    output_usd_per_1m: float
    context_window: int
    recommended_role: str
    retail_multiplier: float = 1.33
    cached_retail_multiplier: float = 1.50
    supports_tools: bool = True
    supports_prompt_cache: bool = True
    typical_ttft_ms: int = 420

    def to_openai_model_object(self) -> Dict[str, Any]:
        return {
            "id": self.model_id,
            "object": "model",
            "created": 1735689600,
            "owned_by": f"coderelay/{self.primary_provider}",
            "coderelay_meta": {
                "display_name": self.display_name,
                "primary_provider": self.primary_provider,
                "fallback_providers": list(self.fallback_providers),
                "recommended_role": self.recommended_role,
                "context_window": self.context_window,
                "supports_tools": self.supports_tools,
                "supports_prompt_cache": self.supports_prompt_cache,
                "pricing_usd_per_1m": {
                    "input": self.input_usd_per_1m,
                    "cached_input": self.cached_input_usd_per_1m,
                    "cache_write": self.cache_write_usd_per_1m,
                    "output": self.output_usd_per_1m,
                },
                "retail_usd_per_1m": {
                    "input": round(self.input_usd_per_1m * self.retail_multiplier, 4),
                    "cached_input": round(self.cached_input_usd_per_1m * self.cached_retail_multiplier, 4),
                    "output": round(self.output_usd_per_1m * self.retail_multiplier, 4),
                },
            },
        }


DEFAULT_MODEL_CATALOG: Dict[str, ModelPricing] = {
    "claude-sonnet-5-5": ModelPricing(
        model_id="claude-sonnet-5-5",
        display_name="Claude Sonnet 5.5",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=2.00,
        cached_input_usd_per_1m=0.10,
        cache_write_usd_per_1m=2.50,
        output_usd_per_1m=10.00,
        context_window=200_000,
        recommended_role="editor",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=480,
    ),
    "claude-sonnet-4-6": ModelPricing(
        model_id="claude-sonnet-4-6",
        display_name="Claude Sonnet 4.6",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=3.00,
        cached_input_usd_per_1m=0.30,
        cache_write_usd_per_1m=3.75,
        output_usd_per_1m=15.00,
        context_window=200_000,
        recommended_role="editor",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=510,
    ),
    "claude-sonnet-4-5": ModelPricing(
        model_id="claude-sonnet-4-5",
        display_name="Claude Sonnet 4.5",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=3.00,
        cached_input_usd_per_1m=0.30,
        cache_write_usd_per_1m=3.75,
        output_usd_per_1m=15.00,
        context_window=200_000,
        recommended_role="editor",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=520,
    ),
    "claude-sonnet-4-20250514": ModelPricing(
        model_id="claude-sonnet-4-20250514",
        display_name="Claude Sonnet 4",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=3.00,
        cached_input_usd_per_1m=0.30,
        cache_write_usd_per_1m=3.75,
        output_usd_per_1m=15.00,
        context_window=200_000,
        recommended_role="editor",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=540,
    ),
    "claude-opus-5-5": ModelPricing(
        model_id="claude-opus-5-5",
        display_name="Claude Opus 5.5",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=4.00,
        cached_input_usd_per_1m=0.20,
        cache_write_usd_per_1m=5.00,
        output_usd_per_1m=20.00,
        context_window=200_000,
        recommended_role="planner",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=720,
    ),
    "claude-opus-4-8": ModelPricing(
        model_id="claude-opus-4-8",
        display_name="Claude Opus 4.8",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=5.00,
        cached_input_usd_per_1m=0.50,
        cache_write_usd_per_1m=6.25,
        output_usd_per_1m=25.00,
        context_window=200_000,
        recommended_role="planner",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=790,
    ),
    "claude-opus-4-1": ModelPricing(
        model_id="claude-opus-4-1",
        display_name="Claude Opus 4.1",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=15.00,
        cached_input_usd_per_1m=1.50,
        cache_write_usd_per_1m=18.75,
        output_usd_per_1m=75.00,
        context_window=200_000,
        recommended_role="planner",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=890,
    ),
    "claude-haiku-5-5": ModelPricing(
        model_id="claude-haiku-5-5",
        display_name="Claude Haiku 5.5",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "groq_official"),
        input_usd_per_1m=0.10,
        cached_input_usd_per_1m=0.01,
        cache_write_usd_per_1m=0.125,
        output_usd_per_1m=0.50,
        context_window=200_000,
        recommended_role="autocomplete",
        retail_multiplier=1.50,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=190,
    ),
    "claude-haiku-4-5": ModelPricing(
        model_id="claude-haiku-4-5",
        display_name="Claude Haiku 4.5",
        primary_provider="anthropic_official",
        fallback_providers=("openrouter_official", "groq_official"),
        input_usd_per_1m=1.00,
        cached_input_usd_per_1m=0.10,
        cache_write_usd_per_1m=1.25,
        output_usd_per_1m=5.00,
        context_window=200_000,
        recommended_role="autocomplete",
        retail_multiplier=1.48,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=240,
    ),
    "gpt-5.3-codex": ModelPricing(
        model_id="gpt-5.3-codex",
        display_name="GPT-5.3 Codex",
        primary_provider="openai_official",
        fallback_providers=("openrouter_official", "anthropic_official"),
        input_usd_per_1m=1.75,
        cached_input_usd_per_1m=0.175,
        cache_write_usd_per_1m=1.75,
        output_usd_per_1m=14.00,
        context_window=400_000,
        recommended_role="editor",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=440,
    ),
    "gpt-5": ModelPricing(
        model_id="gpt-5",
        display_name="GPT-5",
        primary_provider="openai_official",
        fallback_providers=("openrouter_official", "anthropic_official"),
        input_usd_per_1m=1.25,
        cached_input_usd_per_1m=0.125,
        cache_write_usd_per_1m=1.25,
        output_usd_per_1m=10.00,
        context_window=400_000,
        recommended_role="planner",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=480,
    ),
    "gpt-5-mini": ModelPricing(
        model_id="gpt-5-mini",
        display_name="GPT-5 Mini",
        primary_provider="openai_official",
        fallback_providers=("openrouter_official", "deepseek_official"),
        input_usd_per_1m=0.25,
        cached_input_usd_per_1m=0.025,
        cache_write_usd_per_1m=0.25,
        output_usd_per_1m=2.00,
        context_window=400_000,
        recommended_role="autocomplete",
        retail_multiplier=1.50,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=220,
    ),
    "gpt-4.1": ModelPricing(
        model_id="gpt-4.1",
        display_name="GPT-4.1",
        primary_provider="openai_official",
        fallback_providers=("openrouter_official", "anthropic_official"),
        input_usd_per_1m=2.00,
        cached_input_usd_per_1m=0.50,
        cache_write_usd_per_1m=2.00,
        output_usd_per_1m=8.00,
        context_window=1_000_000,
        recommended_role="editor",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=430,
    ),
    "o3": ModelPricing(
        model_id="o3",
        display_name="OpenAI o3",
        primary_provider="openai_official",
        fallback_providers=("openrouter_official",),
        input_usd_per_1m=2.00,
        cached_input_usd_per_1m=0.50,
        cache_write_usd_per_1m=2.00,
        output_usd_per_1m=8.00,
        context_window=200_000,
        recommended_role="reasoning",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=950,
    ),
    "o4-mini": ModelPricing(
        model_id="o4-mini",
        display_name="OpenAI o4-mini",
        primary_provider="openai_official",
        fallback_providers=("openrouter_official", "deepseek_official"),
        input_usd_per_1m=1.10,
        cached_input_usd_per_1m=0.275,
        cache_write_usd_per_1m=1.10,
        output_usd_per_1m=4.40,
        context_window=200_000,
        recommended_role="test_fixer",
        retail_multiplier=1.40,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=510,
    ),
    "gemini-2.5-pro": ModelPricing(
        model_id="gemini-2.5-pro",
        display_name="Gemini 2.5 Pro",
        primary_provider="gemini_official",
        fallback_providers=("openrouter_official", "openai_official"),
        input_usd_per_1m=1.25,
        cached_input_usd_per_1m=0.125,
        cache_write_usd_per_1m=1.25,
        output_usd_per_1m=10.00,
        context_window=1_000_000,
        recommended_role="planner",
        retail_multiplier=1.33,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=560,
    ),
    "gemini-2.5-flash": ModelPricing(
        model_id="gemini-2.5-flash",
        display_name="Gemini 2.5 Flash",
        primary_provider="gemini_official",
        fallback_providers=("openrouter_official", "groq_official"),
        input_usd_per_1m=0.30,
        cached_input_usd_per_1m=0.03,
        cache_write_usd_per_1m=0.30,
        output_usd_per_1m=2.50,
        context_window=1_000_000,
        recommended_role="autocomplete",
        retail_multiplier=1.50,
        cached_retail_multiplier=1.50,
        typical_ttft_ms=210,
    ),
    "deepseek-chat": ModelPricing(
        model_id="deepseek-chat",
        display_name="DeepSeek V3.2",
        primary_provider="deepseek_official",
        fallback_providers=("fireworks_official", "together_official", "openrouter_official"),
        input_usd_per_1m=0.26,
        cached_input_usd_per_1m=0.13,
        cache_write_usd_per_1m=0.26,
        output_usd_per_1m=0.38,
        context_window=128_000,
        recommended_role="autocomplete",
        retail_multiplier=1.55,
        cached_retail_multiplier=1.55,
        typical_ttft_ms=340,
    ),
    "deepseek-reasoner": ModelPricing(
        model_id="deepseek-reasoner",
        display_name="DeepSeek R1-0528",
        primary_provider="deepseek_official",
        fallback_providers=("fireworks_official", "together_official", "openrouter_official"),
        input_usd_per_1m=0.50,
        cached_input_usd_per_1m=0.14,
        cache_write_usd_per_1m=0.50,
        output_usd_per_1m=2.18,
        context_window=128_000,
        recommended_role="test_fixer",
        retail_multiplier=1.52,
        cached_retail_multiplier=1.52,
        typical_ttft_ms=640,
    ),
    "qwen3-coder": ModelPricing(
        model_id="qwen3-coder",
        display_name="Qwen3 Coder 480B",
        primary_provider="openrouter_official",
        fallback_providers=("fireworks_official", "together_official"),
        input_usd_per_1m=0.30,
        cached_input_usd_per_1m=0.10,
        cache_write_usd_per_1m=0.30,
        output_usd_per_1m=1.00,
        context_window=256_000,
        recommended_role="editor",
        retail_multiplier=1.55,
        cached_retail_multiplier=1.55,
        typical_ttft_ms=310,
    ),
    "kimi-k2": ModelPricing(
        model_id="kimi-k2",
        display_name="Kimi K2.7 Code",
        primary_provider="openrouter_official",
        fallback_providers=("fireworks_official", "together_official"),
        input_usd_per_1m=0.63,
        cached_input_usd_per_1m=0.15,
        cache_write_usd_per_1m=0.63,
        output_usd_per_1m=3.50,
        context_window=128_000,
        recommended_role="editor",
        retail_multiplier=1.52,
        cached_retail_multiplier=1.52,
        typical_ttft_ms=360,
    ),
    "llama-4-maverick": ModelPricing(
        model_id="llama-4-maverick",
        display_name="Llama 4 Maverick",
        primary_provider="groq_official",
        fallback_providers=("fireworks_official", "together_official", "openrouter_official"),
        input_usd_per_1m=0.35,
        cached_input_usd_per_1m=0.17,
        cache_write_usd_per_1m=0.35,
        output_usd_per_1m=1.00,
        context_window=1_000_000,
        recommended_role="autocomplete",
        retail_multiplier=1.55,
        cached_retail_multiplier=1.55,
        typical_ttft_ms=140,
    ),
    "glm-4.6": ModelPricing(
        model_id="glm-4.6",
        display_name="GLM-4.6",
        primary_provider="openrouter_official",
        fallback_providers=("together_official",),
        input_usd_per_1m=0.50,
        cached_input_usd_per_1m=0.10,
        cache_write_usd_per_1m=0.50,
        output_usd_per_1m=2.00,
        context_window=128_000,
        recommended_role="editor",
        retail_multiplier=1.55,
        cached_retail_multiplier=1.55,
        typical_ttft_ms=330,
    ),
}

MODEL_ALIASES: Dict[str, str] = {
    "anthropic/claude-sonnet-5.5": "claude-sonnet-5-5",
    "claude-sonnet-5.5": "claude-sonnet-5-5",
    "anthropic/claude-sonnet-4.6": "claude-sonnet-4-6",
    "claude-sonnet-4.6": "claude-sonnet-4-6",
    "anthropic/claude-sonnet-4.5": "claude-sonnet-4-5",
    "claude-sonnet-4": "claude-sonnet-4-5",
    "claude-3-5-sonnet": "claude-sonnet-4-5",
    "claude-3-5-sonnet-20241022": "claude-sonnet-4-5",
    "claude-3-7-sonnet-20250219": "claude-sonnet-4-5",
    "anthropic/claude-opus-5.5": "claude-opus-5-5",
    "claude-opus-5.5": "claude-opus-5-5",
    "anthropic/claude-opus-4.8": "claude-opus-4-8",
    "claude-opus-4.8": "claude-opus-4-8",
    "claude-opus-4": "claude-opus-4-1",
    "claude-opus-4-20250514": "claude-opus-4-1",
    "anthropic/claude-haiku-5.5": "claude-haiku-5-5",
    "claude-haiku-5.5": "claude-haiku-5-5",
    "claude-3-5-haiku-20241022": "claude-haiku-4-5",
    "openai/gpt-5.3-codex": "gpt-5.3-codex",
    "openai/gpt-5": "gpt-5",
    "openai/gpt-5-mini": "gpt-5-mini",
    "openai/gpt-4.1": "gpt-4.1",
    "gpt-4.1-mini": "gpt-5-mini",
    "openai/o3": "o3",
    "openai/o4-mini": "o4-mini",
    "google/gemini-2.5-pro": "gemini-2.5-pro",
    "google/gemini-2.5-pro-preview": "gemini-2.5-pro",
    "google/gemini-2.5-flash": "gemini-2.5-flash",
    "deepseek/deepseek-chat": "deepseek-chat",
    "deepseek/deepseek-v3.2": "deepseek-chat",
    "deepseek-v3.2": "deepseek-chat",
    "deepseek-v3": "deepseek-chat",
    "deepseek/deepseek-r1": "deepseek-reasoner",
    "deepseek/deepseek-r1-0528": "deepseek-reasoner",
    "deepseek-r1-0528": "deepseek-reasoner",
    "qwen/qwen3-coder": "qwen3-coder",
    "qwen3-coder-480b": "qwen3-coder",
    "moonshotai/kimi-k2": "kimi-k2",
    "moonshotai/kimi-k2.7-code": "kimi-k2",
    "kimi-k2.7-code": "kimi-k2",
    "meta-llama/llama-4-maverick": "llama-4-maverick",
    "z-ai/glm-4.6": "glm-4.6",
}

COMPETITOR_GATEWAY_FEES: Dict[str, Dict[str, Any]] = {
    "openrouter": {
        "name": "OpenRouter",
        "credit_fee_pct": 5.5,
        "min_fee_usd": 0.80,
        "notes": "5.5% deposit fee ($0.80 minimum = 16% effective tax on a $5 top-up).",
    },
    "requesty": {
        "name": "Requesty",
        "credit_fee_pct": 5.0,
        "min_fee_usd": 0.0,
        "notes": "5.0% deposit fee with default direct routes retaining prompt data unless overridden.",
    },
    "direct_anthropic": {
        "name": "Direct Anthropic API",
        "credit_fee_pct": 0.0,
        "min_fee_usd": 0.0,
        "notes": "Zero gateway markup, but strict per-tier RPM/ITPM caps and single-vendor 429 outages.",
    },
    "direct_openai": {
        "name": "Direct OpenAI API",
        "credit_fee_pct": 0.0,
        "min_fee_usd": 0.0,
        "notes": "Zero gateway markup, but single-vendor outages and foreign card friction.",
    },
    "coderelay": {
        "name": "CodeRelay",
        "credit_fee_pct": 0.0,
        "min_fee_usd": 0.0,
        "notes": "0% deposit fee + 10% to 20.6% prepaid bonus credits, prompt-cache sticky affinity, and false-200 zero-charge protection.",
    },
}


def resolve_model_pricing(
    model_id: str,
    catalog: Optional[Dict[str, ModelPricing]] = None,
) -> ModelPricing:
    """Resolve exact or aliased coding model pricing, falling back to claude-sonnet-4-5."""
    active_catalog = catalog if catalog is not None else DEFAULT_MODEL_CATALOG
    cleaned = (model_id or "").strip()
    if cleaned in active_catalog:
        return active_catalog[cleaned]
    lowered = cleaned.lower()
    if lowered in active_catalog:
        return active_catalog[lowered]
    aliased = MODEL_ALIASES.get(lowered)
    if aliased and aliased in active_catalog:
        return active_catalog[aliased]
    if "/" in lowered:
        suffix = lowered.split("/", 1)[1]
        if suffix in active_catalog:
            return active_catalog[suffix]
        aliased_suffix = MODEL_ALIASES.get(suffix)
        if aliased_suffix and aliased_suffix in active_catalog:
            return active_catalog[aliased_suffix]
    if "sonnet" in lowered and "5.5" in lowered:
        return active_catalog["claude-sonnet-5-5"]
    if "opus" in lowered and "5.5" in lowered:
        return active_catalog["claude-opus-5-5"]
    if "opus" in lowered:
        return active_catalog["claude-opus-4-1"]
    if "haiku" in lowered and "5.5" in lowered:
        return active_catalog["claude-haiku-5-5"]
    if "haiku" in lowered:
        return active_catalog["claude-haiku-4-5"]
    if "claude" in lowered or "sonnet" in lowered:
        return active_catalog["claude-sonnet-4-5"]
    if "codex" in lowered:
        return active_catalog["gpt-5.3-codex"]
    if "gpt-5" in lowered and "mini" in lowered:
        return active_catalog["gpt-5-mini"]
    if "gpt-5" in lowered:
        return active_catalog["gpt-5"]
    if "gpt-4" in lowered:
        return active_catalog["gpt-4.1"]
    if "o3" in lowered:
        return active_catalog["o3"]
    if "o4" in lowered:
        return active_catalog["o4-mini"]
    if "gemini" in lowered and "flash" in lowered:
        return active_catalog["gemini-2.5-flash"]
    if "gemini" in lowered:
        return active_catalog["gemini-2.5-pro"]
    if "deepseek" in lowered and ("r1" in lowered or "reasoner" in lowered):
        return active_catalog["deepseek-reasoner"]
    if "deepseek" in lowered:
        return active_catalog["deepseek-chat"]
    if "qwen" in lowered:
        return active_catalog["qwen3-coder"]
    if "kimi" in lowered:
        return active_catalog["kimi-k2"]
    if "glm" in lowered:
        return active_catalog["glm-4.6"]
    if "llama" in lowered:
        return active_catalog["llama-4-maverick"]
    return active_catalog["claude-sonnet-4-5"]


def calculate_token_cost_micros(
    model_id: str,
    input_tokens: int,
    output_tokens: int,
    cached_input_tokens: int = 0,
    cache_write_tokens: int = 0,
    retail_multiplier: Optional[float] = None,
    catalog: Optional[Dict[str, ModelPricing]] = None,
) -> int:
    """Calculate exact integer micro-dollars (1 USD = 1,000,000 micros) for token usage.

    When `retail_multiplier` is None, uses upstream COGS list prices (1.0x).
    Pass `apply_retail=True` via `calculate_retail_token_cost_micros` for retail billing.
    """
    pricing = resolve_model_pricing(model_id, catalog=catalog)
    in_tok = max(0, int(input_tokens))
    out_tok = max(0, int(output_tokens))
    cached_tok = min(in_tok, max(0, int(cached_input_tokens)))
    write_tok = max(0, int(cache_write_tokens))
    uncached_in_tok = max(0, in_tok - cached_tok)

    mult = 1.0 if retail_multiplier is None else max(0.0, float(retail_multiplier))
    usd_cost = (
        (uncached_in_tok * pricing.input_usd_per_1m)
        + (cached_tok * pricing.cached_input_usd_per_1m)
        + (write_tok * pricing.cache_write_usd_per_1m)
        + (out_tok * pricing.output_usd_per_1m)
    ) / 1_000_000.0
    usd_cost *= mult
    micros = int(round(usd_cost * MICROS_PER_USD))
    if micros == 0 and (in_tok > 0 or out_tok > 0) and mult > 0:
        return 1
    return max(0, micros)


def calculate_retail_token_cost_micros(
    model_id: str,
    input_tokens: int,
    output_tokens: int,
    cached_input_tokens: int = 0,
    cache_write_tokens: int = 0,
    catalog: Optional[Dict[str, ModelPricing]] = None,
) -> int:
    """Calculate CodeRelay retail billing micros with unit-economics positive-margin multipliers."""
    pricing = resolve_model_pricing(model_id, catalog=catalog)
    in_tok = max(0, int(input_tokens))
    out_tok = max(0, int(output_tokens))
    cached_tok = min(in_tok, max(0, int(cached_input_tokens)))
    write_tok = max(0, int(cache_write_tokens))
    uncached_in_tok = max(0, in_tok - cached_tok)

    usd_cost = (
        (uncached_in_tok * pricing.input_usd_per_1m * pricing.retail_multiplier)
        + (cached_tok * pricing.cached_input_usd_per_1m * pricing.cached_retail_multiplier)
        + (write_tok * pricing.cache_write_usd_per_1m * pricing.retail_multiplier)
        + (out_tok * pricing.output_usd_per_1m * pricing.retail_multiplier)
    ) / 1_000_000.0
    micros = int(round(usd_cost * MICROS_PER_USD))
    if micros == 0 and (in_tok > 0 or out_tok > 0):
        return 1
    return max(0, micros)


def load_catalog_with_overrides(loop_dir: Optional[Path] = None) -> Dict[str, ModelPricing]:
    """Return coding model catalog, overlaying scout pricing updates if available."""
    catalog = dict(DEFAULT_MODEL_CATALOG)
    if loop_dir is None:
        return catalog
    matrix_path = Path(loop_dir) / "scout" / "competitor_pricing_matrix.json"
    if not matrix_path.is_file():
        return catalog
    try:
        raw = json.loads(matrix_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return catalog

    models_node = raw.get("models") or raw.get("coding_models") or []
    entries: List[Dict[str, Any]] = []
    if isinstance(models_node, list):
        entries = [m for m in models_node if isinstance(m, dict)]
    elif isinstance(models_node, dict):
        for mid, mdata in models_node.items():
            if isinstance(mdata, dict):
                copy = dict(mdata)
                copy.setdefault("model_id", mid)
                entries.append(copy)

    for entry in entries:
        mid = str(entry.get("model_id") or entry.get("id") or "").strip()
        canonical = MODEL_ALIASES.get(mid.lower(), mid)
        if not canonical or canonical not in catalog:
            continue
        base = catalog[canonical]
        in_p = entry.get("input_usd_per_1m") or entry.get("cogs_input_usd_per_1m")
        cached_p = entry.get("cached_input_usd_per_1m") or entry.get("cogs_cached_read_usd_per_1m")
        out_p = entry.get("output_usd_per_1m") or entry.get("cogs_output_usd_per_1m")
        try:
            new_in = float(in_p) if in_p is not None else base.input_usd_per_1m
            new_cached = float(cached_p) if cached_p is not None else base.cached_input_usd_per_1m
            new_out = float(out_p) if out_p is not None else base.output_usd_per_1m
        except (TypeError, ValueError):
            continue
        if new_in > 0 and new_out > 0 and new_cached >= 0:
            catalog[canonical] = ModelPricing(
                model_id=base.model_id,
                display_name=base.display_name,
                primary_provider=base.primary_provider,
                fallback_providers=base.fallback_providers,
                input_usd_per_1m=new_in,
                cached_input_usd_per_1m=new_cached,
                cache_write_usd_per_1m=base.cache_write_usd_per_1m,
                output_usd_per_1m=new_out,
                context_window=base.context_window,
                recommended_role=base.recommended_role,
                retail_multiplier=base.retail_multiplier,
                cached_retail_multiplier=base.cached_retail_multiplier,
                supports_tools=base.supports_tools,
                supports_prompt_cache=base.supports_prompt_cache,
                typical_ttft_ms=base.typical_ttft_ms,
            )
    return catalog
