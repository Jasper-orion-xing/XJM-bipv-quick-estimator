"""
Chart generation functions for BIPV Quick Estimator
"""

import matplotlib.pyplot as plt
import numpy as np
from calc import get_monthly_distribution

# Bilingual labels
LANG = {
    'en': {
        'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'monthly_title': 'Monthly Energy Production',
        'monthly_ylabel': 'Energy (kWh)',
        'daily_title': 'Typical Daily PV vs Load Curves',
        'daily_xlabel': 'Hour of Day',
        'daily_ylabel': 'Normalized Power',
        'pv_label': 'PV Generation',
        'load_label': 'Load Profile',
        'annotation': 'Illustrative curves - shows midday peak shaving',
        'kpi_annual': 'Annual AC Energy',
        'kpi_efficiency': 'System Efficiency',
        'kpi_pr_status': 'PR Status'
    },
    'zh': {
        'months': ['1月', '2月', '3月', '4月', '5月', '6月',
                  '7月', '8月', '9月', '10月', '11月', '12月'],
        'monthly_title': '月度发电量',
        'monthly_ylabel': '发电量 (kWh)',
        'daily_title': '典型日光伏与负荷曲线对比',
        'daily_xlabel': '小时',
        'daily_ylabel': '标准化功率',
        'pv_label': '光伏发电',
        'load_label': '负荷曲线',
        'annotation': '示意曲线 - 突出中午削峰效果',
        'kpi_annual': '年交流发电量',
        'kpi_efficiency': '系统效率',
        'kpi_pr_status': 'PR状态'
    }
}

def plot_monthly_bar(e_ac_annual, lang='en'):
    """
    Create monthly energy production bar chart
    
    Args:
        e_ac_annual (float): Annual AC energy (kWh/yr)
        lang (str): Language ('en' or 'zh')
    
    Returns:
        matplotlib.figure.Figure: Monthly bar chart
    """
    # Get monthly distribution
    monthly_coeffs = get_monthly_distribution()
    monthly_energy = [e_ac_annual * coeff for coeff in monthly_coeffs]
    
    # Create figure
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Create bar chart
    bars = ax.bar(range(12), monthly_energy, color='skyblue', edgecolor='navy', alpha=0.7)
    
    # Customize chart
    ax.set_xlabel('Month', fontsize=12)
    ax.set_ylabel(LANG[lang]['monthly_ylabel'], fontsize=12)
    ax.set_title(LANG[lang]['monthly_title'], fontsize=14, fontweight='bold')
    
    # Set month labels
    ax.set_xticks(range(12))
    ax.set_xticklabels(LANG[lang]['months'], rotation=45)
    
    # Add value labels on bars
    for i, (bar, value) in enumerate(zip(bars, monthly_energy)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + height*0.01,
                f'{value:.0f}', ha='center', va='bottom', fontsize=9)
    
    # Grid
    ax.grid(True, alpha=0.3)
    ax.set_axisbelow(True)
    
    # Layout
    plt.tight_layout()
    
    return fig

def plot_daily_curves(lang='en'):
    """
    Create typical daily PV vs Load curves comparison
    
    Args:
        lang (str): Language ('en' or 'zh')
    
    Returns:
        matplotlib.figure.Figure: Daily curves chart
    """
    # Time array (0-24 hours)
    hours = np.linspace(0, 24, 100)
    
    # PV curve: smooth bell curve peaking at noon
    # Using sine-based function for smooth curve
    pv_curve = np.sin(np.pi * (hours - 6) / 12) ** 2
    pv_curve = np.where((hours >= 6) & (hours <= 18), pv_curve, 0)
    
    # Load curve: double-peak pattern (morning/evening)
    # Morning peak around 8-9 AM, evening peak around 6-8 PM
    load_curve = (
        0.3 * np.exp(-((hours - 8.5) / 1.5) ** 2) +  # Morning peak
        0.7 * np.exp(-((hours - 19) / 2) ** 2) +     # Evening peak
        0.2 * np.exp(-((hours - 12) / 3) ** 2)       # Midday base load
    )
    load_curve = np.clip(load_curve, 0, 1)
    
    # Create figure
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot curves
    ax.plot(hours, pv_curve, 'b-', linewidth=2, label=LANG[lang]['pv_label'], alpha=0.8)
    ax.plot(hours, load_curve, 'r-', linewidth=2, label=LANG[lang]['load_label'], alpha=0.8)
    
    # Fill areas
    ax.fill_between(hours, 0, pv_curve, alpha=0.3, color='blue')
    ax.fill_between(hours, 0, load_curve, alpha=0.3, color='red')
    
    # Customize chart
    ax.set_xlabel(LANG[lang]['daily_xlabel'], fontsize=12)
    ax.set_ylabel(LANG[lang]['daily_ylabel'], fontsize=12)
    ax.set_title(LANG[lang]['daily_title'], fontsize=14, fontweight='bold')
    
    # Set axis limits and ticks
    ax.set_xlim(0, 24)
    ax.set_ylim(0, 1.1)
    ax.set_xticks(range(0, 25, 2))
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    
    # Grid
    ax.grid(True, alpha=0.3)
    ax.set_axisbelow(True)
    
    # Legend
    ax.legend(loc='upper right', fontsize=11)
    
    # Add annotation
    ax.annotate(LANG[lang]['annotation'], 
                xy=(12, 0.5), xytext=(12, 0.8),
                ha='center', fontsize=10, style='italic',
                bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7),
                arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    # Layout
    plt.tight_layout()
    
    return fig

def create_kpi_card_data(e_ac, eta_system, pr, validation_status):
    """
    Create formatted data for KPI display
    
    Args:
        e_ac (float): Annual AC energy (kWh/yr)
        eta_system (float): System efficiency (0-1)
        pr (float): Performance ratio (0-1)
        validation_status (dict): Validation messages
    
    Returns:
        dict: Formatted KPI data
    """
    # Determine PR status color
    pr_status = "✅ Normal" if 0.60 <= pr <= 0.75 else "⚠️ Out of Range"
    pr_color = "normal" if 0.60 <= pr <= 0.75 else "off"
    
    # Determine efficiency status
    eff_status = "✅ Normal" if 0.10 <= eta_system <= 0.15 else "⚠️ Unusual"
    eff_color = "normal" if 0.10 <= eta_system <= 0.15 else "off"
    
    return {
        'annual_energy': {
            'value': int(e_ac),
            'label': 'Annual AC Energy (kWh/yr)',
            'delta': None
        },
        'system_efficiency': {
            'value': f"{eta_system*100:.1f}%",
            'label': 'System Efficiency',
            'delta': None,
            'color': eff_color
        },
        'pr_status': {
            'value': pr_status,
            'label': 'PR Status',
            'delta': None,
            'color': pr_color
        }
    }
