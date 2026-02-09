#!/usr/bin/env bash
set -euo pipefail

PREFIX="${HOME}/.owl-watcher"
ARCHIVE_URL=""

usage() {
  echo "Usage: self_install.sh --archive <tar.gz-url> [--prefix <dir>]"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --archive)
      ARCHIVE_URL="$2"
      shift 2
      ;;
    --prefix)
      PREFIX="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1"
      usage
      exit 1
      ;;
  esac
done

if [[ -z "${ARCHIVE_URL}" ]]; then
  echo "Missing --archive <tar.gz-url>."
  usage
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found. Please install Python 3.10+ first."
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  echo "curl not found. Please install curl first."
  exit 1
fi

mkdir -p "${PREFIX}"

tmp_dir="$(mktemp -d)"
cleanup() {
  rm -rf "${tmp_dir}"
}
trap cleanup EXIT

archive_path="${tmp_dir}/owl-watcher.tar.gz"
curl -fsSL "${ARCHIVE_URL}" -o "${archive_path}"

tar -xzf "${archive_path}" -C "${tmp_dir}"

extracted_dir="$(find "${tmp_dir}" -maxdepth 1 -type d -name "owl-watcher*" | head -n 1)"
if [[ -z "${extracted_dir}" ]]; then
  echo "Could not locate extracted owl-watcher directory."
  exit 1
fi

rsync -a --delete "${extracted_dir}/" "${PREFIX}/"

cd "${PREFIX}"
bash scripts/install.sh

echo ""
echo "owl-watcher installed to ${PREFIX}"
