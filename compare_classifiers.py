import argparse

from pathlib import Path
from database.predictions import load_predictions


def compare_results(clip_results, bioclip_results):

    # Find images classified by both models
    images = sorted(
        set(clip_results) & set(bioclip_results)
    )

    if not images:
        print("No classification results to compare.")
        return {}

    comparison = {}
    agreements = 0

    print("\n" + "=" * 70)
    print("MODEL COMPARISON")
    print("=" * 70)

    for image in images:

        clip_predictions = clip_results[image]
        bioclip_predictions = bioclip_results[image]

        if not clip_predictions or not bioclip_predictions:
            continue

        # Retrieve the highest-ranked species
        clip_best = clip_predictions[0]
        bioclip_best = bioclip_predictions[0]

        # Compare scientific names
        agreement = (
            clip_best["scientific_name"]
            == bioclip_best["scientific_name"]
        )

        if agreement:
            agreements += 1

        # Retrieve the top candidate species
        clip_species = {
            prediction["scientific_name"]
            for prediction in clip_predictions
        }

        bioclip_species = {
            prediction["scientific_name"]
            for prediction in bioclip_predictions
        }

        # Find common predictions
        common_species = clip_species & bioclip_species

        comparison[image] = {
            "clip": clip_best,
            "bioclip": bioclip_best,
            "agreement": agreement,
            "top_k_overlap": len(common_species),
        }

        print(f"\nImage: {Path(image).name}")

        print(
            f"CLIP:    {clip_best['common_name']} | "
            f"Similarity: {clip_best['similarity']:.4f}"
        )

        print(
            f"BioCLIP: {bioclip_best['common_name']} | "
            f"Similarity: {bioclip_best['similarity']:.4f}"
        )

        print(f"Agreement: {'Yes' if agreement else 'No'}")
        print(f"Top-K overlap: {len(common_species)}")

    # Calculate model agreement rate
    total = len(comparison)

    agreement_rate = (
        agreements / total * 100
        if total else 0.0
    )

    print("\n" + "=" * 70)
    print("COMPARISON SUMMARY")
    print("=" * 70)

    print(f"Compared images: {total}")
    print(f"Matching predictions: {agreements}")
    print(f"Different predictions: {total - agreements}")
    print(f"Model agreement rate: {agreement_rate:.2f}%")

    return comparison


def main(run_id=None):

    # Load saved CLIP predictions
    clip_run, clip_results = load_predictions(
        "clip",
        run_id,
    )

    # Load saved BioCLIP predictions
    bioclip_run, bioclip_results = load_predictions(
        "bioclip",
        run_id,
    )

    print(f"CLIP run: {clip_run}")
    print(f"BioCLIP run: {bioclip_run}")

    if clip_run != bioclip_run:
        print("Comparing separate model runs.")

    return compare_results(
        clip_results,
        bioclip_results,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default=None)
    args = parser.parse_args()

    main(args.run_id)