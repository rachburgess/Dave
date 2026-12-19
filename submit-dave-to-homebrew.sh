#!/usr/bin/env bash
# Submit Dave to Homebrew

set -e

GITHUB_USER=${GITHUB:-rachburgess}
REPO="Homebrew/homebrew-core"

echo "=== Submitting Dave Formula to Homebrew ==="
echo ""

# Check if authenticated with GitHub (using gh CLI)
if command -v gh >/dev/null 2>&1; then
    GH_TOKEN=$(gh auth token 2>/dev/null || echo "")
    echo "Using Git over HTTPS/GitHub CLI"
    USER_FORK="https://github.com/${GITHUB_USER}/homebrew-core.git"
else
    # Check if we have git credentials available
    if [ -n "$(git config --global username 2>/dev/null || true)" ]; then
        echo "Using Git (credentials configured)"
        USER_FORK="https://${GITHUB_USER}:X-OAUTH2@github.com/${GITHUB_USER}/homebrew-core.git"
    else
        echo "Error: No GitHub authentication found"
        echo ""
        echo "Please install 'gh' CLI or configure git credentials:"
        echo "  - Install GitHub CLI: brew install gh"
        echo "  - Auth with gh:"
        echo "    gh auth login"
        exit 1
    fi
fi

# Clone homebrew-core (this will be large, ~75MB)
echo ""
echo "Cloning ${REPO} (may take a minute)..."
cd ~/Library/Taps/homebrew/ || { mkdir -p ~/Library/Taps/homebrew/; cd ~/Library/Taps/homebrew/; }
git clone --bare $USER_FORK

# Create non-bare version and copy back
echo "Setting up working directory..."
cd ../homebrew-core || cd ~/Library/Taps/homebrew/ && rm -rf homebrew-core && git init homebrew-core
REPO_DIR=~/Library/Taps/homebrew/homebrew-core
cd $REPO_DIR
git remote add origin $USER_FORK

echo ""
echo "Now creating formula for 'dave'..."
mkdir -p Formula/dave/Formula 2>/dev/null || mkdir -p Formula/dave/Formula/dave.forked.rb.temp

# Use pip to check metadata
echo "Extracting package metadata from GitHub tarball..."
TMP_DIR=$(mktemp -d)
curl -L -o "$TMP_DIR/dave.tar.gz" https://github.com/${GITHUB_USER}/Dave/archive/refs/tags/v1.0.1.tar.gz
python3 --version >/dev/null 2>&1 || { echo "Error: Python 3 required"; exit 1; }
cd $TMP_DIR && tar xzf dave.tar.gz
cd Dave-*
echo "__package_dir__" > .pyproject.toml || true

# Extract dependency info if possible, else use known dependencies
echo ""
echo "Creating formula file..."

cat > Formula/dave.forked.rb << 'FORMULA'
class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra"
  homepage "https://github.com/rachburgess/Dave"
  
# SHA256 needs to be computed from https://github.com/${GITHUB_USER}/Dave/archive/v1.0.1.tar.gz
# To compute: curl -o /dev/null -w '%{size_code}' https://... | sed 's/[^0-9]*//g'
  
  url "https://github.com/${GITHUB_USER}/Dave/archive/v1.0.1.tar.gz"

# For development: brew audit --new formula/dave.forked.rb (requires BrewTestBot)

  # Dependencies from pyproject.toml
  depends_on "openblas" # Required by numpy/scipy/sympy
  depends_on "py-numpy"
  
# Optional but commonly used dependencies
  optional_dependency "py-pandas" on :ventura || :sonoma
  optional_dependency "py-sympy"
  optional_dependency "py-matplotlib"

FORMULA

echo ""
echo "Formula created at: ${REPO_DIR}/Formula/dave.forked.rb"
echo "${REPO_DIR}/Formula/dave.forked.rb"