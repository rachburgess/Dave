#!/usr/bin/env bash
# Submit Dave to homebrew-core via GitHub Pull Request
set -euo pipefail

echo "=============================================="
echo "Submit Dave Formula to Homebrew"
echo "=============================================="
echo ""
echo "This script will handle the manual submission process."
echo ""
echo "Note: You'll need GitHub credentials (gh CLI) for full automation,"
echo "or you can follow these steps manually:"
echo ""

# Check if gh is available
if ! command -v gh &>/dev/null; then
    echo "GitHub CLI not found - following manual approach"
fi

mkdir -p ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb

cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb
git init || { 
    mkdir ~/.Library/Taps/homebrew/homebrew-core 2>/dev/null || true
    cd ~/.Library/Taps/homebrew/homebrew-core && git init homebrew-core 2>/dev/null
}
cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb

git remote add rachburgess 'https://github.com/rachburgess/homebrew-core.git' 2>/dev/null || \
    ssh-add ~/.ssh/id_rsa >/dev/null 2>&1 && git remote add rachburgess 'git@github.com:rachburgess/homebrew-core.git'

echo ""
echo "Next steps:"  
echo "============"
echo ""
echo "1. Clone or ensure homebrew-core is set up (skip if already ready)"
echo "   curl -L https://github.com/Homebrew/homebrew-core/archive/refs/heads/main.tar.gz | tar xz && mv homebrew-core ~/.Library/Taps/homebrew/"  
echo ""
echo "2. Create the Dave formula file:"
echo ""

cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb
cat << 'EOF' >/dev/tty  # Send to terminal
cat > dave.rb << 'FORMULA_EOF'
# Copy THIS as the final formula after adding your SHA256 below (step 3)

class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra"
  homepage "https://github.com/rachburgess/Dave"
  url "https://github.com/rachburgess/Dave/archive/v1.0.1.tar.gz"
  
# STEP 3: Run this to get the SHA256 checksum (paste result in line below):
#   curl -L https://github.com/rachburgess/Dave/archive/v1.0.1.tar.gz --compressed | shasum -a 256
# Replace the placeholder hash above with the actual output

  sha256 "YOUR_SHA256_HERE"  # Add your computed checksum here

  description {
    system "pip", "install", "-e", "."
  }

  depends_on "openblas"     # Required for numpy/scipy/sympy
  depends_on "py-numpy"     # Core dependency

  optional_dependency "py-pandas"   # Data handling (optional)
  optional_dependency "py-sympy"    # Symbolic math (optional)
  optional_dependency "py-matplotlib"  # Plotting (optional)
end
FORMULA_EOF

echo ""
echo "3. Compute SHA256 checksum on the command line:"
echo "   curl -L https://github.com/rachburgess/Dave/archive/v1.0.1.tar.gz \\"   
echo "        --compressed | shasum -a 256"
echo ""
echo "4. Replace YOUR_SHA256_HERE with the checksum from step 3"
echo "   and paste it into the formula file."
echo ""
echo "5. Stage, commit, check, and push:"
echo ""
echo "   cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb"  
echo "   git add Formula/dave.rb"
echo "   git commit -m 'Add Dave formula: https://github.com/rachburgess/Dave'"
echo "   git push rachburgess"
echo ""
echo "6. (Optional) Audit the formula before submitting:" 
echo "   cd ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb"  
echo "   brew audit dave"
echo ""
echo "Done! Then create a Pull Request on GitHub: https://github.com/Homebrew/homebrew-core/pull/new/main"
