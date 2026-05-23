FROM python:3.13-slim

# ── System deps ──────────────────────────────────────────────
# xvfb: virtual framebuffer for headless 3D rendering (VTK/vedo)
# ffmpeg: video/gif generation
# libgl1: OpenGL runtime needed by VTK pip package
# libglib2.0-0: needed by some VTK backends
RUN apt-get update && apt-get install -y --no-install-recommends \
    xvfb \
    xauth \
    ffmpeg \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# ── uv for fast Python dependency management ────────────────
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# ── Working directory ────────────────────────────────────────
WORKDIR /app

# ── Install Python deps (cached layer) ──────────────────────
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev

# ── Copy application code ───────────────────────────────────
COPY code/ ./code/
COPY entrypoint.sh ./entrypoint.sh
RUN chmod +x entrypoint.sh

# ── Make the noddy binary executable ─────────────────────────
RUN chmod +x code/noddy_linux.exe

# ── Create runtime scratch directory ─────────────────────────
RUN mkdir -p code/Combo_Scratch

# ── Environment ──────────────────────────────────────────────
# The marimo notebook imports local modules (MCMC_Noddy, GA_Noddy, etc.)
# from the code/ directory, so PYTHONPATH must include it.
ENV PYTHONPATH=/app/code

# ── Expose port ──────────────────────────────────────────────
EXPOSE 7860

# ── Launch ───────────────────────────────────────────────────
CMD ["/app/entrypoint.sh"]
