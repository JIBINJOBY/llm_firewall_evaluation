FROM python:3.10-slim AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=1.8.3 \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false

RUN pip install --no-cache-dir poetry==${POETRY_VERSION}

COPY pyproject.toml poetry.lock* ./

# Fixed: Use --only main instead of deprecated --no-dev
RUN echo "Installing runtime dependencies..." && \
    poetry install --only main --no-root --sync

RUN echo "Downloading spacy model..." && \
    python -m spacy download en_core_web_sm

# Pre-download HuggingFace model to avoid runtime issues
RUN echo "Pre-downloading HuggingFace model..." && \
    mkdir -p /tmp/hf_cache && \
    HF_HOME=/tmp/hf_cache python -c "\
from transformers import AutoModelForTokenClassification, AutoTokenizer; \
print('Downloading dslim/bert-base-NER...'); \
AutoModelForTokenClassification.from_pretrained('dslim/bert-base-NER'); \
AutoTokenizer.from_pretrained('dslim/bert-base-NER'); \
print('Model downloaded successfully!')" || echo "Model download will retry at runtime"

FROM python:3.10-slim AS runtime

WORKDIR /app

# ✅ FIXED: REMOVED HF_HUB_OFFLINE=1 AND TRANSFORMERS_OFFLINE=1
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ENVIRONMENT=production \
    PORT=8000 \
    HF_HOME=/app/.cache/huggingface \
    TRANSFORMERS_CACHE=/app/.cache/huggingface/transformers \
    HF_DATASETS_CACHE=/app/.cache/huggingface/datasets \
    HF_HUB_DISABLE_TELEMETRY=1 \
    POLICIES_FILE_PATH=policies.yaml \
    SPACY_MODEL_FOR_PRESIDIO=en_core_web_sm \
    PRESIDIO_TRANSFORMERS_MODEL=dslim/bert-base-NER

RUN groupadd --gid 1001 trylon && \
    useradd --uid 1001 --gid trylon --shell /bin/bash --create-home trylon

# Create cache directories with proper permissions
RUN mkdir -p ${HF_HOME} \
    ${TRANSFORMERS_CACHE} \
    ${HF_DATASETS_CACHE} && \
    chown -R trylon:trylon ${HF_HOME}

COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY --from=builder /usr/local/lib/python3.10/site-packages/en_core_web_sm /usr/local/lib/python3.10/site-packages/en_core_web_sm

# Copy pre-downloaded HuggingFace models from builder
COPY --from=builder --chown=trylon:trylon /tmp/hf_cache ${HF_HOME}

COPY --chown=trylon:trylon src ./src
COPY --chown=trylon:trylon policies.yaml ./policies.yaml

RUN chown -R trylon:trylon /app

USER trylon

EXPOSE ${PORT}

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:${PORT}/health').raise_for_status()" || exit 1

CMD uvicorn src.main:app --host 0.0.0.0 --port ${PORT}