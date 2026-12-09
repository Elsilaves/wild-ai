from pathlib import Path
from uuid import uuid4

import open_clip
import torch
from PIL import Image

from catalog.species_catalog import (
    load_species,
    get_common_name,
)

from database.predictions import save_predictions

ROOT = Path(__file__).resolve().parent
CROP_DIR = ROOT / "frames" / "crops"

MODEL_NAME = "clip"
MODEL_ID = "ViT-B-32-quickgelu"
PRETRAINED = "openai"
DEVICE = "cpu"
LANGUAGE = "en"

TOP_K = 5
BATCH_SIZE = 32


def main(crop_paths=None, run_id=None):

    # Find animal crops
    if crop_paths is None:
        crops = sorted(CROP_DIR.glob("*_animal_*.jpg"))
    else:
        crops = [Path(path) for path in crop_paths]

    if not crops:
        print("No animal crops found.")
        return None

    # Generate a run ID if not provided
    run_id = run_id or uuid4().hex

    results = {}

    # Load species from the shared catalog
    labels = load_species()

    print(f"Run ID: {run_id}")
    print(f"Candidate species: {len(labels)}")

    # Load the CLIP model
    model, _, preprocess = open_clip.create_model_and_transforms(
        MODEL_ID,
        pretrained=PRETRAINED,
        device=DEVICE,
    )

    tokenizer = open_clip.get_tokenizer(MODEL_ID)
    model.eval()

    # Create text prompts using scientific species names
    prompts = [
        f"a photo of an animal of the species {label}"
        for label in labels
    ]

    print(f"Classifying animals using CLIP: {MODEL_ID}")

    with torch.inference_mode():

        # Generate text embeddings in batches
        text_features = []

        for start in range(0, len(prompts), BATCH_SIZE):

            batch = prompts[start:start + BATCH_SIZE]
            tokens = tokenizer(batch).to(DEVICE)

            features = model.encode_text(
                tokens,
                normalize=True,
            )

            text_features.append(features)

            print(
                f"Text embeddings: "
                f"{min(start + BATCH_SIZE, len(prompts))}"
                f"/{len(prompts)}",
                flush=True,
            )

        # Combine text embeddings
        text_features = torch.cat(text_features, dim=0)

        # Classify animal crops
        for path in crops:

            # Load and preprocess the image
            with Image.open(path) as image:
                image_input = preprocess(
                    image.convert("RGB")
                ).unsqueeze(0).to(DEVICE)

            # Generate image embeddings
            image_features = model.encode_image(
                image_input,
                normalize=True,
            )

            # Calculate cosine similarity
            scores = (image_features @ text_features.T)[0]

            # Rank species by similarity
            indices = scores.argsort(
                descending=True
            )[:TOP_K].tolist()

            print(f"\nImage: {path.name}")

            predictions = []

            # Collect classification predictions
            for position, index in enumerate(indices, start=1):

                scientific_name = labels[index]

                common_name = get_common_name(
                    scientific_name,
                    locale=LANGUAGE,
                )

                similarity = scores[index].item()

                predictions.append({
                    "scientific_name": scientific_name,
                    "common_name": common_name,
                    "rank": position,
                    "similarity": similarity,
                })

                print(
                    f"{position}. {common_name} | "
                    f"Similarity: {similarity:.4f}"
                )

            results[str(path.resolve())] = predictions

    # Save classification results to SQLite
    save_predictions(
        run_id,
        MODEL_NAME,
        MODEL_ID,
        results,
    )

    print(f"\nSaved CLIP predictions for {len(results)} images.")

    return run_id


if __name__ == "__main__":
    main()