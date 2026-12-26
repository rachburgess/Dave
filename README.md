# Dave

Dave is a command-line calculator with standard and scientific math, symbolic algebra, and optional tools for astronomy, chemistry, biology, meteorology, physiology, and other scientific fields.

## Install from PyPI

```sh
python3 -m pip install calculator-dave
```

The installed package is imported as `dave`:

```python
import dave

print(dave.bmi(70, 1.75))
print(dave.summation("k**2", 1, 5, "k"))
```

If you previously installed the unrelated `dave` package from PyPI, remove it
first with `python3 -m pip uninstall dave`; both distributions would otherwise
install a top-level `dave` module.

This guide starts from a computer or phone with no Python packages installed. Keep Dave's packages in a virtual environment where possible. The platform builds are:

| Platform | Dave file |
| --- | --- |
| macOS | `dave_macos.py` |
| Windows | `dave_windows.py` |
| Linux | `dave_linux.py` |
| Android (Termux) | `dave_android.py` |

Copy the selected file to your device and run the matching instructions below from the folder containing it.

## Install From Homebrew

```sh
brew tap rachburgess/dave
```
If it asks for your password, do not worry. This is just your computer asking for the password, not Dave. Just enter your computer password.

Note: I am having technical difficulties getting the latest version of Dave on Homebrew, so please be patient and I will do my best to fix the problem.


## Install using uv

```sh
uv pip install calculator-dave
```

## Install using Nix

You can install Dave using Nix with either of these methods:

### Method 1: Using the flake (recommended)

```sh
nix profile install .#dave
```

or

```sh
nix profile install github:rachburgess/Dave#dave
```

### Method 2: Using nixpkgs (if already subscribed)

```sh
nix profile install nixpkgs#dave
```

> Note: The nixpkgs version may lag behind the latest release. For the most up-to-date version,
> use Method 1 with the flake.

### Method 3: Using uv with Nix

If you have uv installed, you can also use:

```sh
uv tool install --system calculator-dave
```

## macOS

1. Install Python 3.12 or newer from [python.org](https://www.python.org/downloads/). **Dave 1.0.7 supports Python 3.10 through 3.15, including Python 3.15.3. Optional scientific packages may have separate version limits.**
2. Open Terminal and move to the folder containing `dave_macos.py`.
3. Run Dave. On first launch, it installs any missing core dependencies; optional science packages are installed when needed:
   ```sh
   python3 dave_macos.py
   ```
   If your installed `dave` command still tries to install Matplotlib, it is an
   older copy. Download the current platform script and run it directly with
   `python3 dave_macos.py`; downloading a new script does not replace an
   already installed `dave` command.
   To install packages manually instead:
   ```sh
   python3 -m venv venv
   source venv/bin/activate
   python -m pip install --upgrade pip --upgrade-strategy eager
   pip install -r requirements.txt
   ```

```sh
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip --upgrade-strategy eager
pip install -r requirements.txt
```

### Notes on Package Compatibility

The Dave 1.0.7 wheel and core requirements support Python 3.10 through 3.15,
including Python 3.15.3. Mendeleev-backed element data is available through the
optional `chemistry` extra on Python 3.11 through 3.15. Other scientific packages
are optional and have their own Python and platform support ranges.

### Complete Package List

Dave supports over 150 scientific packages across multiple domains:

The calculator exposes registered package APIs on demand:

```text
scientific_package_names()
scientific_package_api("scipy", path="stats", query="ttest")
scientific_package_call("scipy", "stats.ttest_1samp", [1, 2, 3], popmean=2)
scientific_package_value("numpy", "pi")
```

These commands browse packages, inspect module APIs, call public functions, and
read public values. A package must be installed and meet its own platform,
Python-version, data, and hardware requirements.

The built-in tools also provide more depth in atmospheric science and climate,
ecology, and digital signal processing. Examples include vapor-pressure deficit,
degree days, simplified CO₂ forcing, capture–recapture estimates, predator–prey
simulation, autocorrelation, DFT, convolution, and FIR low-pass filtering. Heat
index and wind chill are empirical weather estimates; CO₂ forcing is a
simplified approximation. See the [National Weather Service heat-index
equation](https://www.weather.gov/ctp/heat), [wind-chill formula](https://www.weather.gov/safety/cold-faqs), and [IPCC radiative-forcing
formula](https://www.ipcc.ch/site/assets/uploads/2018/07/WGI_AR5.Chap_.8_SM.pdf).

## Install from GitHub

Dave 1.0.7 can be installed directly from the tagged source:

```sh
python -m pip install https://github.com/rachburgess/Dave/archive/refs/tags/v1.0.7.tar.gz
```

The source package supports Python 3.10 through 3.15. Python 3.15.2 dependency
resolution was verified against current package releases; Dave contains pure
Python code and is compatible with Python 3.15.3. Optional scientific libraries
may have their own version limits.

**Core Dependencies:**
- `requests`: Web data access
- `numpy`: Numerical computing
- `scipy`: Scientific computing
- `sympy`: Symbolic mathematics
- `rich`: Console formatting and printing
- `pandas`: Data frames
- `yfinance`: Market data
- `deep-translator`: Translation
- `prompt-toolkit` and `Pygments`: Elemental interactive prompt

Plotting is optional. Dave starts without Matplotlib; install it with
`python -m pip install matplotlib` to enable graphing. The package build for
your Python version must be available for plotting to work.

**Optional Chemistry Dependency:**
- `mendeleev`: Element properties and chemical data; install with `pip install 'calculator-dave[chemistry]'`

**Astronomy:**
- `astropy`, `skyfield`, `APLpy`, `astroML`, `astroplan`, `astropy_healpix`, `astropy_iers_data`, `astroquery`, `jplephem`, `poliastro`, `pyerfa`, `pyvo`, `reproject`, `sunpy`

**Biology/Bioinformatics:**
- `biopython`, `anndata`, `biom-format`, `biotite`, `scanpy`, `dendropy`, `msprime`, `pybedtools`, `pysam`, `scikit-bio`, `tskit`

**Machine Learning/Data Science:**
- `scikit-learn`, `statsmodels`, `tensorflow`, `torchmd`, `qutip`, `quantities`, `lmfit`, `xarray`, `altair`, `pyarrow`, `dask-image`, `spglm`

**Physics/Computational Chemistry:**
- `openmm`, `pymatgen`, `mdtraj`, `bioformats`, `nlopt`, `chemicals`, `chemparse`, `gsw`, `fluids`, `equinox`, `diffrax`, `qmsolve`

**Geosciences/Remote Sensing:**
- `GDAL`, `geopandas`, `rasterio`, `earthpy`, `pyproj`, `geojson`, `mapclassify`, `spglib`, `topologicpy`

**Mathematics/Analysis:**
- `mpmath`, `freud-analysis`, `dipy`, `emcee`, `shapely`, `hdmf`, `mdapy`, `nibabel`, `pynwb`, `neurodepry`, `pnm`, `splot`

**Other Tools:**
- `yfinance`, `deep-translator`, `matplotlib-tern-mpltern`, `mpltern`, `striplog-spglib`, `spopt`, `spreg`, `spglm`, `xyztimeseries`, `xyzservices`, `yt`, `momepy`, `movingpandas`, `spint`, `splot`, `PySmeQcd`, `PIMS`, `PubChemPy`, `PuLP`, `PyAVM`, `PyWavelets`, `tobler`, `trx-python`, `welly`, `wellpathpy`

**Note:** Installation will take significant time due to the large number of packages. Consider installing dependencies incrementally and only what you need.

## Linux

1. Install Python 3.12 or newer from your package manager (e.g., `apt install python3 python3-pip`, ensure pip is up-to-date).
2. Move to the folder containing `dave_linux.py`.
3. Run Dave. On first launch, it installs any missing core dependencies; optional science packages are installed when needed:
   ```sh
   python3 dave_linux.py
   ```
   To install packages manually instead:
   ```sh
   python3 -m venv venv
   source venv/bin/activate
   python -m pip install --upgrade pip --upgrade-strategy eager
   pip install -r requirements.txt
   ```

```sh
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip --upgrade-strategy eager
pip install -r requirements.txt
```

### Notes on Package Compatibility

The core calculator dependencies resolve for Python 3.15.3. Dave's much larger
scientific package catalog is optional; install optional packages individually
because each project sets its own Python and platform support range.

## Windows

1. Install Python 3.12 or newer from [python.org](https://www.python.org/downloads/). **Dave 1.0.7 supports Python 3.10 through 3.15, including Python 3.15.3. Optional scientific packages may have separate version limits.**
2. Open Command Prompt or PowerShell and move to the folder containing `dave_windows.py`.
3. Run Dave. On first launch, it installs any missing core dependencies; optional science packages are installed when needed:
   ```powershell
   python dave_windows.py
   ```
   To install packages manually instead:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   python -m pip install --upgrade pip --upgrade-strategy eager
   pip install -r requirements.txt
   ```

```sh
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip --upgrade-strategy eager
pip install -r requirements.txt
```

### Notes on Package Compatibility

The core calculator dependencies resolve for Python 3.15.3. Dave's much larger
scientific package catalog is optional; install optional packages individually
because each project sets its own Python and platform support range.

## Android (Termux)

1. Update Termux package list.
2. Install Python 3: `pkg install python`. **Dave itself supports Python 3.15.3. Use Python 3.14 or earlier only when an optional dependency you need has no compatible Python 3.15 release.**
3. Move to the folder containing `dave_android.py`.
4. Run Dave. On first launch, it installs any missing core dependencies; optional science packages are installed when needed:
   ```sh
   python dave_android.py
   ```
   To install packages manually instead:
   ```sh
   python -m venv venv
   source venv/bin/activate
   python -m pip install --upgrade pip --upgrade-strategy eager
   pip install -r requirements.txt
   ```

```sh
python -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip --upgrade-strategy eager
pip install -r requirements.txt
```

### Android-Specific Compatibility Notes

Dave's core requirements support Python 3.15.3 where Termux provides compatible
wheels. Optional scientific packages may have narrower platform support.

## Troubleshooting

### Package Installation Issues

If you encounter errors during installation:

1. **Update pip**: `python -m pip install --upgrade pip`
2. **Install in correct order**: Install core packages first (numpy, matplotlib), then scientific libraries (scipy, sympy), then optional advanced packages
3. **Python version check**: The Dave 1.1.0 wheel and core requirements support Python 3.10 through 3.15.3. Check optional package compatibility individually; specialized libraries may have narrower ranges.

## Features Overview

Dave supports calculations in multiple scientific domains. Some features require specific optional packages:

- **Math & Physics**: Full suite of mathematical formulas, constants, and operations
- **Astronomy**: Planetary calculations, constellations, space data analysis (requires astropy, skyfield, etc.)
- **Chemistry**: Element properties, molecular formula balancing, chemical reactions (requires mendeleev)
- **Biology**: DNA transcription/translation, amino acid information, organism data (requires biologyns, biopython, etc.)
- **Meteorology**: Weather predictions using OpenMeteo API (requires meteopen or weatherapi)
- **Finance**: Stock analysis and market data (requires yfinance)

### Mathematics Tools

The platform calculator files include geometry and degree/radian trigonometry;
symbolic and numerical calculus; descriptive and inferential statistics;
probability distributions; number theory and rounded base conversion; Boolean
logic, combinatorics, and modular algebra; graph algorithms; and finite
simplicial-complex homology over GF(2). Numerical tools include optimization,
nonlinear equation and ODE solving, SVD, least-squares fitting, and eigenvalue
decomposition. Unit conversion and dimension checks are also available.
Finite symbolic summation is supported with inclusive bounds, for example
`summation("k**2", 1, 5, "k")` returns 55.

Dave also includes a constant catalog covering mathematical, physical,
chemical, reference, and astronomical values. For example,
`scientific_constant("boltzmann_constant")` returns the value, symbol, units,
precision status, and source; `scientific_constants("astronomy")` lists the
astronomical entries. Fundamental physical values follow NIST's
[2022 CODATA recommendations](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf);
nominal astronomical values identify their IAU source in the catalog.

At the calculator prompt, examples include `base_convert_number("0.2", 3, 10, 2)`,
`mean_confidence_interval([4, 5, 6, 5, 7])`,
`graph_shortest_path({"A": {"B": 2}}, "A", "B")`,
`optimize_expression("(x-3)**2", "x", (0, 10))`, and
`unit_convert(100, "cm", "m")`. Further examples appear in each platform file's built-in help.

The calculator help is interactive: type `help` to ask questions repeatedly,
then type `back` to return to the calculator. You can also ask one question
directly, such as `help geometry` or `help convert hex to binary`.


### TI-84-style calculator features

Dave includes a function value table (`function_table`), polynomial, transformed,
logistic, and sinusoidal regression models (`fit_regression`), TVM solving,
loan amortization, and cash-flow IRR (`finance_tvm`, `amortization_schedule`,
`cash_flow_irr`). It also provides paired t-tests, one-way ANOVA, chi-square
independence tests, proportion confidence intervals, distribution PDF/PMF
evaluation, normal and binomial random sampling, and matrix/list conversions.

For example: `function_table("x**2", -2, 2)`,
`fit_regression([1,2,3], [2,4,6], "linear")`,
`amortization_schedule(250000, 0.06, 30)`, and
`finance_tvm("payment", periods=360, annual_rate=0.06, present_value=250000, future_value=0)`.
Finance rates are annual decimals (`0.06` means 6%). Statistical tests,
regressions, and distribution functions require SciPy.

## Elemental

Elemental is Dave's scientific scripting language for `.el` programs. Its
indentation-based syntax is familiar, but Elemental is its own language rather
than a promise of Python compatibility. Install Dave with `python3 -m pip
install calculator-dave`, then type `dave` to start the Elemental prompt. Run a saved program
with `dave program.el`; use `dave calculator` to open the full scientific
calculator interface.

The supported language includes arithmetic, comparisons, short-circuit boolean
operations, variables, collection literals and indexing, comprehensions,
formatted strings, conditionals, `for` and `while` loops, and `match` patterns.
Functions support positional and keyword arguments, defaults, `*args`,
`**kwargs`, closures, decorators, and generators. Classes support methods,
inheritance, and `super()`. Exceptions support `try`/`except`/`else`/`finally`,
custom exception types, and exception chaining. Async functions and `await` are
available with the supported `asyncio` exports. File access is provided by
`open()` and `with` statements; imports are limited to the safe standard
modules exposed by Elemental and nearby `.el` files.

The current language contract and scientific-language design goals are in the
[Elemental language guide](dave/Dave/LANGUAGE.md).

Elemental quantities make units explicit: `distance = quantity(1500, "m")`
creates a measurement, and `distance.to("km")` converts it. Compatible
measurements can be combined with arithmetic; incompatible additions and
conversions report errors. Triple-quoted strings can span lines and contain
quotes, while `\n` inserts a newline inside a regular string.

The calculator's complete scientific function registry is available lazily in
Elemental scripts and the prompt:

```text
import science
print(science.bmi(70, 1.75))
```

The legacy scientific calculator UI remains available as `dave calculator` or
by typing `dave` at the Elemental prompt.
Optional scientific libraries are not installed at startup; a feature reports
an import error if its required package is unavailable. Install the optional
chemistry dependency with `python3 -m pip install 'calculator-dave[chemistry]'`
to enable Mendeleev-backed element properties on Python 3.11 through 3.15.

Elemental is still evolving. In particular, `async for`,
`async with`, async comprehensions, relative imports, and class metaclasses are
not supported. Unsupported syntax or operations are reported with the relevant
source location when available. Run its conformance tests with:

```sh
PYTHONPATH=. python3 -m unittest discover tests
```

### Comparing Data Fits

Use `compare_fits` to fit common models to paired measurements and rank them by corrected Akaike information criterion (AICc). Lower AICc is preferred; the result also includes each model's equation, fitted parameters, RMSE, and R².

```python
compare_fits(
    [1, 2, 3, 4, 5, 6],
    [2.1, 3.9, 6.2, 7.8, 10.1, 12.2],
    ["linear", "quadratic"],
)
```

Available models are `linear`, `quadratic`, `exponential`, and `power`. Omit the model list to compare all four. The power model requires positive x values. AICc requires at least two more measurements than the number of fitted parameters. Dave requires SciPy for this command.

## Reporting Issues

If you encounter issues not covered here, report them with:
- Python version output (`python --version`)
- Full error message (including the line causing the error)
- Which Dave file you're using (macOS, Windows, Linux, Android)
- What features you were trying to use
