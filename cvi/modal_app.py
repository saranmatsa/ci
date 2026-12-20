"""CVI Modal app: download Molmo3-8B weights to a remote Modal Volume.

Runs on Modal (remote GPU/cpu), NOT on the local 6GB laptop. Keeps the
34.8 GB download off local hardware and within the $30 credit ceiling.
"""

import modal

app = modal.App("cvi-molmo3-weights")

# Persistent volume for model weights (survives between runs).
weights_volume = modal.Volume.from_name("cvi-molmo3-weights", create_if_missing=True)

# Image with huggingface_hub for downloading.
image = (
    modal.Image.debian_slim()
    .pip_install("huggingface_hub[hf_transfer]~=0.2", "tqdm")
)

HF_REPO = "allenai/Molmo3-8B"
REMOTE_WEIGHTS_DIR = "/root/cvi/weights"

# Files to download: index + all 8 safetensors shards + small config files.
WEIGHTS_FILES = [
    "model.safetensors.index.json",
    "model-00001-of-00008.safetensors",
    "model-00002-of-00008.safetensors",
    "model-00003-of-00008.safetensors",
    "model-00004-of-00008.safetensors",
    "model-00005-of-00008.safetensors",
    "model-00006-of-00008.safetensors",
    "model-00007-of-00008.safetensors",
    "model-00008-of-00008.safetensors",
    "config.json",
    "generation_config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "processing_molmo3.py",
    "processor_config.json",
    "modeling_molmo3.py",
]


@app.function(image=image, volumes={REMOTE_WEIGHTS_DIR: weights_volume}, timeout=3600)
def download_weights():
    from huggingface_hub import snapshot_download
    import os

    os.makedirs(REMOTE_WEIGHTS_DIR, exist_ok=True)

    path = snapshot_download(
        repo_id=HF_REPO,
        local_dir=REMOTE_WEIGHTS_DIR,
        allow_patterns=WEIGHTS_FILES,
        resume_download=True,
    )

    # Commit changes to the volume.
    weights_volume.commit()

    # Report total size.
    total_bytes = 0
    for root, _, files in os.walk(path):
        for f in files:
            fp = os.path.join(root, f)
            total_bytes += os.path.getsize(fp)

    print(f"Downloaded Molmo3-8B to: {path}")
    print(f"Total size: {total_bytes / (1024**3):.2f} GB")
    print(f"Files: {WEIGHTS_FILES}")
    return {"path": path, "size_gb": total_bytes / (1024**3), "files": len(WEIGHTS_FILES)}


@app.local_entrypoint()
def main():
    result = download_weights.remote()
    print("RESULT:", result)

