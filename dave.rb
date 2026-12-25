class Dave < Formula
  desc "Dave is a command-line calculator with standard and scientific math, symbolic algebra, and tools for astronomy, chemistry, biology, meteorology, physiology, and other scientific fields"
  homepage "https://github.com/rachburgess/Dave"
  url "https://github.com/rachburgess/Dave/archive/refs/tags/v1.0.1.tar.gz"
  git "https://github.com/rachburgess/Dave.git"
  tag "v1.0.1"

  # Optional: Set revision if there are changes to this formula affecting the build
  # revision "your-revision-number"
  # bottle :any

  # Dependencies come from pyproject.toml and requirements.txt

## Core Python packages
  depends_on "python@3.12.."
  depends_on "py-requests"
  depends_on "py-numpy"
  depends_on "py-scipy"
  depends_on "py-sympy"
  depends_on "py-matplotlib"
  depends_on "py-rich"
  depends_on "py-pandas"

  # Optional dependency for Python 3.15+ compatibility - note: Mendeleev is unavailable
  # depends_on "py-mendeleev"

## Scientific libraries (optional for full functionality)
  depends_on "py-deep-translator"
  depends_on "py-yfinance"
  depends_on "py-skylight" only_on :ventura || :sonoma
  depends_on "py-astropy" only_on :ventura || :sonoma
  depends_on "py-astroquery" only_on :ventura || :sonoma
  depends_on "py-bioregistry" only_on :ventura || :sonoma
  depends_on "py-mpmath" only_on :ventura || :sonoma
  depends_on "py-pint" only_on :ventura || :sonoma
  depends_on "py-earthpy" only_on :ventura || :sonoma
  depends_on "py-h5py" only_on :ventura || :sonoma
  depends_on "py-pyarrow" only_on :ventura || :sonoma
  depends_on "py-plotly" only_on :ventura || :sonoma
  depends_on "py-lmfit" only_on :ventura || :sonoma
  depends_on "py-statsmodels" only_on :ventura || :sonoma
  depends_on "py-uncertainties" only_on :ventura || :sonoma
  depends_on "py-xarray" only_on :ventura || :sonoma
  depends_on "py-anndata" only_on :ventura || :sonoma
  depends_on "py-scanpy" only_on :ventura || :sonoma
  depends_on "py-pysam" only_on :ventura || :sonoma
  depends_on "py-dipy" only_on :ventura || :sonoma
  depends_on "py-nibabel" only_on :ventura || :sonoma

## Additional scientific packages (Python < 3.15 for Mendeleev compatibility)
# depends_on "py-bioregistry"

## Installation instructions
def install
  system "pip", "install", "-e", "." if build_path.dirname.to_s != stage.to_s
end

def post_install
  system "pip", "uninstall", "-y", "dave"
  # Skip installation of optional dependencies - user should use python3 -m pip install dave[dev] for dev deps or dave[optional] for optional deps
end

# For Homebrew to handle the package correctly
def install
  return if build_path.dirname.to_s == stage.to_s  # Already installed
  
  system "pip", "install", "-e", "."
  post_install
end
