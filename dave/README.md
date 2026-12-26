# Dave 1.1.0 - Scientific Command-Line Calculator

## Version 1.1.0

Dave is a command-line calculator with standard and scientific math, symbolic algebra, and optional tools for astronomy, chemistry, biology, meteorology, physiology, and other scientific fields.

### New in 1.1.0

#### Statistics
- `skewness()` - Third standardized moment
- `kurtosis()` - Excess kurtosis (4th standardized moment - 3)
- `median_absolute_deviation()` - MAD robust scatter measure
- `percentiles()` - Custom percentiles with interpolation
- `mode()` - Most frequent value
- `frequency_distribution()` - Histogram data
- `descriptive_statistics()` - Full statistics dictionary

### Matrix Decompositions
- `matrix_qr()` - QR decomposition (Gram-Schmidt process)
- `matrix_svd_economy()` - Economic SVD (returns U, singular values, Vh)

### Astronomy Basics
- `planet_data(planet_name)` - Planet data: mass, radius, surface gravity
- `orbital_period(semi_major_axis_au, central_mass_kg)` - Orbital period in days (Kepler's 3rd law)

### Utility Functions
- `moving_median(values, window_size)` - Moving median over sliding window
- `root_mean_square(values)` - RMS calculation
- `coefficient_of_variation(values)` - CV = std/mean
- `geometric_mean(values)` - Positive values only
- `harmonic_mean(values)` - No zero values allowed

### Usage Example

```python
import dave

# Statistics
dave.skewness([1, 2, 3, 4, 5])
dave.kurtosis([1, 2, 3, 4, 5, 6, 7, 8])
dave.descriptive_statistics([1, 2, 3, 4, 5])

# Matrix
Q, R = dave.matrix_qr([[1, 0], [0, 1]])
U, s, Vh = dave.matrix_svd_economy([[1, 0], [0, 1]])

# Astronomy
dave.planet_data('earth')
dave.orbital_period(1.0)

# Utilities
dave.moving_median([1, 2, 3, 4, 5, 6], 3)
dave.root_mean_square([1, 2, 3, 4])
