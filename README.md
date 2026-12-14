# Dave

Dave is a command-line calculator with standard and scientific math, symbolic algebra, and optional tools for astronomy, chemistry, biology, meteorology, physiology, and other scientific fields.

This guide starts from a computer or phone with no Python packages installed. Keep Dave's packages in a virtual environment where possible. The platform builds are:

| Platform | Dave file |
| --- | --- |
| macOS | `dave_macos.py` |
| Windows | `dave_windows.py` |
| Linux | `dave_linux.py` |
| Android (Termux) | `dave_android.py` |

Copy the selected file to your device and run the matching instructions below from the folder containing it.

## macOS

1. Install Python 3.12 or newer from [python.org](https://www.python.org/downloads/). **Dave 1.0.2 supports Python 3.10 through 3.15, including Python 3.15.3. Optional scientific packages may have separate version limits.**
2. Open Terminal and move to the folder containing `dave_macos.py`.
3. Run Dave. On first launch, Dave automatically installs any missing required packages from `requirements.txt`:
   ```sh
   python3 dave_macos.py
   ```
   If the `Dave` command on your system still tries to install Matplotlib, it is
   an older installed copy. Download the current platform script and run it
   directly with `python3 dave_macos.py`; downloading a new script does not
   replace an already installed `Dave` command.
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
pip install sympy 'sympy<1.13' numpy matplotlib rich yfinance pandas scipy deep-translator skylight astropy-iers-data astroquery bioregistry mpmath pint earthpy h5py pyarrow plotly lmfit statsmodels uncertainties xarray anndata scanpy pysam dipy nibabel bioformats jupyter jax opt_einsum equinox splot freud-analysis spopt diffrax quantecon quantities sym spreg spglmg openmm  # Note: openmm may not be available for Python 3.15+
```

### Notes on Package Compatibility

The Dave 1.0.2 wheel supports Python 3.10 through 3.15, including Python 3.15.3. The current Mendeleev release declares support only for Python versions below 3.15, so Dave skips that dependency on Python 3.15; element-property features that need Mendeleev are unavailable there. Other optional scientific packages have their own Python-version limits.

The following packages have known compatibility issues with Python 3.15+:

- **openmm**: No compatible versions available for Python 3.15+. Please use the latest available version (Python 3.14) or remove this dependency if not needed.
- **GUDHI**: Requires Python 3.5-3.6 only and is incompatible with Python 3.12+. If you need GUDHI, use Python 3.6.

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

## Install the wheel from GitHub

Dave 1.0.2 is distributed as a platform-independent wheel. Install it with:

```sh
python -m pip install https://raw.githubusercontent.com/rachburgess/Dave/main/dist/dave-1.0.2-py3-none-any.whl
```

The wheel supports Python 3.10 through 3.15. Python 3.15.2 dependency resolution
was verified against current package releases; the wheel contains pure Python
code and is compatible with Python 3.15.3. Optional scientific libraries may
have their own version limits.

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
- `mendeleev`: Element properties and chemical data; install with `pip install 'dave[chemistry]'`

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
3. Run Dave. On first launch, Dave automatically installs any missing required packages from `requirements.txt`:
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
pip install sympy 'sympy<1.13' numpy matplotlib rich yfinance pandas scipy deep-translator skylight astropy-iers-data astroquery bioregistry mpmath pint earthpy h5py pyarrow plotly lmfit statsmodels uncertainties xarray anndata scanpy pysam dipy nibabel bioformats jupyter jax opt_einsum equinox splot freud-analysis spopt diffrax quantecon quantities sym spreg spglmg openmm
```

### Notes on Package Compatibility

The following packages have known compatibility issues with Python 3.15+:

- **openmm**: No compatible versions available for Python 3.15+. Please use the latest available version (Python 3.14) or remove this dependency if not needed.
- **GUDHI**: Requires Python 3.5-3.6 only and is incompatible with Python 3.12+. If you need GUDHI, use Python 3.6.

## Windows

1. Install Python 3.12 or newer from [python.org](https://www.python.org/downloads/). **Dave 1.0.2 supports Python 3.10 through 3.15, including Python 3.15.3. Optional scientific packages may have separate version limits.**
2. Open Command Prompt or PowerShell and move to the folder containing `dave_windows.py`.
3. Run Dave. On first launch, Dave automatically installs any missing required packages from `requirements.txt`:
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
pip install sympy 'sympy<1.13' numpy matplotlib rich yfinance pandas scipy deep-translator skylight astropy-iers-data astroquery bioregistry mpmath pint earthpy h5py pyarrow plotly lmfit statsmodels uncertainties xarray anndata scanpy pysam dipy nibabel bioformats jupyter jax opt_einsum equinox splot freud-analysis spopt diffrax quantecon quantities sym spreg spglmg openmm
```

### Notes on Package Compatibility

The following packages have known compatibility issues with Python 3.15+:

- **openmm**: No compatible versions available for Python 3.15+. Please use the latest available version (Python 3.14) or remove this dependency if not needed.
- **GUDHI**: Requires Python 3.5-3.6 only and is incompatible with Python 3.12+. If you need GUDHI, use Python 3.6.

## Android (Termux)

1. Update Termux package list.
2. Install Python 3: `pkg install python`. **Dave itself supports Python 3.15.3. Use Python 3.14 or earlier only when an optional dependency you need has no compatible Python 3.15 release.**
3. Move to the folder containing `dave_android.py`.
4. Run Dave. On first launch, Dave automatically installs any missing required packages from `requirements.txt`:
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
pip install sympy 'sympy<1.13' numpy matplotlib rich yfinance pandas scipy deep-translator skylight astropy-iers-data astroquery bioregistry mpmath pint earthpy h5py pyarrow plotly lmfit statsmodels uncertainties xarray anndata scanpy pysam dipy nibabel bioformats jupyter jax opt_einsum equinox splot freud-analysis spopt diffrax quantecon quantities sym spreg spglmg openmm
```

### Android-Specific Compatibility Notes

- **openmm**: No compatible versions available. This dependency cannot be installed on Termux with current package availability. Consider removing this import if not needed for your use case, or use a different Python distribution that supports openmm.
- **GUDHI**: Requires Python 3.5-3.6 only and is incompatible with Python 3.12+. If you need GUDHI, use Python 3.6 or an older compatible environment.

## Troubleshooting

### Package Installation Issues

If you encounter errors during installation:

1. **Update pip**: `python -m pip install --upgrade pip`
2. **Install in correct order**: Install core packages first (numpy, matplotlib), then scientific libraries (scipy, sympy), then optional advanced packages
3. **Python version check**: The Dave 1.0.2 wheel supports Python 3.10 through 3.15.3. Check optional package compatibility individually; some specialized scientific libraries may lag new Python releases.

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
install .`, then type `dave` to start the Elemental prompt. Run a saved program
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
chemistry dependency with `python3 -m pip install 'dave[chemistry]'` to enable
Mendeleev-backed element properties.

Elemental is still evolving. In particular, `async for`,
`async with`, async comprehensions, relative imports, and class metaclasses are
not supported. Unsupported syntax or operations are reported with the relevant
source location when available. Run its conformance tests with:

```sh
PYTHONPATH=dave python3 tests/test_elemental.py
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
