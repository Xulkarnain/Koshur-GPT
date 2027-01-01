
import pytest
from pydantic import ValidationError

from asr.datasets.schema import (
    AudioMetadata,
    AudioSample,
    AudioSegment,
    DatasetConfig,
    DatasetProfile,
    DatasetSplit,
    DatasetType,
    QualityStatus,
)


def test_dataset_config():
    config = DatasetConfig(
        dataset_id="openslr122",
        name="Kashmiri Language Corpus",
        dataset_type=DatasetType.OPENSLR,
        source_path="asr/data/raw/OpenSLR-122",
        language="ks",
    )

    assert config.dataset_id == "openslr122"
    assert config.enabled is True
    assert config.license_reviewed is False


def test_dataset_requires_source():
    with pytest.raises(ValidationError):
        DatasetConfig(
            dataset_id="custom",
            name="Custom Dataset",
            dataset_type=DatasetType.CUSTOM,
        )


def test_audio_metadata():
    metadata = AudioMetadata(
        duration_seconds=60.0,
        sample_rate=16000,
        channels=1,
        format="WAV",
    )

    assert metadata.sample_rate == 16000
    assert metadata.duration_seconds == 60.0


def test_invalid_sample_rate():
    with pytest.raises(ValidationError):
        AudioMetadata(
            duration_seconds=10,
            sample_rate=-16000,
            channels=1,
        )


def test_audio_segment():
    segment = AudioSegment(
        start_seconds=12,
        end_seconds=22,
    )

    assert segment.duration_seconds == 10


def test_invalid_segment():
    with pytest.raises(ValidationError):
        AudioSegment(
            start_seconds=20,
            end_seconds=10,
        )


def test_labelled_audio_sample():
    sample = AudioSample(
        id="sample_001",
        dataset_id="openslr122",
        source_recording_id="recording_001",
        source_audio="recording.wav",
        text_raw="بہٕ چھُس ٹھیک",
        language="ks",
        segment=AudioSegment(
            start_seconds=2,
            end_seconds=7,
        ),
    )

    assert sample.has_transcript is True
    assert sample.duration_seconds == 5
    assert sample.split == DatasetSplit.UNASSIGNED
    assert sample.quality_status == QualityStatus.PENDING
    assert sample.transcript_verified is False


def test_unlabelled_audio_sample():
    sample = AudioSample(
        id="sample_002",
        dataset_id="custom",
        source_recording_id="recording_002",
        source_audio="recording.mp3",
    )

    assert sample.has_transcript is False
    assert sample.duration_seconds is None


def test_dataset_profile():
    profile = DatasetProfile(
        dataset_id="openslr122",
        total_audio_files=43,
        total_samples=100,
        labelled_samples=80,
        unlabelled_samples=20,
        total_source_duration_seconds=7200,
    )

    assert profile.total_audio_hours == 2
    assert profile.transcript_coverage == 80


def test_sample_serialization():
    sample = AudioSample(
        id="sample_003",
        dataset_id="custom",
        source_recording_id="recording_003",
        source_audio="audio.wav",
    )

    data = sample.model_dump(mode="json")

    assert data["split"] == "unassigned"
    assert data["quality_status"] == "pending"

    restored = AudioSample.model_validate(data)

    assert restored == sample
