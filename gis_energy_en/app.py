import streamlit as st
import folium
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Tuple
import json

# Import custom modules
from map_utils import KenyaMapGenerator
from economic_analysis import EconomicAnalyzer
from simple_map import SimpleMapDisplay, InteractiveMapHandler

# Page configuration
st.set_page_config(
    page_title="Kenya EV Charging Station Site Selection",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# App title
st.title("🔋 Kenya EV Charging Station Site Selection System")
st.markdown("Analyze optimal locations for EV charging stations utilizing renewable energy")

# Instance initialization
@st.cache_resource
def initialize_components():
    map_gen = KenyaMapGenerator()
    economic_analyzer = EconomicAnalyzer()
    simple_map = SimpleMapDisplay()
    return map_gen, economic_analyzer, simple_map

# Session state initialization
if 'map_generator' not in st.session_state:
    st.session_state.map_generator, st.session_state.economic_analyzer, st.session_state.simple_map = initialize_components()

map_generator = st.session_state.map_generator
economic_analyzer = st.session_state.economic_analyzer
simple_map_display = st.session_state.simple_map

# Sidebar settings
st.sidebar.title("Analysis Options")

# Renewable energy layer selection
st.sidebar.subheader("Display Layers")
st.sidebar.info("✅ Select layers to update the map")
show_solar = st.sidebar.checkbox("Solar Potential", value=False, help="Display suitable areas for solar power generation")
show_wind = st.sidebar.checkbox("Wind Potential", value=False, help="Display suitable areas for wind power generation")
show_geothermal = st.sidebar.checkbox("Geothermal Potential", value=True, help="Display suitable areas for geothermal power generation")
show_biomass = st.sidebar.checkbox("Biomass Potential", value=False, help="Display suitable areas for biomass power generation")
show_infrastructure = st.sidebar.checkbox("Infrastructure", value=True, help="Display major cities and roads")

# Analysis parameters
st.sidebar.subheader("Analysis Parameters")
charging_price = st.sidebar.slider("Charging Price (USD/kWh)", 0.05, 0.30, 0.15, 0.01)
min_roi = st.sidebar.slider("Minimum ROI (%)", 5, 30, 15, 1)

# Performance settings
st.sidebar.subheader("Display Settings")
simple_mode = st.sidebar.checkbox("Simplified Display Mode", value=False, help="Improves map loading speed")

# Cache clear function
if st.sidebar.button("🔄 Clear Cache", help="Reload map and data"):
    # Clear session state
    keys_to_clear = [
        'current_map', 'current_map_state', 'base_map', 'map_initialized', 
        'cached_map', 'cached_map_key', 'energy_data_cached', 'solar_data', 
        'wind_data', 'geothermal_data', 'biomass_data', 'map_click_lat', 'map_click_lon'
    ]
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    st.success("Cache cleared. Map will be regenerated.")
    st.rerun()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🗺️ Geographic Analysis")
    
    # Map generation and display
    st.subheader("Kenya Map")
    
    # Display mode and selected layers
    if simple_mode:
        st.info("🚀 Simplified Display Mode: Fast loading (minimal information display)")
    else:
        # Display selected layers
        active_layers = []
        if show_solar: active_layers.append("Solar")
        if show_wind: active_layers.append("Wind")
        if show_geothermal: active_layers.append("Geothermal")
        if show_biomass: active_layers.append("Biomass")
        if show_infrastructure: active_layers.append("Infrastructure")
        
        if active_layers:
            st.success(f"🗺️ Displaying: {', '.join(active_layers)}")
        else:
            st.warning("⚠️ No layers selected. Please select layers in the sidebar.")
    
    # Map usage instructions
    st.info("💡 **Usage**: Click any point on the map or use the region selection in the sidebar to start detailed analysis")
    
    # Map functionality description
    with st.expander("⚙️ About Map Features"):
        st.markdown("""
        **✨ New Features**:
        - ✅ **Dynamic Layer Switching**: Toggle layers ON/OFF in the sidebar
        - ✅ **Real-time Updates**: Map updates automatically based on selected layers
        - ✅ **Preset Region Selection**: Easy selection from 10 major regions
        - ✅ **Stable Display**: Custom HTML display prevents flickering
        
        **Usage Tips**:
        - Please wait for map updates after layer selection
        - Multiple layers can be selected simultaneously
        - Use "🔄 Clear Cache" if issues occur
        """)
    
    # Map state management (based on layer selection)
    map_state_key = f"map_{show_solar}_{show_wind}_{show_geothermal}_{show_biomass}_{show_infrastructure}_{simple_mode}"
    
    # Generate or update map
    if 'current_map_state' not in st.session_state or st.session_state.current_map_state != map_state_key:
        try:
            with st.spinner("Updating map..."):
                # Create new map
                current_map = map_generator.create_base_map()
                
                # Add layers
                if any([show_solar, show_wind, show_geothermal, show_biomass]):
                    current_map = map_generator.add_renewable_energy_layers(
                        current_map, show_solar, show_wind, show_geothermal, show_biomass
                    )
                
                if show_infrastructure:
                    current_map = map_generator.add_infrastructure_markers(current_map)
                
                # Save to session state
                st.session_state.current_map = current_map
                st.session_state.current_map_state = map_state_key
            
        except Exception as e:
            st.error(f"Error occurred while updating map: {str(e)}")
            # Fallback: basic map
            current_map = folium.Map(
                location=map_generator.KENYA_CENTER,
                zoom_start=6,
                tiles='OpenStreetMap'
            )
            st.session_state.current_map = current_map
            st.session_state.current_map_state = map_state_key
    else:
        # Use cached map
        current_map = st.session_state.current_map
    
    # Map display (new simple display system)
    try:
        # Display map in HTML format
        st.write("**Please wait while the map loads...**")
        map_data = simple_map_display.display_folium_map(current_map, width=700, height=500)
        
        # Also provide area selection UI
        area_selection_data = InteractiveMapHandler.handle_area_selection()
        if area_selection_data['last_clicked'] is not None:
            map_data = area_selection_data
            
    except Exception as e:
        st.error(f"Error occurred while displaying map: {str(e)}")
        st.info("Please use the alternative area selection feature")
        map_data = InteractiveMapHandler.handle_area_selection()
    
with col2:
    st.header("📊 Analysis Results")
    
    # Analysis of selected location
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        st.subheader(f"Selected Point Analysis")
        st.write(f"Latitude: {clicked_lat:.3f}, Longitude: {clicked_lon:.3f}")
        
        # Infrastructure score calculation
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        
        # Score display
        st.metric("Total Infrastructure Score", f"{infra_score['total_score']:.1f}/100")
        
        # Detailed scores
        with st.expander("Detailed Scores"):
            st.write(f"Road Access: {infra_score['road_access']:.1f}/100")
            st.write(f"Population Density: {infra_score['population_density']:.1f}/100")
            st.write(f"Grid Connection: {infra_score['grid_connection']:.1f}/100")
            st.write(f"EV Adoption Potential: {infra_score['ev_adoption']:.1f}/100")
            st.write(f"Logistics Cost: {infra_score['logistics_cost']:.1f}/100")
        
        # EV demand estimation
        demand_analysis = economic_analyzer.estimate_daily_ev_demand(
            clicked_lat, clicked_lon, infra_score
        )
        
        st.metric("Daily Charging Demand", f"{demand_analysis['total_daily_energy_kwh']:.1f} kWh")
        st.metric("Expected Vehicles/Day", f"{demand_analysis['estimated_vehicles_per_day']:.1f} vehicles")
    
    else:
        st.subheader("Candidate Site Statistics")
        st.info("Click a point on the map to display detailed analysis")

# Bottom area
st.header("🔍 Detailed Analysis")

# Tab setup
tab1, tab2, tab3, tab4 = st.tabs([
    "Renewable Energy Resources",
    "Economic & Infrastructure Analysis", 
    "Demand & Supply Balance",
    "Cost & Revenue Analysis"
])

with tab1:
    st.subheader("Renewable Energy Potential")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # Get potential data for each energy source (cached in session state)
        if 'energy_data_cached' not in st.session_state:
            with st.spinner("Generating energy data..."):
                st.session_state.solar_data = map_generator.generate_solar_potential_data()
                st.session_state.wind_data = map_generator.generate_wind_potential_data()
                st.session_state.geothermal_data = map_generator.generate_geothermal_potential_data()
                st.session_state.biomass_data = map_generator.generate_biomass_potential_data()
                st.session_state.energy_data_cached = True
        
        solar_data = st.session_state.solar_data
        wind_data = st.session_state.wind_data
        geothermal_data = st.session_state.geothermal_data
        biomass_data = st.session_state.biomass_data
        
        # Get nearest data point to selected location
        def get_nearest_point(data_df, target_lat, target_lon):
            data_df['distance'] = np.sqrt((data_df['lat'] - target_lat)**2 + 
                                        (data_df['lon'] - target_lon)**2)
            return data_df.loc[data_df['distance'].idxmin()]
        
        col1_tab1, col2_tab1 = st.columns(2)
        
        with col1_tab1:
            if not solar_data.empty:
                nearest_solar = get_nearest_point(solar_data, clicked_lat, clicked_lon)
                st.metric("Solar Potential", 
                         f"{nearest_solar['solar_potential']:.1f}%",
                         f"{nearest_solar['solar_irradiance']:.1f} kWh/m²/day")
            
            if not geothermal_data.empty:
                nearest_geothermal = get_nearest_point(geothermal_data, clicked_lat, clicked_lon)
                st.metric("Geothermal Potential", 
                         f"{nearest_geothermal['geothermal_potential']:.1f}%",
                         f"{nearest_geothermal['temperature']:.0f}°C")
        
        with col2_tab1:
            if not wind_data.empty:
                nearest_wind = get_nearest_point(wind_data, clicked_lat, clicked_lon)
                st.metric("Wind Potential", 
                         f"{nearest_wind['wind_potential']:.1f}%",
                         f"{nearest_wind['wind_speed']:.1f} m/s")
            
            if not biomass_data.empty:
                nearest_biomass = get_nearest_point(biomass_data, clicked_lat, clicked_lon)
                st.metric("Biomass Potential", 
                         f"{nearest_biomass['biomass_potential']:.1f}%",
                         f"{nearest_biomass['biomass_yield']:.1f} tons/ha/year")
        
        # Energy potential visualization
        potential_data = {
            'Solar': nearest_solar['solar_potential'] if not solar_data.empty else 0,
            'Wind': nearest_wind['wind_potential'] if not wind_data.empty else 0,
            'Geothermal': nearest_geothermal['geothermal_potential'] if not geothermal_data.empty else 0,
            'Biomass': nearest_biomass['biomass_potential'] if not biomass_data.empty else 0
        }
        
        fig_potential = px.bar(
            x=list(potential_data.keys()), 
            y=list(potential_data.values()),
            title="Renewable Energy Potential Comparison",
            labels={'x': 'Energy Source', 'y': 'Potential (%)'}
        )
        st.plotly_chart(fig_potential, use_container_width=True)
    
    else:
        st.info("Click a point on the map to display detailed renewable energy potential")

with tab2:
    st.subheader("Economic & Infrastructure")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # Detailed infrastructure score analysis
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        
        # Radar chart
        categories = ['Road Access', 'Population Density', 'Grid Connection', 'EV Adoption Potential', 'Logistics Cost']
        values = [
            infra_score['road_access'],
            infra_score['population_density'],
            infra_score['grid_connection'],
            infra_score['ev_adoption'],
            infra_score['logistics_cost']
        ]
        
        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=values,
            theta=categories,
            fill='toself',
            name='Infrastructure Score'
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title="Infrastructure Evaluation"
        )
        st.plotly_chart(fig_radar, use_container_width=True)
        
        # Detailed explanation
        st.subheader("Evaluation Criteria")
        st.markdown("""
        - **Road Access**: Logistics convenience based on distance to major cities
        - **Population Density**: Population distribution affecting EV charging demand
        - **Grid Connection**: Integration potential with existing power infrastructure
        - **EV Adoption Potential**: Demand prediction based on economic level and urbanization
        - **Logistics Cost**: Cost efficiency for equipment transport and maintenance
        """)
    
    else:
        st.info("Click a point on the map to display infrastructure analysis")

with tab3:
    st.subheader("Power Demand and Supply Balance")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # Demand estimation
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        demand_analysis = economic_analyzer.estimate_daily_ev_demand(clicked_lat, clicked_lon, infra_score)
        
        # Capacity settings
        st.subheader("Equipment Capacity Settings")
        col1_cap, col2_cap = st.columns(2)
        
        with col1_cap:
            solar_capacity = st.number_input("Solar Capacity (kW)", 0, 1000, 100, 10, key="solar_cap")
            wind_capacity = st.number_input("Wind Capacity (kW)", 0, 500, 50, 10, key="wind_cap")
        
        with col2_cap:
            geothermal_capacity = st.number_input("Geothermal Capacity (kW)", 0, 200, 0, 10, key="geo_cap")
            biomass_capacity = st.number_input("Biomass Capacity (kW)", 0, 300, 0, 10, key="bio_cap")
        
        # Save capacity to session state (for use in other tabs)
        st.session_state.solar_capacity = solar_capacity
        st.session_state.wind_capacity = wind_capacity
        st.session_state.geothermal_capacity = geothermal_capacity
        st.session_state.biomass_capacity = biomass_capacity
        
        renewable_capacity = {
            'solar': solar_capacity,
            'wind': wind_capacity,
            'geothermal': geothermal_capacity,
            'biomass': biomass_capacity
        }
        
        # Demand-supply balance analysis
        balance_analysis = economic_analyzer.calculate_demand_supply_balance(
            clicked_lat, clicked_lon, renewable_capacity, 
            demand_analysis['total_daily_energy_kwh']
        )
        
        # Display results
        col1_balance, col2_balance = st.columns(2)
        
        with col1_balance:
            st.metric("Annual Generation", f"{balance_analysis['total_generation_kwh_year']:,.0f} kWh")
            st.metric("Annual Demand", f"{balance_analysis['annual_demand_kwh_year']:,.0f} kWh")
        
        with col2_balance:
            supply_ratio_color = "normal"
            if balance_analysis['supply_ratio'] > 1.2:
                supply_ratio_color = "inverse"
            elif balance_analysis['supply_ratio'] < 0.8:
                supply_ratio_color = "off"
            
            st.metric("Supply Adequacy Ratio", f"{balance_analysis['supply_ratio']:.2f}",
                     delta_color=supply_ratio_color)
            st.metric("Recommended Battery Capacity", f"{balance_analysis['required_battery_kwh']:.0f} kWh")
        
        # Generation breakdown
        if balance_analysis['generation_breakdown']:
            breakdown_df = pd.DataFrame(
                list(balance_analysis['generation_breakdown'].items()),
                columns=['Energy Source', 'Annual Generation (kWh)']
            )
            
            fig_breakdown = px.pie(
                breakdown_df, 
                values='Annual Generation (kWh)', 
                names='Energy Source',
                title="Generation Breakdown"
            )
            st.plotly_chart(fig_breakdown, use_container_width=True)
    
    else:
        st.info("Click a point on the map to display demand-supply balance analysis")

with tab4:
    st.subheader("Investment Profitability Analysis")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # Use capacity settings from previous tab
        renewable_capacity = {
            'solar': st.session_state.get('solar_capacity', 100),
            'wind': st.session_state.get('wind_capacity', 50),
            'geothermal': st.session_state.get('geothermal_capacity', 0),
            'biomass': st.session_state.get('biomass_capacity', 0)
        }
        
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        demand_analysis = economic_analyzer.estimate_daily_ev_demand(clicked_lat, clicked_lon, infra_score)
        balance_analysis = economic_analyzer.calculate_demand_supply_balance(
            clicked_lat, clicked_lon, renewable_capacity, 
            demand_analysis['total_daily_energy_kwh']
        )
        
        # Economic calculation
        economics = economic_analyzer.calculate_economics(
            renewable_capacity, 
            balance_analysis['required_battery_kwh'],
            balance_analysis['annual_demand_kwh_year'],
            charging_price
        )
        
        # Display investment indicators
        col1_econ, col2_econ = st.columns(2)
        
        with col1_econ:
            st.metric("Initial Investment", f"${economics['total_capex_usd']:,.0f}")
            st.metric("Annual Operating Cost", f"${economics['annual_opex_usd']:,.0f}")
            st.metric("Annual Revenue", f"${economics['annual_revenue_usd']:,.0f}")
        
        with col2_econ:
            st.metric("Annual Profit", f"${economics['annual_profit_usd']:,.0f}")
            
            payback_color = "normal"
            if economics['payback_period_years'] > 10:
                payback_color = "off"
            elif economics['payback_period_years'] < 5:
                payback_color = "inverse"
            
            st.metric("Payback Period", f"{economics['payback_period_years']:.1f} years",
                     delta_color=payback_color)
            
            roi_color = "normal"
            if economics['roi_10_years_percent'] < 50:
                roi_color = "off"
            elif economics['roi_10_years_percent'] > 100:
                roi_color = "inverse"
            
            st.metric("10-Year ROI", f"{economics['roi_10_years_percent']:.1f}%",
                     delta_color=roi_color)
        
        # LCOE
        st.metric("LCOE (Levelized Cost of Electricity)", f"${economics['lcoe_usd_per_kwh']:.3f}/kWh")
        
        # Cash flow forecast
        st.subheader("Cash Flow Forecast (10 Years)")
        
        years = list(range(1, 11))
        cumulative_cashflow = []
        annual_profit = economics['annual_profit_usd']
        initial_investment = -economics['total_capex_usd']
        
        cumulative = initial_investment
        for year in years:
            cumulative += annual_profit
            cumulative_cashflow.append(cumulative)
        
        cashflow_df = pd.DataFrame({
            'Year': years,
            'Cumulative Cash Flow': cumulative_cashflow
        })
        
        fig_cashflow = px.line(
            cashflow_df, 
            x='Year', 
            y='Cumulative Cash Flow',
            title="Cumulative Cash Flow Forecast",
            labels={'Cumulative Cash Flow': 'USD'}
        )
        fig_cashflow.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig_cashflow, use_container_width=True)
        
        # Investment decision
        if economics['roi_10_years_percent'] >= min_roi and economics['payback_period_years'] <= 8:
            st.success("✅ Recommended Investment Site: Meets ROI and payback period criteria")
        else:
            st.warning("⚠️ Investment Requires Review: Does not meet set profitability criteria")
    
    else:
        st.info("Click a point on the map to display investment profitability analysis")

if __name__ == "__main__":
    st.write("Application has started. Please begin your analysis.")