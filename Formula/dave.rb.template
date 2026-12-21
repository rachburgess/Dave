# This is a formula template. Replace 'rachborgess' with your actual GitHub username below.
# Copy this file from Dave repository to ~/Library/Taps/homebrew/homebrew-core/Formula/ as: dave.rb

class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra"
  homepage "https://github.com/rachburgess/Dave"

# Replace the URL below with YOUR GitHub username!
# Download the URL to see its SHA256: 
#   curl -L URL --compressed | shasum -a 256
  
  url "https://github.com/rachborgess/Dave/archive/v1.0.8.tar.gz"

  # ADD SHA256 AFTER DOWNLOADING THE TARBALL
  # Example: sha256 "abc123...your-sha-hash-here..."

  depends_on "openblas"    # Required dependency for core scientific packages
  depends_on "py-numpy"    # Core Python package

  optional_dependency "py-pandas"   # Optional data handling
  optional_dependency "py-sympy"    # Optional symbolic math
  optional_dependency "py-matplotlib"  # Optional plotting
end

# To submit:
# 1. Download tarball and compute SHA256 checksum
# 2. Replace URL with your GitHub username 
# 3. Replace the placeholder sha256 line with actual hash
# 4. Copy to ~/Library/Taps/homebrew/homebrew-core/Formula/dave.rb
# 5. git add Formula/dave.rb, commit, push
