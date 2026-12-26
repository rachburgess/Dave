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

## Reporting Issues

If you encounter issues not covered here, report them with:
- Python version output (`python --version`)
- Full error message (including the line causing the error)
- What features you were trying to use
