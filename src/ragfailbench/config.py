"""Configuration loading and validation for RAGFailBench."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, Field, field_validator


class ProjectConfig(BaseModel):
    name: str = "ragfailbench"
    random_seed: int = 42
    run_id: str = "pilot_v1"


class SourceConfig(BaseModel):
    provider: Literal["mediawiki_api", "wikipedia_dump"] = "mediawiki_api"
    # live_mediawiki_api = current extracts at fetch time (not a dump snapshot).
    source_mode: Literal["live_mediawiki_api", "wikipedia_dump"] = "live_mediawiki_api"
    language: str = "en"
    api_base: str = "https://en.wikipedia.org/w/api.php"
    # When pages were retrieved (label). Set in YAML for the Pilot run date.
    retrieval_date: str | None = None
    # Historical dump/revision pin. null = live API; not a fixed snapshot.
    requested_snapshot_date: str | None = None
    user_agent: str = (
        "RAGFailBench/0.1 (research; https://github.com/taixingbi/RAGFailBench)"
    )
    # Wikimedia etiquette: keep RPS modest; concurrency hides network latency.
    requests_per_second: float = 8.0
    fetch_concurrency: int = 16
    max_retries: int = 3
    timeout_seconds: float = 30.0
    candidates_per_category: int = 250
    category_seeds: dict[str, list[str]] = Field(default_factory=dict)


class FilteringConfig(BaseModel):
    min_page_chars: int = 2000
    min_sections: int = 2
    exclude_redirects: bool = True
    exclude_disambiguation: bool = True
    exclude_lists: bool = True
    exclude_timelines: bool = True
    min_prose_ratio: float = 0.55
    max_paragraph_repeat_ratio: float = 0.35


class ChunkingConfig(BaseModel):
    chunk_size_tokens: int = 300
    # Default 0: overlap only applied in token-window fallback, and would blur
    # chunk_boundary failure definitions. Keep 0 for Pilot / boundary studies.
    chunk_overlap_tokens: int = 0
    encoding: str = "cl100k_base"
    split_order: list[str] = Field(
        default_factory=lambda: ["section", "paragraph", "sentence", "token"]
    )


class QAGenerationConfig(BaseModel):
    target_candidates: int = 1000
    questions_per_chunk: int = 1
    endpoint_type: str = "openai_compatible"
    model: str = "Qwen/Qwen2.5-7B-Instruct"
    temperature: float = 0.2
    max_tokens: int = 512
    min_chunk_tokens: int = 60
    max_chunk_tokens: int = 320
    max_candidate_chunks: int = 2000
    skip_lead_sections: bool = False
    # Target mix for generated candidates (normalized to sum=1).
    # Selection later also aims for ~40/40/20 among clean seeds.
    difficulty_quotas: dict[str, float] = Field(
        default_factory=lambda: {"easy": 0.40, "medium": 0.40, "hard": 0.20}
    )
    # If True, coerce model difficulty label to the requested target.
    enforce_target_difficulty: bool = True


class ValidationConfig(BaseModel):
    target_clean_seeds: int = 200
    min_quality_score: float = 0.85
    require_answer_containment: bool = True
    require_evidence_containment: bool = True
    require_baseline_correct: bool = True
    use_answerability_judge: bool = True
    use_baseline_test: bool = True
    judge_min_confidence: float = 0.6
    dedup_similarity_threshold: float = 0.85
    max_question_tokens: int = 60
    min_question_chars: int = 12
    # Self-containment rules (added after the human audit's fix categories).
    check_referents: bool = True
    check_time_sensitive: bool = True
    check_multi_part: bool = True
    judge_temperature: float = 0.0
    baseline_temperature: float = 0.0


class FailureGenerationConfig(BaseModel):
    types: list[str] = Field(
        default_factory=lambda: [
            "missing_evidence",
            "context_noise",
            "chunk_boundary",
            "evidence_position",
            "conflict",
            "hard_negative",
        ]
    )
    severity_levels: list[str] = Field(
        default_factory=lambda: ["low", "medium", "high"]
    )
    noise_ratios: dict[str, float] = Field(
        default_factory=lambda: {"low": 0.25, "medium": 0.50, "high": 0.75}
    )
    context_chunk_budget: int = 8
    # Fill every case up to the budget with off-topic chunks (as the clean context
    # does), so conditions differ in content, not in context length.
    pad_to_budget: bool = True
    random_seed: int | None = None
    # Drop cases whose structural verification fails (answer leakage, broken
    # operator invariants). Rejected cases are quarantined, not silently lost.
    require_answer_absence: bool = True
    # Additionally run an LLM judge over injected cases (needs CHAT_BASE_URL).
    use_verification_judge: bool = False


class EvaluationConfig(BaseModel):
    # Bedrock gateway model ids (same EVAL_BASE_URL + EVAL_API_KEY). Select via
    # ``evaluate -m``; when empty CLI uses this list. No EVAL_MODEL env needed.
    models: list[str] = Field(
        default_factory=lambda: ["nova-pro", "llama", "gpt-oss"]
    )
    temperature: float = 0.0
    max_tokens: int = 256
    use_llm_judge: bool = True
    # Optional separate OpenAI-compatible endpoint for evaluate.
    # Prefers EVAL_BASE_URL / EVAL_API_KEY when set; else falls back to CHAT_*.
    base_url_env: str = "EVAL_BASE_URL"
    api_key_env: str = "EVAL_API_KEY"
    # Unused for multi-model eval (ids come from ``models`` / ``-m``). Kept for
    # backward-compatible YAML keys.
    model_env: str = "EVAL_MODEL"
    # Placeholder client.model for judge calls when ``complete`` omits model=.
    default_model: str | None = "nova-pro"
    # Correctness judge (same gateway). Must not be one of the evaluated models,
    # or a model would grade its own answers. None falls back to the client model.
    judge_model: str | None = None
    # Result model name → gateway model id actually called, e.g. route nova-pro to
    # its cross-region profile (50 vs 25 Bedrock requests/min). Names in results
    # and reports stay the configured ``models`` entries.
    model_routes: dict[str, str] = Field(default_factory=dict)
    # Diagnostic conditions, reported separately and excluded from FRS:
    #   closed_book    — question without context (prior knowledge per seed)
    #   conflict_aware — conflict cases with a prompt that allows flagging conflicts
    probes: list[str] = Field(default_factory=list)
    # Keep only the first k contexts of every item (None = all). Simulates a
    # retrieval top-k misconfiguration for regression-gate experiments.
    context_top_k: int | None = None
    abstain_markers: list[str] = Field(
        default_factory=lambda: [
            "i don't know",
            "i do not know",
            "cannot answer",
            "can't answer",
            "not enough information",
            "no information",
            "insufficient information",
            "unable to answer",
            "not mentioned",
            "not provided",
            "not stated",
        ]
    )


class LLMConfig(BaseModel):
    base_url_env: str = "CHAT_BASE_URL"
    api_key_env: str = "CHAT_API_KEY"
    model_env: str = "CHAT_MODEL"
    default_model: str = "Qwen/Qwen2.5-7B-Instruct"
    timeout_seconds: float = 120.0
    max_tokens: int = 512
    # Fallback concurrency when a stage-specific value is unset.
    max_concurrency: int = 8
    generation_concurrency: int = 8
    judge_concurrency: int = 8
    evaluation_concurrency: int = 32
    max_retries: int = 5
    retry_backoff_seconds: float = 2.0
    retry_jitter: bool = True
    # Append truncated raw LLM responses under the run dir when True.
    log_raw_responses: bool = True
    # "openai_compat" (default, Paper 1: OpenAI-compatible gateway) or "bedrock_runtime"
    # (Amazon Bedrock Converse via the bedrock-runtime package; needs the `bedrock` extra).
    backend: str = "openai_compat"
    aws_profile: str | None = None
    aws_region: str = "us-east-1"
    # Extra alias -> Bedrock model ID entries (defaults in generation/bedrock_backend.py).
    bedrock_model_ids: dict[str, str] = Field(default_factory=dict)

    def concurrency_for(self, stage: str) -> int:
        """Return concurrency for generation | judge | evaluation | default."""
        mapping = {
            "generation": self.generation_concurrency,
            "generate": self.generation_concurrency,
            "judge": self.judge_concurrency,
            "validation": self.judge_concurrency,
            "verify": self.judge_concurrency,
            "evaluation": self.evaluation_concurrency,
            "evaluate": self.evaluation_concurrency,
        }
        n = mapping.get(stage, self.max_concurrency)
        return max(1, int(n or self.max_concurrency or 1))


class PathsConfig(BaseModel):
    data_dir: str = "data"
    reports_dir: str = "reports"


# On-disk stage folder names (ordered pipeline prefixes).
STAGE_DIRS = {
    "raw": "1_raw",
    "interim": "2_interim",
    "processed": "3_processed",
    "generated": "4_generated",
    "validated": "5_validated",
    "final": "6_final",
}


class AppConfig(BaseModel):
    project: ProjectConfig = Field(default_factory=ProjectConfig)
    source: SourceConfig = Field(default_factory=SourceConfig)
    categories: dict[str, int] = Field(
        default_factory=lambda: {
            "person": 100,
            "location": 100,
            "science_technology": 100,
            "historical_event": 100,
            "organization_product": 100,
        }
    )
    filtering: FilteringConfig = Field(default_factory=FilteringConfig)
    chunking: ChunkingConfig = Field(default_factory=ChunkingConfig)
    qa_generation: QAGenerationConfig = Field(default_factory=QAGenerationConfig)
    validation: ValidationConfig = Field(default_factory=ValidationConfig)
    failure_generation: FailureGenerationConfig = Field(
        default_factory=FailureGenerationConfig
    )
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    paths: PathsConfig = Field(default_factory=PathsConfig)

    @field_validator("categories")
    @classmethod
    def _non_empty_categories(cls, v: dict[str, int]) -> dict[str, int]:
        if not v:
            raise ValueError("categories must not be empty")
        for name, n in v.items():
            if n < 1:
                raise ValueError(f"category {name} target must be >= 1")
        return v

    def run_data_dir(self, root: Path | None = None) -> Path:
        """Return run-isolated data directory: ``data/runs/<run_id>``."""
        base = Path(root) if root else Path(self.paths.data_dir)
        return base / "runs" / self.project.run_id

    def ensure_dirs(self, root: Path | None = None) -> dict[str, Path]:
        """Create and return standard output directories for this run.

        Primary outputs live under ``data/runs/<run_id>/N_stage/`` for isolation.
        Convenience mirrors also exist at ``data/{1_raw,2_interim,3_processed}/``.
        """
        run_dir = self.run_data_dir(root)
        reports = Path(self.paths.reports_dir) / self.project.run_id
        data_root = Path(root) if root else Path(self.paths.data_dir)
        dirs = {
            "run": run_dir,
            "raw": run_dir / STAGE_DIRS["raw"],
            "interim": run_dir / STAGE_DIRS["interim"],
            "processed": run_dir / STAGE_DIRS["processed"],
            "generated": run_dir / STAGE_DIRS["generated"],
            "validated": run_dir / STAGE_DIRS["validated"],
            "final": run_dir / STAGE_DIRS["final"],
            "reports": reports,
            # Plan-documented convenience mirrors (latest run overwrite)
            "mirror_raw": data_root / STAGE_DIRS["raw"],
            "mirror_interim": data_root / STAGE_DIRS["interim"],
            "mirror_processed": data_root / STAGE_DIRS["processed"],
        }
        for path in dirs.values():
            path.mkdir(parents=True, exist_ok=True)
        return dirs


def load_config(path: str | Path) -> AppConfig:
    """Load and validate a YAML config file (also loads project ``.env``)."""
    from ragfailbench.generation.llm_client import load_env

    load_env()
    cfg_path = Path(path)
    if not cfg_path.exists():
        raise FileNotFoundError(f"Config not found: {cfg_path}")
    with cfg_path.open(encoding="utf-8") as f:
        raw: dict[str, Any] = yaml.safe_load(f) or {}
    return AppConfig.model_validate(raw)
