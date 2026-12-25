#!/usr/bin/env bash
# Create Dave formula for homebrew submission

set -e

SHA256="c71f4440d0f75487b2a62d0420209991a2a1d12815df5645d30cfaa2ba90f25c"
HOME="/Users/rachelburgess/Library"

mkdir -p $HOME/Taps/homebrew/homebrew-core/Formula/dave.rb

cat > $HOME/Taps/homebrew/homebrew-core/Formula/dave.rb << FORMULA_EOF
class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra, and tools for astronomy, chemistry, biology, meteorology, physiology, and other scientific fields"
  homepage "https://github.com/rachburgess/Dave"
  url "https://github.com/rachburgess/Dave/archive/refs/tags/v1.0.1.tar.gz"
  sha256 "$SHA256"

  depends_on "openblas"

  def install
    system "pip", "install", "-e", "."
  end
end

FORMULA_EOF

echo "Formula created at: $HOME/Library/Taps/homebrew/homebrew-core/Formula/dave.rb"
echo ""
echo "You need to configure git authentication before pushing:"
echo "- Set up SSH keys or credentials in your macOS Keychain"
echo "- Or install and use GitHub CLI: brew install gh && gh auth login"
