# Gemma 4 12B on Modal (vLLM Unified)

Deploy Google's Gemma 4 12B Unified model on Modal using the official vLLM Unified runtime and expose it as an OpenAI-compatible API.

## Overview

This deployment serves:

```text
google/gemma-4-12B-it
```

through:

```text
vllm/vllm-openai:gemma4-unified-cu129
```

on:

```text
Modal + H100
```

with an OpenAI-compatible endpoint:

```text
/v1/chat/completions
```

## Why This Exists

Initial deployment attempts failed because:

### Hugging Face Inference Endpoints

```text
gemma4_unified not recognized
```

The managed runtime was using a Transformers version that did not understand the new Gemma 4 Unified architecture.

### Stable vLLM

```text
TransformersMultiModalForCausalLM has no vLLM implementation
```

which led to:

```text
RuntimeError: mat1 and mat2 shapes cannot be multiplied
```

The generic Transformers fallback path does not correctly handle the Gemma 4 Unified architecture.

### Solution

Use the official Unified build:

```text
vllm/vllm-openai:gemma4-unified-cu129
```

which contains the required Gemma 4 support.

## Architecture

```text
Client
  |
  v
Modal Endpoint
  |
  v
vLLM OpenAI Server
  |
  v
Gemma 4 12B Unified
  |
  v
H100 GPU
```

## Requirements

### Modal

```bash
pip install modal
```

### Hugging Face Token

Create a Modal secret:

```bash
modal secret create huggingface-secret HF_TOKEN=<your_hf_token>
```

Make sure your Hugging Face account has access to:

```text
google/gemma-4-12B-it
```

## Deployment

Deploy:

```bash
modal deploy modal_deployment.py
```

Expected startup stages:

```text
Download model
Load weights
Initialize KV cache
Warmup
Start vLLM server
```

Typical cold start:

```text
3-5 minutes
```

## Health Check

```bash
curl https://<modal-url>/health
```

Expected:

```text
200 OK
```

## Chat Completion

```bash
curl -X POST "https://<modal-url>/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model":"google/gemma-4-12B-it",
    "messages":[
      {
        "role":"user",
        "content":"Say hello in one sentence."
      }
    ],
    "max_tokens":32
  }'
```

Example response:

```json
{
  "id": "chatcmpl-xxxx",
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Hello!"
      }
    }
  ]
}
```

## Python Example

```python
from openai import OpenAI

client = OpenAI(
    api_key="dummy",
    base_url="https://<modal-url>/v1",
)

response = client.chat.completions.create(
    model="google/gemma-4-12B-it",
    messages=[
        {
            "role": "user",
            "content": "Explain transformers in one paragraph.",
        }
    ],
)

print(response.choices[0].message.content)
```

## Key Learnings

### Do Not Use

```text
HF Inference Endpoint
```

for Gemma 4 Unified.

### Do Not Use

```text
Stable vLLM + Generic Transformers backend
```

for Gemma 4 Unified.

### Use

```text
vllm/vllm-openai:gemma4-unified-cu129
```

which contains native support.

### Modal Web Server

Use:

```python
subprocess.Popen(...)
```

not:

```python
subprocess.run(...)
```

inside:

```python
@modal.web_server(...)
```

otherwise Modal routing can hang even though the server starts.

## Current Deployment

```text
Model: Google Gemma 4 12B IT
Runtime: vLLM Unified
Platform: Modal
GPU: H100
API: OpenAI Compatible
Status: Working
```

## Day 0 Milestone

```text
First production model deployment
OpenAI-compatible endpoint
H100 inference
Gemma 4 Unified serving successfully
```
