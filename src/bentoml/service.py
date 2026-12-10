import typing as t
from PIL.Image import Image
import bentoml


@bentoml.service(
    name="classify_fruits",
    traffic={
        "timeout": 300,
    },
)
class Resnet:
    def __init__(self) -> None:
        from pathlib import Path
        import torch
        from clearml import Model
        from timm import create_model
        from timm.data import resolve_model_data_config, create_transform

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        # Newest model registered by src/train_image_classifier.py
        models = Model.query_models(
            project_name="ImageClassifier",
            model_name="ImageClassifier",
            max_results=1,
        )
        if not models:
            raise RuntimeError(
                "No ImageClassifier model found in ClearML: run src/train_image_classifier.py first"
            )
        clearml_model = models[0]
        model_path = Path(clearml_model.get_local_copy(raise_on_error=True))
        metadata = clearml_model.get_all_metadata_casted()
        self.model = create_model(**metadata, checkpoint_path=model_path)
        self.model.to(self.device).eval()
        data_config = resolve_model_data_config(self.model)
        self.inference_transforms = create_transform(**data_config, is_training=False)
        self.label2id = clearml_model.labels
        self.id2label = {v: k for k, v in self.label2id.items()}

        print(f"Model {clearml_model.id} loaded on device: {self.device}")

    @bentoml.api(batchable=True)
    def classify(self, images: t.List[Image]) -> t.List[str]:
        """
        Classify input images to labels
        """
        import torch

        batch = torch.stack(
            [self.inference_transforms(image.convert("RGB")) for image in images]
        ).to(self.device)
        with torch.no_grad():
            predictions = self.model(batch).argmax(dim=1).tolist()

        return [self.id2label[prediction] for prediction in predictions]
