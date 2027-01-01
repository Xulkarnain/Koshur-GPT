import json
from pathlib import Path

ROOT = Path("Koshur-GPT")

# All files to create inside Koshur-GPT/
FILES = [
    # ASR root
    "asr/__init__.py",
    "asr/README.md",
    # Configs
    "asr/configs/audio.yaml",
    "asr/configs/benchmark.yaml",
    "asr/configs/models.yaml",
    # Golden test set
    "asr/data/golden_test/manifest.jsonl",
    "asr/data/golden_test/README.md",
    # Preprocessing
    "asr/preprocessing/__init__.py",
    "asr/preprocessing/audio.py",
    "asr/preprocessing/vad.py",
    "asr/preprocessing/text.py",
    # Datasets
    "asr/datasets/__init__.py",
    "asr/datasets/manifest.py",
    "asr/datasets/validator.py",
    # Models & Adapters
    "asr/models/__init__.py",
    "asr/models/base.py",
    "asr/models/registry.py",
    "asr/models/adapters/__init__.py",
    "asr/models/adapters/indicconformer.py",
    "asr/models/adapters/whisper.py",
    "asr/models/adapters/mms.py",
    # Evaluation
    "asr/evaluation/__init__.py",
    "asr/evaluation/metrics.py",
    "asr/evaluation/benchmark.py",
    "asr/evaluation/error_analysis.py",
    "asr/evaluation/reporting.py",
    # Experiments (Jupyter Notebooks)
    "asr/experiments/01_dataset_exploration.ipynb",
    "asr/experiments/02_audio_preprocessing.ipynb",
    "asr/experiments/03_indicconformer.ipynb",
    "asr/experiments/04_whisper.ipynb",
    "asr/experiments/05_mms.ipynb",
    "asr/experiments/06_model_comparison.ipynb",
    # Scripts
    "asr/scripts/prepare_dataset.py",
    "asr/scripts/run_benchmark.py",
    # Tests
    "asr/tests/test_audio.py",
    "asr/tests/test_text.py",
    "asr/tests/test_manifest.py",
    "asr/tests/test_metrics.py",
    # Project Root
    "requirements.txt",
    ".gitignore",
    "pyproject.toml",
    "README.md",
]

# Empty directories (will include a .gitkeep file so Git tracks them)
EMPTY_DIRS = [
    "asr/data/raw",
    "asr/data/processed",
    "asr/data/golden_test/audio",
    "asr/results/predictions",
    "asr/results/metrics",
    "asr/results/reports",
    "tts",  # Future phase
    "nlp",  # Future phase
    "backend",  # Future phase
    "docs",
]

# Minimal valid notebook JSON so Jupyter/Colab opens .ipynb files without errors
EMPTY_NOTEBOOK = json.dumps(
    {
        "cells": [],
        "metadata": {},
        "nbformat": 4,
        "nbformat_minor": 5,
    },
    indent=2,
)

STARTER_CONTENT = {
    "README.md": "# Koshur-GPT\n\nKashmiri ASR, NLP, and TTS pipeline.\n",
    "asr/README.md": "# Koshur-GPT ASR Module\n",
    "asr/data/golden_test/README.md": "# Golden Test Set\n\nCurated Kashmiri evaluation audio and ground-truth transcripts.\n",
    ".gitignore": (
        "__pycache__/\n"
        "*.py[cod]\n"
        ".ipynb_checkpoints/\n"
        ".env\n"
        "asr/data/raw/*\n"
        "asr/data/processed/*\n"
        "!asr/data/**/.gitkeep\n"
    ),
    "pyproject.toml": (
        '[project]\nname = "koshur-gpt"\nversion = "0.1.0"\nrequires-python = ">=3.10"\n'
    ),
}


def create_structure() -> None:
  # Create files and parent folders
  for rel_path in FILES:
    file_path = ROOT / rel_path
    file_path.parent.mkdir(parents=True, exist_ok=True)

    if not file_path.exists():
      if file_path.suffix == ".ipynb":
        file_path.write_text(EMPTY_NOTEBOOK, encoding="utf-8")
      else:
        file_path.write_text(
            STARTER_CONTENT.get(rel_path, ""), encoding="utf-8"
        )

  # Create empty folders with .gitkeep
  for rel_dir in EMPTY_DIRS:
    dir_path = ROOT / rel_dir
    dir_path.mkdir(parents=True, exist_ok=True)
    gitkeep = dir_path / ".gitkeep"
    if not gitkeep.exists():
      gitkeep.touch()

  print(f"✅ Successfully generated '{ROOT}/' structure.")


if __name__ == "__main__":
  create_structure()
