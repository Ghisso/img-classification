# Image Classification MLOps Blueprint

This repository is intentionally small in scope (fruit classification) and big in engineering signal.

The goal is to showcase a production-minded ML workflow where experimentation, reproducibility, and serving are treated as first-class concerns from day one.

## Why This Project Exists

Most ML demos optimize for "it runs once." This project optimizes for:

- Repeatable experiments through strongly structured Hydra configuration
- Traceable training and artifacts with ClearML tracking and model registry
- Clean training abstractions via PyTorch Lightning
- Fast, deterministic dependency management with uv
- Deployment-ready inference services with BentoML, keeping model serving concerns decoupled from generic web APIs

## Core Philosophy

### 1) Config-First Engineering (Hydra)

The training stack is organized around composable configuration, not scattered constants.

- Experiment settings are grouped by domain: project, module, datamodule, trainer
- Overrides are simple and explicit at runtime
- Multi-run sweeps become reproducible configuration graphs, not ad hoc scripts

Hydra provides a reliable contract between code and experiment intent.

### 2) Experiment Traceability and Artifact Lineage (ClearML)

Every meaningful training run should be inspectable later.

- Hyperparameters are attached to each run
- Metrics are logged and comparable across runs
- Model artifacts and metadata are versioned and retrievable
- Remote execution is supported with ClearML queues

This turns experimentation into an auditable process.

### 3) Structured Training Lifecycle (PyTorch Lightning)

Model code focuses on model behavior; orchestration is delegated to Lightning.

- Built-in trainer lifecycle and callback system
- Standardized logging and checkpointing hooks
- Optional tuning support (batch-size scaling and LR finder)
- Cleaner transition from research loops to robust pipelines

### 4) Reproducible Dependency Management (uv)

Dependency management should be fast and predictable.

- Minimal setup overhead
- Reproducible environment resolution
- Quick iteration when onboarding or validating runs

### 5) Model Serving as an Independent Runtime Layer (BentoML)

This project uses BentoML for model API serving to enforce service boundaries.

- Model lifecycle and inference API are packaged as a model service
- Inference service can evolve independently from a product web server
- Better alignment with future scaling, model versioning, and ops automation

Compared with embedding model endpoints directly into a generic web framework, this approach keeps ML serving explicit and decoupled.

## Project Perspective

This repository emphasizes engineering discipline alongside model performance.

The strongest signal here is the system design mindset:

- Config and runtime concerns are explicit and composable
- Training lifecycle is standardized and observable
- Experimentation is reproducible and traceable
- Serving path is decoupled and deployment-oriented

The design choices prioritize reproducibility, observability, and clear operational boundaries for model development and deployment.

## Architecture Overview

```mermaid
flowchart LR
    A[Hydra Config] --> B[Training Entry Point]
    B --> C[Lightning Module + DataModule]
    C --> D[Trainer + Callbacks]
    D --> E[Metrics + Checkpoints]
    E --> F[ClearML Task + Model Registry]
    F --> G[BentoML Service]
    G --> H[Inference API]
```

## Training and MLOps Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Hydra as Hydra Config
    participant Train as Lightning Trainer
    participant CL as ClearML
    participant Store as Artifact Storage

    Dev->>Hydra: Launch run with config and overrides
    Hydra->>Train: Build model, datamodule, trainer
    Train->>CL: Log params, tags, metrics
    Train->>Train: Fit + validate + test
    Train->>Store: Save best checkpoint
    Train->>CL: Register model, labels, metadata
```

## Serving Flow

```mermaid
flowchart TD
    A[ClearML Model Registry] --> B[BentoML Service Startup]
    B --> C[Load model + metadata]
    C --> D[Build preprocessing transforms]
    D --> E[Batchable classify API]
    E --> F[Predictions to clients]
```

## Repository Structure

```text
src/
  prepare_data.py                # Builds data/splits (train/val/test) from the Kaggle archive
  train_image_classifier.py      # Hydra entrypoint, ClearML orchestration, training loop
  configs/
    image_classifier.py          # Structured config dataclasses
    image_classifier_config.yaml # Hydra defaults and runtime behavior
  datamodules/
    image_classifier.py          # LightningDataModule and dataset loading strategy
  models/
    image_classifier.py          # LightningModule + metrics + optimizer/scheduler setup
  bentoml/
    service.py                   # BentoML inference service
  notebooks/
    inference.ipynb              # Loads the newest model from ClearML and classifies test images
```

## Dataset Format

The datamodule expects an image-folder dataset rooted at a base directory that contains exactly three split folders:

- `train`
- `val`
- `test`

Inside each split, each class must have its own folder named with the class label, containing that class images.

```text
<dataset_root>/
  train/
    <class_name_1>/
      image_001.jpg
      image_002.jpg
    <class_name_2>/
      image_003.jpg
  val/
    <class_name_1>/
      image_101.jpg
    <class_name_2>/
      image_102.jpg
  test/
    <class_name_1>/
      image_201.jpg
    <class_name_2>/
      image_202.jpg
```

Notes:

- Class folder names are used as labels.
- The same class set should be present across `train`, `val`, and `test`.
- Point `datamodule_config.dataset_path_or_id` to `<dataset_root>`, to a ClearML dataset ID, or to a ClearML dataset in the form `<project>:<dataset name>`.
- `module_config.num_classes` must match the number of class folders (9 for the fruits dataset).

## Quick Start

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)
- A ClearML server: the free hosted [app.clear.ml](https://app.clear.ml) or a [self-hosted server](https://clear.ml/docs/latest/docs/deploying_clearml/clearml_server)
- An NVIDIA GPU is recommended. Training also runs on CPU, more slowly.

### Install Dependencies

```bash
uv sync
```

This installs the pinned versions from the lock file, including the `dev` group (JupyterLab and ruff).

### Configure ClearML

Create API credentials in the ClearML web UI (Settings > Workspace > Create new credentials), then run:

```bash
uv run clearml-init
```

and paste them. This writes `~/clearml.conf`. To use another file, set `CLEARML_CONFIG_FILE=/path/to/clearml.conf`.

### Get the Data

The project uses the [Fruits Dataset (Images)](https://www.kaggle.com/datasets/shreyapmaher/fruits-dataset-images) from Kaggle: 9 classes with 40 images each. The images are not part of this repository; check the dataset's terms on its Kaggle page.

1. Download `archive.zip` from the Kaggle page into `data/`.
2. Build the splits (80% train, 10% val, 10% test, fixed seed):

```bash
uv run python src/prepare_data.py
```

This writes `data/splits/{train,val,test}/<fruit>/`. Class folders are renamed from `apple fruit` to `apple`, and so on.

### Run Training

```bash
uv run python src/train_image_classifier.py
```

With the defaults (ResNet-18, 200 epochs), a run took about 30 minutes on an NVIDIA RTX 3060 and reached about 94% accuracy on the 36 test images. Training is seeded and deterministic.

The run is logged to the ClearML project `ImageClassifier`: the full Hydra config (Configuration > OmegaConf), the command-line overrides (Hyperparameters > Hydra), metrics, and test scores. The best weights are registered as the model `ImageClassifier` and uploaded to the ClearML file server (`project_config.output_uri`), together with the class labels and the metadata needed to rebuild the model with timm.

### Run With Hydra Overrides

```bash
uv run python src/train_image_classifier.py module_config.model_id=resnet34.a1_in1k trainer_config.max_epochs=50 datamodule_config.batch_size=128
```

`trainer_config.use_tuner=true` runs Lightning's batch-size finder and learning-rate finder before training. On this small dataset (287 training images), the batch-size finder grows the batch to the whole training set, so the learning-rate finder sees one batch per epoch and cannot suggest a value. The option is useful on larger datasets.

### Run a Sweep

Hydra multirun creates one ClearML task per job:

```bash
uv run python src/train_image_classifier.py -m module_config.lr=1e-3,1e-4
```

### Warm-Start From a Registered Model

Copy a model ID from the ClearML UI (Models tab) to start from its weights:

```bash
uv run python src/train_image_classifier.py module_config.checkpoint_model_id=<model id>
```

The model must have the same `model_id` and `num_classes`.

### Run the Inference Notebook

```bash
uv run jupyter lab
```

Open `src/notebooks/inference.ipynb`. It loads the newest `ImageClassifier` model from ClearML and classifies images from `data/splits/test`.

### Serve the Model With BentoML

```bash
cd src/bentoml
uv run bentoml serve service:Resnet
```

The service loads the newest `ImageClassifier` model from ClearML at startup. In another terminal, from the repository root:

```bash
curl -X POST http://localhost:3000/classify -F "images=@data/splits/test/kiwi/Image_9.jpg"
```

The response is a JSON list of labels, for example `["kiwi"]`. BentoML batches concurrent requests.

### Enable Remote ClearML Execution

A ClearML agent runs the training on another machine, or in the background on yours. The agent clones this git repository at your current commit and applies your uncommitted changes to tracked files, so commit and push new files first. The agent does not have your local `data/` folder, so register the splits as a ClearML dataset once:

```bash
uv run clearml-data sync --project ImageClassifier --name fruits --folder data/splits
```

Start an agent that uses this project's virtual environment:

```bash
CLEARML_AGENT_SKIP_PYTHON_ENV_INSTALL=1 \
CLEARML_AGENT_SKIP_PIP_VENV_INSTALL="$(pwd)/.venv/bin/python" \
uv run clearml-agent daemon --queue default
```

Then enqueue a run. The local process stops after enqueueing, and the agent replays the same Hydra overrides:

```bash
uv run python src/train_image_classifier.py project_config.execute_remotely=true project_config.execution_queue=default datamodule_config.dataset_path_or_id=ImageClassifier:fruits
```

## License

The code is licensed under the [Apache License 2.0](LICENSE). The dataset is not included and has its own terms (see [Get the Data](#get-the-data)).
