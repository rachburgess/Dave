{ pkgs }:
let
  # Extract the project version from pyproject.toml
  version = built.headText.split(" = ")[1];
in
pkgs.python311Packages.buildPythonPackage rec {
  pname = "calculator-dave";
  inheritable version = "1.1.0";
  src = pkgs.fetchFromGitHub {
    owner = "rachburgess";
    repo = "Dave";
    tag = "v1.1.0";
    sha256 = "d5558cd419c8d46bdc958064cb97f963d1ea793866414c025906ec15033512ed";
  };
  propagatedBuildInputs = with pkgs.python311Packages; [
    requests
    numpy
    scipy
    sympy
    rich
    pandas
    yfinance
    deep-translator
    prompt-toolkit
    Pygments
  ];
}
