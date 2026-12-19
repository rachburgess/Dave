#!/usr/bin/env bash
# Submit Dave to homebrew-core - Step by step instructions
set -e

echo "=============================================="
echo "Instructions: Submit Dave Formula to Homebrew"
echo "=============================================="
echo ""

echo "Since you don't have gh CLI installed, you'll need to either:"
echo ""
echo "METHOD A (Requires GitHub credentials):"  
echo "  1. Install GitHub CLI:"
echo '     brew install gh'
echo "  2. Authenticate:"
echo "     gh auth login"
echo "  3. Then run this script with proper access:"
echo ""

echo "Or METHOD B (Without credentials - manual approach):"
echo ""

cat <<-'EOF'
MANUAL SUBMISSION STEPS:
------------------------
1. Fork homebrew-core:
   curl -L https://github.com/Homebrew/homebrew-core/archive/refs/heads/main.tar.gz \
       | tar xz && mv homebrew-core ~/.Library/Taps/homebrew/ && git init homebrew-core
  git remote add rachburgess https://github.com/rachburgess/homebrew-core.git
  cd ~/Library/Taps/homebrew/homebrew-core/

2. If fork already exists, clone it locally:
   cd ~/Library/Taps/homebrew/
   git clone https://github.com/rachburgess/homebrew-core.git
   git remote remove origin    # Remove old bare clone
   cd homebrew-core

3. Create a formula file for Dave:
   mkdir -p Formula/dave.rb
   cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb
  
4. Compute SHA256 checksum of the tarball (run this command):
   curl -L https://github.com/rachburgess/Dave/archive/v1.0.1.tar.gz \
        --compressed | shasum -a 256

5. Create the formula file with computed SHA:
   cat > ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb << 'FORMULA_EOF'
class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra"
  homepage "https://github.com/rachburgess/Dave"
  url "https://github.com/rachburgess/Dave/archive/v1.0.1.tar.gz"
  # ADD THE SHA256 FROM STEP 4 ABOVE HERE
  
  depends_on "openblas"
  depends_on "py-numpy"

FORMULA_EOF

6. Stage, commit, and push:
   cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb
   git add Formula/dave.rb
   git commit -m "Add Dave formula: https://github.com/rachburgess/Dave#closes-1"
   git push rachburgess

Done! Then create a PR on GitHub to submit for review.
EOF

echo ""
echo "Would you like me to help with any of these steps?"
