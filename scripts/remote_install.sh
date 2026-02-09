#!/usr/bin/env bash
set -euo pipefail

PREFIX="${HOME}/.owl-watcher"
SOURCE_URL=""
BRANCH="main"

usage() {
  echo "Usage: remote_install.sh --source <git-url> [--prefix <dir>] [--branch <name>]"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --source)
      SOURCE_URL="$2"
      shift 2
      ;;
    --prefix)
      PREFIX="$2"
      shift 2
      ;;
    --branch)
      BRANCH="$2"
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

if [[ -z "${SOURCE_URL}" ]]; then
  echo "Missing --source <git-url>."
  usage
  exit 1
fi

if ! command -v git >/dev/null 2>&1; then
  echo "git not found. Please install git first."
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found. Please install Python 3.10+ first."
  exit 1
fi

mkdir -p "${PREFIX}"

if [[ ! -d "${PREFIX}/.git" ]]; then
  git clone --branch "${BRANCH}" "${SOURCE_URL}" "${PREFIX}"
else
  git -C "${PREFIX}" fetch origin "${BRANCH}"
  git -C "${PREFIX}" checkout "${BRANCH}"
  git -C "${PREFIX}" pull --ff-only origin "${BRANCH}"
fi

cd "${PREFIX}"
bash scripts/install.sh

echo ""
echo "owl-watcher installed to ${PREFIX}"
