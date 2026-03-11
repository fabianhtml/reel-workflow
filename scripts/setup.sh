#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL_SKILLS=1
TRANSCRIBER="none"
INSTALL_FFMPEG=0

print_help() {
  cat <<'EOF'
Usage: ./scripts/setup.sh [options]

Options:
  --skip-skills             Do not install Codex skills locally
  --transcriber NAME        Install optional transcriber support: none|stable-ts|mlx-whisper
  --install-ffmpeg          Attempt to install ffmpeg when Homebrew is available
  --python VERSION          Optional Python version for uv sync (example: 3.12)
  --help                    Show this help message
EOF
}

UV_PYTHON_VERSION=""

ensure_uv() {
  if command -v uv >/dev/null 2>&1; then
    return 0
  fi

  if [[ "$(uname -s)" == "Darwin" ]] && command -v brew >/dev/null 2>&1; then
    echo "==> Installing uv with Homebrew"
    brew install uv
    return 0
  fi

  if command -v curl >/dev/null 2>&1; then
    echo "==> Installing uv with the official installer"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
    return 0
  fi

  echo "uv is required but could not be installed automatically." >&2
  echo "Install uv from https://docs.astral.sh/uv/ and rerun setup." >&2
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skip-skills)
      INSTALL_SKILLS=0
      shift
      ;;
    --transcriber)
      TRANSCRIBER="${2:-}"
      shift 2
      ;;
    --install-ffmpeg)
      INSTALL_FFMPEG=1
      shift
      ;;
    --python)
      UV_PYTHON_VERSION="${2:-}"
      shift 2
      ;;
    --help)
      print_help
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      print_help >&2
      exit 1
      ;;
  esac
done

if [[ "$TRANSCRIBER" != "none" && "$TRANSCRIBER" != "stable-ts" && "$TRANSCRIBER" != "mlx-whisper" ]]; then
  echo "Invalid transcriber: $TRANSCRIBER" >&2
  exit 1
fi

ensure_uv

if [[ -n "$UV_PYTHON_VERSION" ]]; then
  echo "==> Ensuring Python $UV_PYTHON_VERSION is available via uv"
  uv python install "$UV_PYTHON_VERSION"
fi

echo "==> Syncing project environment with uv"
if [[ -n "$UV_PYTHON_VERSION" ]]; then
  uv sync --python "$UV_PYTHON_VERSION"
else
  uv sync
fi

if [[ "$INSTALL_SKILLS" -eq 1 ]]; then
  echo "==> Installing Codex skills locally"
  uv run python "$REPO_ROOT/scripts/install_codex_skills.py" --force
fi

if command -v ffmpeg >/dev/null 2>&1; then
  echo "==> ffmpeg already available"
elif [[ "$INSTALL_FFMPEG" -eq 1 && "$(uname -s)" == "Darwin" && -x "$(command -v brew)" ]]; then
  echo "==> Installing ffmpeg with Homebrew"
  brew install ffmpeg
else
  echo "==> ffmpeg not installed"
  echo "    Install it manually or rerun with --install-ffmpeg on macOS with Homebrew."
fi

case "$TRANSCRIBER" in
  stable-ts)
    echo "==> Installing stable-ts into the uv-managed environment"
    uv pip install --python "$REPO_ROOT/.venv/bin/python" stable-ts
    ;;
  mlx-whisper)
    echo "==> Installing mlx-whisper with uv"
    uv tool install mlx-whisper
    ;;
esac

echo
echo "Setup complete."
echo "Run project commands with:"
echo "  uv run reel-workflow profiles list"
