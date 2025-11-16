"""
Core calculation functions for BIPV Quick Estimator
"""
import numpy as np

# Monthly distribution coefficients (sum = 1.0)
MONTHLY_DISTRIBUTION = [0.07, 0.07, 0.08, 0.09, 0.10, 0.11, 0.11, 0.11, 0.09, 0.07, 0.06, 0.04]

def calculate_orientation_factors(tilt_angle, azimuth, latitude=22.3):
    """
    Calculate adjustment factors for tilt angle and azimuth orientation.
    
    Args:
        tilt_angle (float): Tilt angle in degrees (0-60)
        azimuth (float): Azimuth angle in degrees (0-360, 180 = South)
        latitude (float): Location latitude in degrees (default 22.3 for Hong Kong)
    
    Returns:
        tuple: (tilt_factor, azimuth_factor, total_factor)
    """
    # Optimal tilt angle is approximately equal to latitude for maximum annual yield
    optimal_tilt = latitude
    
    # Calculate tilt angle adjustment factor
    # For tilt angles close to optimal, factor is near 1.0
    # For very low or high angles, factor decreases
    tilt_diff = abs(tilt_angle - optimal_tilt)
    # Use cosine-like function: factor decreases as deviation increases
    # Maximum reduction of ~30% for extreme angles
    tilt_factor = 1.0 - 0.3 * (tilt_diff / 60.0) ** 1.5
    tilt_factor = max(0.7, min(1.0, tilt_factor))  # Limit between 0.7 and 1.0
    
    # Calculate azimuth adjustment factor
    # Optimal azimuth is 180° (South) in Northern Hemisphere
    optimal_azimuth = 180.0
    azimuth_diff = min(abs(azimuth - optimal_azimuth), 360 - abs(azimuth - optimal_azimuth))
    # Convert to radians for cosine calculation
    azimuth_rad = np.radians(azimuth_diff)
    # Use cosine function: factor is 1.0 at 180°, decreases as deviation increases
    # Maximum reduction of ~40% for due North (0° or 360°)
    azimuth_factor = 0.6 + 0.4 * np.cos(azimuth_rad)
    azimuth_factor = max(0.6, min(1.0, azimuth_factor))  # Limit between 0.6 and 1.0
    
    total_factor = tilt_factor * azimuth_factor
    return tilt_factor, azimuth_factor, total_factor

def adjust_poa_by_orientation(h_poa_base, tilt_angle, azimuth, latitude=22.3):
    """
    Adjust POA irradiation based on tilt angle and azimuth orientation.
    This is a simplified model for educational purposes.
    
    Args:
        h_poa_base (float): Base POA irradiation (kWh/m²·yr) - typically for optimal orientation
        tilt_angle (float): Tilt angle in degrees (0-60)
        azimuth (float): Azimuth angle in degrees (0-360, 180 = South)
        latitude (float): Location latitude in degrees (default 22.3 for Hong Kong)
    
    Returns:
        float: Adjusted POA irradiation (kWh/m²·yr)
    """
    tilt_factor, azimuth_factor, total_factor = calculate_orientation_factors(tilt_angle, azimuth, latitude)
    h_poa_adjusted = h_poa_base * total_factor
    return h_poa_adjusted

def calculate_dc(h_poa, area, eta_module):
    """
    Calculate annual DC energy production
    
    Args:
        h_poa (float): Annual POA irradiation (kWh/m²·yr)
        area (float): Effective area (m²)
        eta_module (float): Module efficiency (0-1)
    
    Returns:
        float: Annual DC energy (kWh/yr)
    """
    return h_poa * area * eta_module

def calculate_ac(e_dc, pr):
    """
    Calculate annual AC energy production
    
    Args:
        e_dc (float): Annual DC energy (kWh/yr)
        pr (float): Performance ratio (0-1)
    
    Returns:
        float: Annual AC energy (kWh/yr)
    """
    return e_dc * pr

def calculate_system_efficiency(eta_module, pr):
    """
    Calculate system efficiency
    
    Args:
        eta_module (float): Module efficiency (0-1)
        pr (float): Performance ratio (0-1)
    
    Returns:
        float: System efficiency (0-1)
    """
    return eta_module * pr

def calculate_payback(e_ac, electricity_price, capex):
    """
    Calculate static payback period (optional)
    
    Args:
        e_ac (float): Annual AC energy (kWh/yr)
        electricity_price (float): Electricity price (HKD/kWh)
        capex (float): Capital expenditure (HKD)
    
    Returns:
        float or None: Payback period in years, or None if inputs missing
    """
    if electricity_price is None or capex is None or electricity_price <= 0 or capex <= 0:
        return None
    
    annual_savings = e_ac * electricity_price
    if annual_savings <= 0:
        return None
    
    return capex / annual_savings

def validate_inputs(pr, eta_system, area, h_poa):
    """
    Validate input parameters and return validation messages
    
    Args:
        pr (float): Performance ratio (0-1)
        eta_system (float): System efficiency (0-1)
        area (float): Effective area (m²)
        h_poa (float): Annual POA irradiation (kWh/m²·yr)
    
    Returns:
        dict: Validation messages with keys 'errors' and 'warnings'
    """
    messages = {'errors': [], 'warnings': []}
    
    # Blocking errors
    if area <= 0:
        messages['errors'].append("Area must be greater than 0")
    
    if h_poa <= 0:
        messages['errors'].append("POA irradiation must be greater than 0")
    
    # Warnings for out-of-range values
    if pr < 0.60 or pr > 0.75:
        messages['warnings'].append("PR outside common range (0.60-0.75)")
    
    if eta_system < 0.10 or eta_system > 0.15:
        messages['warnings'].append("System efficiency outside common range (10-15%)")
    
    return messages

def get_monthly_distribution():
    """
    Get monthly distribution coefficients
    
    Returns:
        list: 12 coefficients for monthly energy distribution
    """
    return MONTHLY_DISTRIBUTION.copy()
