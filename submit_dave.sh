#!/bin/bash
# Remove conflicting directory and write formula
rm /opt/homebrew/Library/Taps/rachborgess_homebrew/Dave/Formula/dave.rb 2>/dev/null || true
mkdir -p /opt/homebrew/Library/Taps/rachborgess_homebrew/Dave/Formula
cat > /opt/homebrew/Library/Taps/rachborgess_homebrew/Dave/Formula/dave.rb << XEND
class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra"
  homepage "https://github.com/rachborgess/Dave"
  url "https://github.com/rachborgess/Dave/archive/refs/tags/v1.0.1.tar.gz"
  sha256 "c71f4440d0f75487b2a62d0420209991a2a1d12815df5645d30cfaa2ba90f25c"

  depends_on "openblas"

  def install
    system "pip", "install", "-e", "."
  end
end
XEND