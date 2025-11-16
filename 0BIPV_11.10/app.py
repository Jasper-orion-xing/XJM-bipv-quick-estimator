"""
BIPV Quick Estimator - Main Streamlit Application
"""

import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
from calc import (
    calculate_dc, calculate_ac, calculate_system_efficiency, 
    calculate_payback, validate_inputs, adjust_poa_by_orientation,
    calculate_orientation_factors
)
from charts import plot_monthly_bar, plot_daily_curves, create_kpi_card_data

# Page configuration
st.set_page_config(
    page_title="BIPV Quick Estimator",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Bilingual strings
LANG = {
    'en': {
        'title': 'BIPV Quick Estimator',
        'subtitle': 'Solar Energy Estimation Tool',
        'city': 'City',
        'tilt_angle': 'Tilt Angle β (°)',
        'azimuth': 'Azimuth (°)',
        'area': 'Effective Area (m²)',
        'module_eff': 'Module Efficiency η',
        'pr': 'System PR',
        'poa_irradiation': 'Annual POA Irradiation (kWh/m²·yr)',
        'electricity_price': 'Electricity Price (HKD/kWh)',
        'capex': 'CAPEX (HKD)',
        'reset': 'Reset to Defaults',
        'reference_ranges': 'Reference Ranges',
        'pr_range': 'PR: 0.60 - 0.75',
        'eff_range': 'η_system: 10% - 15%',
        'validation_errors': 'Validation Errors',
        'validation_warnings': 'Validation Warnings',
        'sensitivity_analysis': 'Sensitivity Analysis',
        'area_sensitivity': 'Area Sensitivity',
        'pr_sensitivity': 'PR Sensitivity',
        'baseline': 'Baseline',
        'sensitivity': 'Sensitivity',
        'disclaimer': 'Illustrative estimation; excludes precise weather/shading/grid rules.',
        'test_case': 'Test Case Validation',
        'expected': 'Expected',
        'actual': 'Actual',
        'test_params': 'Test Parameters: A=20, η=0.18, PR=0.70, H_POA=1500'
    },
    'zh': {
        'title': 'BIPV快速估算器',
        'subtitle': '太阳能发电估算工具',
        'city': '城市',
        'tilt_angle': '倾角 β (°)',
        'azimuth': '朝向 (°)',
        'area': '有效面积 (m²)',
        'module_eff': '组件效率 η',
        'pr': '系统PR',
        'poa_irradiation': '年面外辐照 (kWh/m²·yr)',
        'electricity_price': '电价 (HKD/kWh)',
        'capex': '投资成本 (HKD)',
        'reset': '重置默认值',
        'reference_ranges': '参考范围',
        'pr_range': 'PR: 0.60 - 0.75',
        'eff_range': 'η_system: 10% - 15%',
        'validation_errors': '验证错误',
        'validation_warnings': '验证警告',
        'sensitivity_analysis': '灵敏度分析',
        'area_sensitivity': '面积灵敏度',
        'pr_sensitivity': 'PR灵敏度',
        'baseline': '基准值',
        'sensitivity': '灵敏度',
        'disclaimer': '示意估算；不含精确气象/遮挡/并网规则。',
        'test_case': '测试案例验证',
        'expected': '期望值',
        'actual': '实际值',
        'test_params': '测试参数: A=20, η=0.18, PR=0.70, H_POA=1500'
    }
}

def get_bilingual_text(key):
    """Get bilingual text for display"""
    return f"{LANG['en'][key]} / {LANG['zh'][key]}"

def reset_to_defaults():
    """Reset all session state to default values"""
    st.session_state.tilt_angle = 15
    st.session_state.azimuth = 180
    st.session_state.area = 20
    st.session_state.module_eff = 0.18
    st.session_state.pr = 0.70
    st.session_state.poa_irradiation = 1500
    st.session_state.electricity_price = 1.2
    st.session_state.capex = 60000
    st.session_state.area_sens = 20
    st.session_state.pr_sens = 0.70

def main():
    # Initialize session state
    if 'tilt_angle' not in st.session_state:
        reset_to_defaults()
    
    # Sidebar
    with st.sidebar:
        st.title("☀️ " + get_bilingual_text('title'))
        st.caption(get_bilingual_text('subtitle'))
        
        st.divider()
        
        # Input parameters
        st.subheader("📊 " + get_bilingual_text('city'))
        city = st.text_input("City / 城市", value="Hong Kong / 香港", disabled=True)
        
        st.subheader("🔧 Parameters")
        
        tilt_angle = st.slider(
            get_bilingual_text('tilt_angle'),
            min_value=0, max_value=60, value=st.session_state.tilt_angle,
            key='tilt_angle'
        )
        
        azimuth = st.slider(
            get_bilingual_text('azimuth'),
            min_value=0, max_value=360, value=st.session_state.azimuth,
            key='azimuth'
        )
        
        area = st.number_input(
            get_bilingual_text('area'),
            min_value=1, max_value=1000, value=int(st.session_state.area),
            step=1, key='area'
        )
        
        module_eff = st.slider(
            get_bilingual_text('module_eff'),
            min_value=0.05, max_value=0.40, value=st.session_state.module_eff,
            step=0.01, format="%.2f", key='module_eff'
        )
        
        pr = st.slider(
            get_bilingual_text('pr'),
            min_value=0.30, max_value=0.95, value=st.session_state.pr,
            step=0.01, format="%.2f", key='pr'
        )
        
        poa_irradiation_base = st.number_input(
            get_bilingual_text('poa_irradiation') + " (Base / 基准值)",
            min_value=200, max_value=3000, value=int(st.session_state.poa_irradiation),
            step=50, key='poa_irradiation',
            help="Base POA irradiation for optimal orientation. Actual value will be adjusted by tilt and azimuth."
        )
        
        # Calculate adjusted POA irradiation based on tilt and azimuth
        tilt_factor, azimuth_factor, total_factor = calculate_orientation_factors(tilt_angle, azimuth)
        poa_irradiation = adjust_poa_by_orientation(poa_irradiation_base, tilt_angle, azimuth)
        
        # Display adjusted POA irradiation with adjustment factors
        st.info(f"📊 **Adjusted POA / 调整后POA**: {poa_irradiation:.0f} kWh/m²·yr "
                f"(Base: {poa_irradiation_base:.0f} × Tilt: {tilt_factor:.2f} × Azimuth: {azimuth_factor:.2f} = {total_factor:.2f})")
        
        st.divider()
        
        # Optional parameters
        st.subheader("💰 Financial (Optional)")
        
        electricity_price = st.number_input(
            get_bilingual_text('electricity_price'),
            min_value=0.0, value=float(st.session_state.electricity_price),
            step=0.1, key='electricity_price'
        )
        
        capex = st.number_input(
            get_bilingual_text('capex'),
            min_value=0, value=int(st.session_state.capex),
            step=1000, key='capex'
        )
        
        st.divider()
        
        # Reset button
        if st.button("🔄 " + get_bilingual_text('reset'), type="secondary"):
            reset_to_defaults()
            st.rerun()
    
    # Main content area
    st.title("☀️ " + get_bilingual_text('title'))
    
    # Reference ranges
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"📊 **{get_bilingual_text('reference_ranges')}**\n\n"
                f"• {get_bilingual_text('pr_range')}\n"
                f"• {get_bilingual_text('eff_range')}")
    
    with col2:
        st.info("ℹ️ **Usage Tips**\n\n"
                "• Adjust parameters in sidebar\n"
                "• Charts update automatically\n"
                "• Use sensitivity analysis below")
    
    # Calculations
    try:
        # Core calculations
        e_dc = calculate_dc(poa_irradiation, area, module_eff)
        e_ac = calculate_ac(e_dc, pr)
        eta_system = calculate_system_efficiency(module_eff, pr)
        payback = calculate_payback(e_ac, electricity_price, capex)
        
        # Validation
        validation = validate_inputs(pr, eta_system, area, poa_irradiation)
        
        # Display validation messages
        if validation['errors']:
            st.error(f"❌ **{get_bilingual_text('validation_errors')}**")
            for error in validation['errors']:
                st.error(f"• {error}")
        
        if validation['warnings']:
            st.warning(f"⚠️ **{get_bilingual_text('validation_warnings')}**")
            for warning in validation['warnings']:
                st.warning(f"• {warning}")
        
        # KPI Cards
        st.subheader("📈 Key Performance Indicators")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="Annual AC Energy",
                value=f"{int(e_ac):,} kWh/yr",
                delta=None
            )
        
        with col2:
            color = "normal" if 0.10 <= eta_system <= 0.15 else "off"
            st.metric(
                label="System Efficiency",
                value=f"{eta_system*100:.1f}%",
                delta=None,
                delta_color=color
            )
        
        with col3:
            pr_status = "✅ Normal" if 0.60 <= pr <= 0.75 else "⚠️ Out of Range"
            pr_color = "normal" if 0.60 <= pr <= 0.75 else "off"
            st.metric(
                label="PR Status",
                value=pr_status,
                delta=None,
                delta_color=pr_color
            )
        
        # Optional payback period
        if payback is not None:
            st.metric(
                label="Payback Period",
                value=f"{payback:.1f} years",
                delta=None
            )
        
        # Charts
        st.subheader("📊 Monthly Energy Production")
        monthly_fig = plot_monthly_bar(e_ac, 'en')
        st.pyplot(monthly_fig)
        
        st.subheader("📈 Typical Daily PV vs Load Curves")
        daily_fig = plot_daily_curves('en')
        st.pyplot(daily_fig)
        
        # Sensitivity Analysis
        st.subheader("🔍 " + get_bilingual_text('sensitivity_analysis'))
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**" + get_bilingual_text('area_sensitivity') + "**")
            area_sens = st.slider(
                "Area (m²)", 
                min_value=1, max_value=1000, 
                value=st.session_state.get('area_sens', 20),
                key='area_sens'
            )
            e_ac_sens_area = calculate_ac(calculate_dc(poa_irradiation, area_sens, module_eff), pr)
            st.metric("E_AC (Area)", f"{int(e_ac_sens_area):,} kWh/yr")
        
        with col2:
            st.write("**" + get_bilingual_text('pr_sensitivity') + "**")
            pr_sens = st.slider(
                "PR", 
                min_value=0.50, max_value=0.85, 
                value=st.session_state.get('pr_sens', 0.70),
                step=0.01, key='pr_sens'
            )
            e_ac_sens_pr = calculate_ac(e_dc, pr_sens)
            st.metric("E_AC (PR)", f"{int(e_ac_sens_pr):,} kWh/yr")
        
        # Test case validation (AC-1)
        with st.expander("🧪 " + get_bilingual_text('test_case')):
            st.write(get_bilingual_text('test_params'))
            
            # Expected values for AC-1 test case
            if (area == 20 and module_eff == 0.18 and pr == 0.70 and poa_irradiation == 1500):
                expected_dc = 1500 * 20 * 0.18  # 5400
                expected_ac = expected_dc * 0.70  # 3780
                expected_eta = 0.18 * 0.70  # 0.126
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("E_DC", f"{expected_dc:.0f} kWh/yr", f"{e_dc:.0f} kWh/yr")
                with col2:
                    st.metric("E_AC", f"{expected_ac:.0f} kWh/yr", f"{e_ac:.0f} kWh/yr")
                with col3:
                    st.metric("η_system", f"{expected_eta*100:.1f}%", f"{eta_system*100:.1f}%")
        
        # Footer
        st.divider()
        st.caption("ℹ️ " + get_bilingual_text('disclaimer'))
        
    except Exception as e:
        st.error(f"❌ Calculation error: {str(e)}")
        st.info("Please check your input parameters and try again.")

if __name__ == "__main__":
    main()
