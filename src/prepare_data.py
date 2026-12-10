"""Build the train/val/test splits from the Kaggle "Fruits Dataset (Images)" archive.

Download archive.zip from https://www.kaggle.com/datasets/shreyapmaher/fruits-dataset-images
into data/, then run: uv run python src/prepare_data.py
"""

import argparse
import tempfile
import zipfile
from pathlib import Path

import splitfolders


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path("data/archive.zip"))
    parser.add_argument("--output", type=Path, default=Path("data/splits"))
    parser.add_argument("--seed", type=int, default=1337)
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(args.archive) as archive:
            archive.extractall(tmp)
        images = Path(tmp) / "images"
        # Class folders are named "apple fruit", "banana fruit", ...: keep the fruit name only.
        for folder in list(images.iterdir()):
            folder.rename(images / folder.name.removesuffix(" fruit"))
        splitfolders.ratio(
            images, output=args.output, seed=args.seed, ratio=(0.8, 0.1, 0.1)
        )
    print(f"Wrote train/val/test splits to {args.output}")


if __name__ == "__main__":
    main()
