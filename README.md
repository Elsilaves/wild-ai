# wild-ai
NJE GAMF Fundamentals of Artificial Intelligence laboratory project using computer vision and machine learning to detect, track, and classify wildlife in camera footage.

Wildlife Footage & Acknowledgements
Wildlife camera footage used in this project is provided by Madarles – Live Bird Cams.
The footage is used with explicit permission for educational and research purposes, including the publication of extracted frames and AI-generated analysis results.
Special thanks to Madarles for supporting this project by granting permission to use their wildlife camera footage.

YouTube: [Madarles – Live Bird Cams](https://www.youtube.com/channel/UCU31-9qcY1RDuMad67dbuhw)
Website: [madarles.hu](https://madarles.hu/)

All rights to the original wildlife footage remain with their respective copyright holders.

## Example Results

### Wildlife Detection and Tracking

![Wildlife Detection](frames/detections/example_2026-12-09_01-41-45.jpg)

### Extracted Animal Crop

![Animal Crop](frames/crops/example_2026-12-09_01-41-45_animal_01.jpg)

### Species Classification and Model Comparison

![Classification Results](frames/example_result/consol_result.png)

## Getting Started

For system requirements, installation, environment configuration, and application usage, see the [Installation Guide](docs/INSTALLATION.md).

## Documentation

#### Release 1: Video Stream Processing

- [YouTube Data API v3](https://developers.google.com/youtube/data)
- [YouTube Videos API](https://developers.google.com/youtube/data/reference/rest/v3/videos)
- [json — JSON encoder and decoder](https://docs.python.org/3/library/json.html)
- [yt-dlp documentation](https://github.com/yt-dlp/yt-dlp)
- [FFmpeg documentation](https://ffmpeg.org/documentation.html)


#### Release 2: Wildlife Detection and Tracking

- [MegaDetector](https://github.com/microsoft/MegaDetector)
- [MegaDetector model zoo](https://github.com/microsoft/MegaDetector/blob/main/docs/model_zoo.md)
- [Ultralytics YOLOv9](https://docs.ultralytics.com/models/yolov9)
- [Multi-object tracking](https://docs.ultralytics.com/modes/track)


#### Release 3: Wildlife Species Classification and Model Comparison

**Species Catalog and Taxonomy**

- [iNaturalist API v1](https://api.inaturalist.org/v1/docs/)
- [iNaturalist API Recommended Practices](https://www.inaturalist.org/pages/api+recommended+practices)
- [urllib.request — Extensible library for opening URLs](https://docs.python.org/3/library/urllib.request.html)
- [urllib.parse — Parse URLs into components](https://docs.python.org/3/library/urllib.parse.html)

**Species Classification**

- [OpenAI CLIP](https://github.com/openai/CLIP)
- [OpenCLIP documentation](https://github.com/mlfoundations/open_clip)
- [CLIP Research Paper — Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020)
- [BioCLIP](https://github.com/Imageomics/bioclip)
- [BioCLIP V1 — Hugging Face Model](https://huggingface.co/imageomics/bioclip)
- [BioCLIP Research Paper — A Vision Foundation Model for the Tree of Life](https://arxiv.org/abs/2311.18803)
- [PyTorch documentation](https://docs.pytorch.org/docs/stable/index.html)
- [PyTorch Inference Mode](https://docs.pytorch.org/docs/stable/generated/torch.autograd.grad_mode.inference_mode.html)
- [PyTorch Cosine Similarity](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.cosine_similarity.html)
- [Pillow documentation](https://pillow.readthedocs.io/en/stable/)