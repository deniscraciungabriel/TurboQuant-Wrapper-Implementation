# 🚀 TurboQuant vs Baseline: Local LLM KV Cache Memory Benchmark

This repository demonstrates the massive memory savings enabled by Google's **TurboQuant** algorithm (released March 2026) for Large Language Models (LLMs). 

TurboQuant shrinks the Key-Value (KV) cache—the biggest memory bottleneck during LLM inference—down to 3-4 bits per element without requiring any model retraining or fine-tuning. By using a custom branch of `llama.cpp` packaged in Docker Compose, this project runs a side-by-side comparison of memory usage when throwing a massive 10,000+ token context window at a local Qwen 1.5B model.

## 📋 Prerequisites
Before running this benchmark, ensure you have the following installed on your machine:
* **Docker** and **Docker Compose**
* **Python 3.8+**
* `wget` or `curl`
* *Optional: An NVIDIA GPU and the NVIDIA Container Toolkit (for CUDA acceleration)*

---

## 🛠️ Step 1: Clone the Repo & Install Dependencies

First, clone this benchmarking repository and install the required Python packages for the LangChain script.

```bash
git clone https://github.com/deniscraciungabriel/TurboQuant-Wrapper-Implementation.git
cd TurboQuant-Wrapper-Implementation
pip install -r requirements.txt
```

---

## 🧠 Step 2: Download the LLM
We need to download a quantized GGUF model to run locally. We will use `Qwen2.5-1.5B-Instruct` since it's highly capable but small enough to easily demonstrate the KV cache memory explosion.

Because AI models are huge files, they shouldn't be tracked in Git. We will download the model into an `ai-models` directory that is ignored by `.gitignore`.

```bash
# Create the models directory
mkdir -p ai-models

# Download the model directly from HuggingFace
wget https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf -O ai-models/qwen2.5-1.5b-q4_k_m.gguf
```

---

## ⚙️ Step 3: Fetch the TurboQuant Server Source Code
Because TurboQuant is bleeding-edge, we need to build the Docker image directly from a community fork of `llama.cpp` that has integrated the `turbo3` data types. 

We will clone the repository and explicitly switch to the experimental TurboQuant branch:

```bash
# Clone the community fork
git clone https://github.com/TheTom/llama-cpp-turboquant.git

# Navigate in and switch to the correct development branch
cd llama-cpp-turboquant
git checkout feature/turboquant-kv-cache

# Go back to the main project folder
cd ..
```

---

## 🐳 Step 4: The Docker Compose Setup
This project uses a `docker-compose.yml` file that defines two profiles:
1. `baseline`: Standard 16-bit uncompressed KV cache.
2. `turboquant`: 4-bit compressed KV cache (`--cache-type-k turbo3` and `--cache-type-v turbo3`).

Both profiles are configured to allocate a massive **16,384 token context window** (`-c 16384`) and are hard-capped at 4GB of RAM to prevent crashing lower-end machines.

> **Hardware Note:** The default configuration builds the `cpu.Dockerfile`. If you are running this on a Linux machine with an NVIDIA GPU, edit the `docker-compose.yml` file and change `cpu.Dockerfile` to `cuda.Dockerfile` to enable massive generation speedups.

---

## 🧪 Step 5: Running the Benchmark

Now it's time to see the magic. You will need three separate terminal windows open.

### Terminal 1: Watch the Memory
Keep this terminal running purely to monitor the RAM usage difference.
```bash
docker stats
```

### Terminal 2: Start the Baseline Server
Build and start the uncompressed baseline server.
```bash
docker compose --profile baseline up --build
```
*Look at Terminal 1:* You will see the container pre-allocate roughly **1.2 GB of RAM** just to hold the model and the uncompressed KV cache.

### Terminal 3: Run the Benchmark Script
Run the LangChain script. This script connects to the local server via `ChatOpenAI`, generates a massive text payload of roughly 10,000 tokens, and forces the model to process it.
```bash
python benchmark.py
```
*(Once it finishes and successfully reads the secret passcode out of the text wall, stop the baseline container with `Ctrl+C` in Terminal 2).*

### 🪄 The TurboQuant Test
Now, restart the server using the compressed profile:
```bash
docker compose --profile turboquant up
```
*Look at Terminal 1:* This time, despite supporting the exact same 16,384 context window, the server will only allocate roughly **800 MB of RAM**. Because the model weights take up ~700 MB, the actual KV cache memory was shrunk from ~500 MB down to barely ~100 MB!

Run the Python script one more time:
```bash
python benchmark.py
```
The model will process the same massive 10,000-word prompt, but this time using a fraction of the hardware resources.

---

## ⚠️ Notes for Deployment
Don't forget to add a `.gitignore` file to the root of your project so you don't accidentally commit the heavy model weights or the entire cloned C++ repository:

```text
# .gitignore
ai-models/
llama-cpp-turboquant/
__pycache__/
*.pyc
```
