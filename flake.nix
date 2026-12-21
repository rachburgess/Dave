{
  description = "Dave scientific command-line calculator";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixos-23.11";
  };

  outputs = inputs @ {
    self@args@: rec {
      packages = inputs.nixpkgs.legacyPackages_x86_64linux // {
        dev = self.nixpkgs.legacyPackages_x86_64linux.dev // {
          dave = self.nixpkgs.legacyPackages_x86_64linux.python311Packages.buildPythonPackage rec {
            pname = "calculator-dave";
            version = "1.0.8";
            src = self.nixpkgs.fetchFromGitHub {
              owner = "rachburgess";
              repo = "Dave";
              tag = "v1.0.8";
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
          };
        };
      };
    };
  };
}
