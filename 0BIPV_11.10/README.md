# BIPV Quick Estimator

A minimal single-page web application for classroom BIPV solar energy estimation with real-time calculations, KPI display, and sensitivity analysis.

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   streamlit run app.py
   ```

3. **Open in browser:**
   Navigate to `http://localhost:8501`

## Default Parameters

| Parameter | Default Value | Range |
|-----------|---------------|-------|
| City | Hong Kong | Placeholder |
| Tilt Angle β | 15° | 0-60° |
| Azimuth | 180° (South) | 0-360° |
| Effective Area A | 20 m² | 1-1000 m² |
| Module Efficiency η | 0.18 | 0.05-0.40 |
| System PR | 0.70 | 0.30-0.95 |
| Annual POA Irradiation | 1500 kWh/m²·yr | 200-3000 kWh/m²·yr |
| Electricity Price | 1.2 HKD/kWh | Optional |
| CAPEX | 60000 HKD | Optional |

## Core Formulas

### 1. Annual DC Energy
```
E_DC = H_POA × A × η_module (kWh/yr)
```

### 2. Annual AC Energy
```
E_AC = E_DC × PR (kWh/yr)
```

### 3. System Efficiency
```
η_system = η_module × PR (0-1)
```

### 4. Payback Period (Optional)
```
Payback = CAPEX / (E_AC × Electricity_Price) (years)
```

## Validation Rules

- **PR Range**: 0.60-0.75 (warning if outside)
- **System Efficiency**: 10-15% (warning if outside)
- **Area**: Must be > 0 (error if ≤ 0)
- **POA Irradiation**: Must be > 0 (error if ≤ 0)

## Test Case Validation (AC-1)

**Input Parameters:**
- A = 20 m²
- η_module = 0.18
- PR = 0.70
- H_POA = 1500 kWh/m²·yr

**Expected Results:**
- E_DC = 1500 × 20 × 0.18 = 5400 kWh/yr
- E_AC = 5400 × 0.70 = 3780 kWh/yr
- η_system = 0.18 × 0.70 = 12.6%

## Features

- **Real-time Calculations**: Updates automatically on parameter change
- **Monthly Distribution**: Uses empirical coefficients for seasonal variation
- **Daily Curves**: Illustrative PV vs Load comparison showing peak shaving
- **Sensitivity Analysis**: Independent sliders for Area and PR
- **Bilingual Support**: English/Chinese labels throughout
- **Validation**: Input range checking with warnings/errors
- **Test Case**: Built-in AC-1 validation example

## Monthly Distribution Coefficients

```
[0.07, 0.07, 0.08, 0.09, 0.10, 0.11, 0.11, 0.11, 0.09, 0.07, 0.06, 0.04]
```
(Sum = 1.0, representing Jan-Dec distribution)

## Limitations & Scope

- **Illustrative Only**: Excludes precise weather modeling, shading analysis, and grid connection rules
- **Static Calculations**: No real-time weather data integration
- **Simplified Model**: Basic efficiency and PR assumptions
- **Classroom Demo**: Designed for educational presentation, not commercial use

## File Structure

```
/Users/sky/BIPV/
├── app.py              # Main Streamlit application
├── calc.py             # Core calculation functions
├── charts.py           # Chart generation (matplotlib)
├── requirements.txt    # Python dependencies
└── README.md          # This documentation
```

## Performance Targets

- **Startup**: ≤ 5 seconds (localhost)
- **Update Latency**: ≤ 300ms for KPI and charts
- **Demo Flow**: ≤ 3 minutes for complete demonstration
- **Offline**: No external API dependencies

## Troubleshooting

- **White Screen**: Check that all dependencies are installed
- **Calculation Errors**: Verify input parameters are within valid ranges
- **Chart Issues**: Ensure matplotlib backend is properly configured
- **Slow Updates**: Reduce chart complexity or check system resources

## Screenshots

*Screenshots will be added after first successful run*

## Video Demo

*30-60 second operation video will be recorded after implementation*
