
from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


SCHEMA_VERSION = "1.0.0"


class SchemaModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
        validate_assignment=True,
    )


# ==========================================
# ENUMS
# ==========================================


class DatasetType(str, Enum):
    OPENSLR = "openslr"
    HUGGINGFACE = "huggingface"
    TABULAR = "tabular"
    FOLDER = "folder"
    CUSTOM = "custom"


class DatasetSplit(str, Enum):
    UNASSIGNED = "unassigned"
    TRAIN = "train"
    DEV = "dev"
    TEST = "test"
    PUBLIC_BENCHMARK = "public_benchmark"
    GOLDEN = "golden"


class QualityStatus(str, Enum):
    PENDING = "pending"
    VALID = "valid"
    REJECTED = "rejected"
    REVIEW_REQUIRED = "review_required"


# ==========================================
# DATASET CONFIGURATION
# ==========================================


class DatasetConfig(SchemaModel):
    dataset_id: str = Field(
        pattern=r"^[a-z0-9][a-z0-9_-]*$"
    )

    name: str = Field(min_length=1)
    version: str = "1.0.0"

    dataset_type: DatasetType

    source_path: Path | None = None
    source_url: str | None = None
    source_revision: str | None = None

    language: str | None = None
    license: str | None = None

    license_reviewed: bool = False
    description: str | None = None

    enabled: bool = True

    @model_validator(mode="after")
    def validate_source(self):
        if self.source_path is None and not self.source_url:
            raise ValueError(
                "A source_path or source_url is required."
            )
        return self


# ==========================================
# AUDIO METADATA
# ==========================================


class AudioMetadata(SchemaModel):
    duration_seconds: float = Field(gt=0)
    sample_rate: int = Field(gt=0)
    channels: int = Field(gt=0)

    format: str | None = None
    subtype: str | None = None
    bit_depth: int | None = Field(default=None, gt=0)

    file_size_bytes: int | None = Field(
        default=None,
        ge=0,
    )

    sha256: str | None = Field(
        default=None,
        pattern=r"^[a-f0-9]{64}$",
    )

    peak_amplitude: float | None = Field(
        default=None,
        ge=0,
    )

    rms_amplitude: float | None = Field(
        default=None,
        ge=0,
    )

    clipping_ratio: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )

    silence_ratio: float | None = Field(
        default=None,
        ge=0,
        le=1,
    )


# ==========================================
# SOURCE SEGMENT
# ==========================================


class AudioSegment(SchemaModel):
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)

    @model_validator(mode="after")
    def validate_timestamps(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "End time must be greater than start time."
            )
        return self

    @property
    def duration_seconds(self) -> float:
        return self.end_seconds - self.start_seconds


# ==========================================
# UNIVERSAL AUDIO SAMPLE
# ==========================================


class AudioSample(SchemaModel):
    schema_version: Literal["1.0.0"] = SCHEMA_VERSION

    id: str = Field(min_length=1)

    dataset_id: str
    dataset_version: str = "1.0.0"

    source_recording_id: str

    # Paths relative to the dataset source directory
    source_audio: str
    source_transcript: str | None = None
    source_line_number: int | None = Field(
        default=None,
        ge=1,
    )

    # Populated after audio preprocessing
    audio_path: str | None = None

    source_metadata: AudioMetadata | None = None
    processed_metadata: AudioMetadata | None = None

    segment: AudioSegment | None = None

    # Transcript information
    text_raw: str | None = None
    text_normalized: str | None = None

    # Speaker and language metadata
    speaker_id: str | None = None
    language: str | None = None
    dialect: str | None = None
    region: str | None = None

    speech_type: str | None = None
    environment: str | None = None
    code_switching: bool | None = None

    # Dataset management
    split: DatasetSplit = DatasetSplit.UNASSIGNED

    quality_status: QualityStatus = QualityStatus.PENDING

    quality_flags: list[str] = Field(
        default_factory=list
    )

    transcript_verified: bool = False
    consent_obtained: bool | None = None

    @property
    def has_transcript(self) -> bool:
        return bool(
            self.text_raw and self.text_raw.strip()
        )

    @property
    def duration_seconds(self) -> float | None:
        if self.processed_metadata is not None:
            return self.processed_metadata.duration_seconds

        if self.segment is not None:
            return self.segment.duration_seconds

        if self.source_metadata is not None:
            return self.source_metadata.duration_seconds

        return None


# ==========================================
# DATASET PROFILE
# ==========================================


class DatasetProfile(SchemaModel):
    dataset_id: str
    dataset_version: str = "1.0.0"

    total_audio_files: int = Field(default=0, ge=0)
    readable_audio_files: int = Field(default=0, ge=0)
    corrupted_audio_files: int = Field(default=0, ge=0)

    total_samples: int = Field(default=0, ge=0)
    labelled_samples: int = Field(default=0, ge=0)
    unlabelled_samples: int = Field(default=0, ge=0)

    total_source_duration_seconds: float = Field(
        default=0,
        ge=0,
    )

    total_sample_duration_seconds: float = Field(
        default=0,
        ge=0,
    )

    min_duration_seconds: float | None = Field(
        default=None,
        ge=0,
    )

    max_duration_seconds: float | None = Field(
        default=None,
        ge=0,
    )

    average_duration_seconds: float | None = Field(
        default=None,
        ge=0,
    )

    unique_known_speakers: int = Field(default=0, ge=0)
    duplicate_audio_files: int = Field(default=0, ge=0)

    sample_rate_distribution: dict[int, int] = Field(
        default_factory=dict
    )

    channel_distribution: dict[int, int] = Field(
        default_factory=dict
    )

    format_distribution: dict[str, int] = Field(
        default_factory=dict
    )

    quality_flag_distribution: dict[str, int] = Field(
        default_factory=dict
    )

    @property
    def total_audio_hours(self) -> float:
        return self.total_source_duration_seconds / 3600

    @property
    def transcript_coverage(self) -> float:
        if self.total_samples == 0:
            return 0.0

        return (
            self.labelled_samples / self.total_samples
        ) * 100
