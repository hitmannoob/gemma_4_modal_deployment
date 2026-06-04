import json
import subprocess
import modal

MODEL = "google/gemma-4-12B-it"
PORT = 8000

app = modal.App("gemma4-vllm-unified")

hf_cache = modal.Volume.from_name("hf-cache", create_if_missing=True)
vllm_cache = modal.Volume.from_name("vllm-cache", create_if_missing=True)

image = (
    modal.Image.from_registry(
        "vllm/vllm-openai:gemma4-unified-cu129",
        add_python="3.12",
    )
    .entrypoint([])
    .env(
        {
            "HF_XET_HIGH_PERFORMANCE": "1",
        }
    )
)


@app.function(
    image=image,
    gpu="H100",
    timeout=60 * 60,
    scaledown_window=60 * 5,
    volumes={
        "/root/.cache/huggingface": hf_cache,
        "/root/.cache/vllm": vllm_cache,
    },
    secrets=[modal.Secret.from_name("huggingface-secret")],
)
@modal.concurrent(max_inputs=10)
@modal.web_server(port=PORT, startup_timeout=60 * 30)
def serve():
    cmd = [

        "vllm",

        "serve",

        MODEL,

        "--host",

        "0.0.0.0",

        "--port",

        str(PORT),

        "--served-model-name",

        MODEL,

        "--dtype",

        "bfloat16",

        "--max-model-len",

        "8192",

        "--gpu-memory-utilization",

        "0.90",

        "--limit-mm-per-prompt",

        json.dumps({"image": 0, "audio": 0}),

    ]

    print("Running:", " ".join(cmd), flush=True)
    subprocess.Popen(

    cmd,

    stdout=None,

    stderr=None,

)