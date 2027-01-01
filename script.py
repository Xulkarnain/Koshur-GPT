from pathlib import Path

ROOT_DIR = Path("asr")

STRUCTURE = [
    # configs
    "configs/audio.yaml",
    "configs/models.yaml",
    "configs/benchmark.yaml",
    "configs/normalization.yaml",
    "configs/datasets/openslr122.yaml",
    "configs/datasets/custom.yaml",
    # datasets
    "datasets/schema.py",
    "datasets/manifest.py",
    "datasets/profiler.py",
    "datasets/validator.py",
    "datasets/registry.py",
    "datasets/deduplication.py",
    "datasets/splitter.py",
    "datasets/adapters/base.py",
    "datasets/adapters/openslr.py",
    "datasets/adapters/tabular.py",
    "datasets/adapters/huggingface.py",
    "datasets/adapters/folder.py",
    # preprocessing
    "preprocessing/audio.py",
    "preprocessing/segmentation.py",
    "preprocessing/vad.py",
    "preprocessing/text.py",
    "preprocessing/pipeline.py",
    # golden
    "golden/selector.py",
    "golden/reviewer.py",
    "golden/versioning.py",
    # models
    "models/base.py",
    "models/registry.py",
    "models/adapters/indicconformer.py",
    "models/adapters/whisper.py",
    "models/adapters/mms.py",
    "models/adapters/wav2vec2.py",
    # evaluation
    "evaluation/metrics.py",
    "evaluation/benchmark.py",
    "evaluation/error_analysis.py",
    "evaluation/reporting.py",
    # training
    "training/trainer.py",
    "training/experiments.py",
    # pipelines
    "pipelines/prepare.py",
    "pipelines/evaluate.py",
    # empty directories
    "scripts/",
    "tests/",
    "experiments/",
    "results/",
    "data/raw/",
    "data/processed/",
    "data/manifests/",
    "data/golden_test/",
    # root cli
    "cli.py",
]


def create_structure(root: Path, items: list[str]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    created_count = 0
    skipped_count = 0

    for item in items:
        target = root / item

        if item.endswith("/"):
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                target.touch()
                print(f"[CREATED] {target}")
                created_count += 1
            else:
                print(f"[SKIPPED] {target} (already exists)")
                skipped_count += 1

    print(
        f"\nDone! Created {created_count} missing file(s), kept {skipped_count} existing file(s)."
    )


if __name__ == "__main__":
    create_structure(ROOT_DIR, STRUCTURE)
