
import argparse
import json
from pathlib import Path

from asr.datasets.manifest import build_candidate_manifest


def main():
    parser = argparse.ArgumentParser(
        description="Prepare OpenSLR-122 candidate manifest"
    )
    parser.add_argument(
        "--source",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(
            "asr/data/processed/openslr122_candidates.jsonl"
        ),
    )
    args = parser.parse_args()

    report = build_candidate_manifest(
        source_dir=args.source,
        output_path=args.output,
    )

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
