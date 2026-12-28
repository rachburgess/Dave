# This is a formula template. Replace 'rachborgess' with your actual GitHub username below.
# Copy this file from Dave repository to ~/Library/Taps/homebrew/homebrew-core/Formula/ as: dave.rb

class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra (v1.1.1)"
  homepage "https://github.com/rachburgess/Dave"

# Replace the URL below with YOUR GitHub username!
# Download the URL to see its SHA256: 
#   curl -L URL --compressed | shasum -a 256
  
  url "https://pypi.org/project/calculator-dave/"

    sha256 "32ed63159c77e21ee19ca1b9aa3213ccf0218eb59539560b132a8e68ef0e18ea"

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
