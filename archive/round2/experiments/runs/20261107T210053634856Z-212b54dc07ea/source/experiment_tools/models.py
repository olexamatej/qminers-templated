"""Parse experiment files at the CLI/storage boundary."""

from datetime import datetime, timezone
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, JsonValue, model_validator

Identifier = Annotated[str, Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,100}$')]
Digest = Annotated[str, Field(pattern=r'^[0-9a-f]{64}$')]
Text = Annotated[str, Field(min_length=1)]
Label = Annotated[str, Field(pattern=r'\S')]


def timestamp():
    return datetime.now(timezone.utc).isoformat()


class Record(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True, strict=True)


class Attribution(Record):
    """Who did an attempt and with which AI assistance; recorded on every run, note and report.

    Use the exact model ID (e.g. `claude-opus-5-5`, `gpt-5.5-codex`) and the effort setting the
    session actually ran with (e.g. `low`/`medium`/`high`/`xhigh`/`max`). A human working without
    an AI assistant records `none` for both.
    """
    member: Label
    model: Label
    reasoning_effort: Label


class BackfilledAttribution(Attribution):
    """Retroactive attribution for work recorded before runs captured it (experiments/attribution.json)."""
    confidence: Literal['evidence', 'guess']
    source: Text


class Segment(Record):
    name: Literal['train', 'validation', 'check', 'test']
    start_us: int = Field(ge=0)
    end_us: int = Field(gt=0)
    initial_exposure: Literal['explored', 'uninspected']

    @model_validator(mode='after')
    def ordered(self):
        if self.start_us >= self.end_us:
            raise ValueError('segment end must be after its start')
        if self.name == 'test' and self.initial_exposure != 'uninspected':
            raise ValueError('already explored data must use check, not test')
        return self


class Dataset(Record):
    created_utc: Text = Field(default_factory=timestamp)
    id: Digest
    name: Text
    provenance: Text
    original_path: Text
    original_sha256: Digest
    rows: int = Field(gt=0)
    first_us: int = Field(ge=0)
    last_us: int = Field(ge=0)
    segments: list[Segment]

    @model_validator(mode='after')
    def one_partition(self):
        names = [s.name for s in self.segments]
        if names not in (['train', 'validation', 'check'], ['train', 'validation', 'test']):
            raise ValueError('segments must be train, validation, then check or test')
        cursor = self.first_us
        for s in self.segments:
            if s.start_us != cursor:
                raise ValueError('segments must cover the tape without gaps or overlaps')
            cursor = s.end_us
        if cursor != self.last_us + 1:
            raise ValueError('partition must include the last event exactly once')
        return self


class Hypothesis(Record):
    created_utc: Text = Field(default_factory=timestamp)
    id: Identifier
    revision: int = Field(ge=1)
    claim: Text
    rationale: Text
    success_criterion: Text
    parent: str | None = None
    change_reason: str | None = None
    based_on_runs: list[Identifier] = Field(default_factory=list)

    @property
    def reference(self):
        return f'{self.id}-r{self.revision}'

    @model_validator(mode='after')
    def revision_history(self):
        expected = f'{self.id}-r{self.revision - 1}' if self.revision > 1 else None
        if self.parent != expected:
            raise ValueError(f'parent must be {expected!r}')
        if self.revision > 1 and not (self.change_reason and self.change_reason.strip()):
            raise ValueError('a revision needs a reason for the change')
        return self


class CandidateSpec(Record):
    candidate: Identifier
    hypothesis_revision: Text
    dataset: Digest
    strategy: Text
    params: dict[str, JsonValue] = Field(default_factory=dict)
    seed: int = Field(default=0, ge=0)
    artifacts: list[str] = Field(default_factory=list)


class Candidate(CandidateSpec):
    created_utc: Text = Field(default_factory=timestamp)
    source_sha256: dict[str, Digest]
