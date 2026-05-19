FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH="/app"

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.10 python3-dev python3-pip python3-venv \
    libsndfile1 curl git ffmpeg build-essential cmake g++ \
    libgl1-mesa-glx libglib2.0-0 wget \
    && rm -rf /var/lib/apt/lists/*

# CUDA 12 - ONNX Uyumluluk Bağlantıları
RUN ln -s /usr/local/cuda/lib64/libcublas.so.12 /usr/local/cuda/lib64/libcublas.so.11 || true && \
    ln -s /usr/local/cuda/lib64/libcublasLt.so.12 /usr/local/cuda/lib64/libcublasLt.so.11 || true && \
    ln -s /usr/local/cuda/lib64/libcudart.so.12 /usr/local/cuda/lib64/libcudart.so.11 || true && \
    ln -s /usr/local/cuda/lib64/libcufft.so.11 /usr/local/cuda/lib64/libcufft.so.10 || true \
    ln -s /usr/lib/x86_64-linux-gnu/libcudnn.so.9 /usr/lib/x86_64-linux-gnu/libcudnn.so.8 || true

ENV LD_LIBRARY_PATH=/usr/local/cuda/lib64:$LD_LIBRARY_PATH

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 1. LIVEPORTRAIT'I /opt İÇİNE HAPSET (Kodumuza karışamaz)
WORKDIR /opt
RUN git clone https://github.com/KlingTeam/LivePortrait.git /opt/LivePortrait

# 2. PYTHON ORTAMI KURULUMU
WORKDIR /app
RUN ln -s /usr/bin/python3.10 /usr/bin/python
ENV VIRTUAL_ENV=/app/.venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
RUN uv venv $VIRTUAL_ENV --python /usr/bin/python3.10

# 3. BAĞIMLILIKLAR VE MODEL İNDİRME
RUN uv pip install --no-cache huggingface_hub
RUN uv pip install --no-cache torch==2.5.1 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu124
RUN python -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='KlingTeam/LivePortrait', local_dir='/opt/LivePortrait/pretrained_weights', local_dir_use_symlinks=False)"

COPY requirements.txt .
RUN uv pip install --no-cache -r requirements.txt
RUN uv pip install --no-cache -r /opt/LivePortrait/requirements.txt

# 4. KENDİ KODLARIMIZI KOPYALA VE YETKİLENDİR
COPY . /app
RUN addgroup --system --gid 1001 appgroup && \
    adduser --system --no-create-home --uid 1001 --ingroup appgroup appuser && \
    chown -R appuser:appgroup /app /opt/LivePortrait

USER appuser
EXPOSE 16160 16161
CMD ["python", "portrait_app/main.py"]