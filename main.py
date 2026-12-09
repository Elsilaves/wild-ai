from time import perf_counter
from uuid import uuid4


def main():

    started = perf_counter()
    run_id = uuid4().hex

    print("=" * 70)
    print("WILD AI")
    print("Wildlife Detection and Species Classification")
    print("=" * 70)

    print(f"Run ID: {run_id}")

    # Stage 1: Wildlife detection and tracking
    print("\n[1/4] Wildlife detection and tracking")

    from validate_detections import main as detect_animals

    crops = detect_animals()

    if not crops:
        print("No animal crops generated.")
        return

    print(f"Generated animal crops: {len(crops)}")

    # Stage 2: CLIP classification
    print("\n[2/4] CLIP species classification")

    from clip_classifier import main as classify_clip

    clip_run = classify_clip(
        crop_paths=crops,
        run_id=run_id,
    )

    # Stage 3: BioCLIP classification
    print("\n[3/4] BioCLIP species classification")

    from bioclip_classifier import main as classify_bioclip

    bioclip_run = classify_bioclip(
        crop_paths=crops,
        run_id=run_id,
    )

    # Stage 4: Compare saved predictions
    print("\n[4/4] Model comparison")

    from compare_classifiers import main as compare

    if clip_run is not None and bioclip_run is not None:
        compare(run_id=run_id)
    else:
        print("Classification incomplete.")

    elapsed = perf_counter() - started

    print("\n" + "=" * 70)
    print("PROCESSING COMPLETED")
    print("=" * 70)

    print(f"Run ID: {run_id}")
    print(f"Processed animal crops: {len(crops)}")
    print(f"Total execution time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    main()