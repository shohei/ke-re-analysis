# Kenya EV Charging Station Site Selection System

## Overview

This application is a GIS-based analysis tool for selecting optimal candidate sites for electric vehicle (EV) charging stations in Kenya. It supports site evaluation for standalone charging stations utilizing renewable energy sources (solar, wind, geothermal, biomass).

## Key Features

### 1. Geographic Analysis
- **Interactive Map**: Display geographic information across Kenya using folium maps
- **Renewable Energy Mapping**: Visualize potential for each energy source
  - Solar power potential (solar irradiation data)
  - Wind power potential (wind speed data)
  - Geothermal power potential (major geothermal regions)
  - Biomass power potential (agriculture and vegetation data)
- **Infrastructure**: Major cities, road networks, population distribution

### 2. Economic & Infrastructure Analysis
- **Infrastructure Score Assessment**:
  - Road access (proximity to major cities)
  - Population density (EV demand indicator)
  - Power grid connection (integration with existing infrastructure)
  - EV adoption potential (economic level and urbanization)
  - Logistics cost (equipment transport and maintenance efficiency)

### 3. Demand-Supply Balance Analysis
- **EV Charging Demand Estimation**: Calculate daily charging demand based on regional characteristics
- **Generation Capacity Setting**: Adjust capacity for each renewable energy source
- **Supply Sufficiency Calculation**: Evaluate balance between demand and supply
- **Battery Capacity Estimation**: Required storage capacity for VRE stabilization

### 4. Investment Profitability Analysis
- **Economic Indicator Calculation**:
  - Initial investment (CAPEX)
  - Annual operating cost (OPEX)
  - Annual revenue and profit
  - Payback period
  - ROI (10-year)
  - LCOE (Levelized Cost of Energy)
- **Cash Flow Forecast**: 10-year cumulative cash flow visualization

## Installation and Execution

### 1. Installing Dependencies

```bash
pip install -r requirements.txt
```

### 2. Starting the Application

```bash
streamlit run app.py
```

### 3. Browser Access
Access `http://localhost:8501` in your browser.

## Usage

1. **Layer Selection**: Choose renewable energy layers to display in the sidebar
2. **Analysis Parameter Setting**: Adjust charging fees and minimum ROI requirements
3. **Location Selection**: Click any point on the map to execute detailed analysis
4. **Tab Switching**: View analysis results from different perspectives in 4 tabs

### Analysis Tab Details

#### Tab 1: Renewable Energy Resources
- Display potential for each energy source at selected location in numbers and charts
- Comparative analysis of solar, wind, geothermal, and biomass

#### Tab 2: Economic & Infrastructure Analysis
- Radar chart display of infrastructure scores
- Detailed scores and explanations for 5 evaluation criteria

#### Tab 3: Demand-Supply Balance
- Equipment capacity settings (solar, wind, geothermal, biomass)
- Comparison of annual generation and demand
- Pie chart display of generation breakdown
- Recommended battery capacity calculation

#### Tab 4: Investment Profitability Analysis
- Display of key investment indicators
- 10-year cash flow forecast
- Investment recommendation assessment (ROI and payback period criteria)

## Data Sources

This application is designed for analysis methodology demonstration and generates sample data using the following approaches:

- **Solar**: Latitude-based solar irradiation model
- **Wind**: Modeling altitude and coastal proximity effects
- **Geothermal**: Based on actual geothermal regions in Kenya (Olkaria, Menengai, etc.)
- **Biomass**: Modeling agricultural suitability and rainfall patterns
- **Economic Data**: Utilizing actual population data from major cities

## Extensions for Practical Application

For actual deployment, integration with the following data sources is recommended:

- **Satellite Data**: NASA and ESA solar and wind resource data
- **Geothermal Data**: Kenya Electricity Generating Company (KenGen)
- **Traffic Data**: Kenya Roads Board, Google Traffic API
- **Economic Data**: Kenya National Bureau of Statistics
- **Environmental Data**: Kenya Meteorological Department

## Performance Optimization

### Simplified Display Mode
To improve map loading speed, try the "Simplified Display Mode" in the sidebar:
- Display only important geothermal areas and major cities
- Significantly reduce data loading time
- Basic analysis functions remain available

### Cache Function
- Maps and data are automatically cached (5-10 minutes)
- Re-display with same settings is accelerated
- Cache clear: `Ctrl+Shift+R` (Windows) / `Cmd+Shift+R` (Mac)

## Troubleshooting

### When Map Flickers or Won't Load
1. **Enable Simplified Display Mode**: Check "Simplified Display Mode" in sidebar
2. **Disable Unnecessary Layers**: Reduce display layer checkboxes
3. **Clear Cache**: Click "🔄 Cache Clear" button in sidebar
4. **Clear Browser Cache**: Force refresh page with `Ctrl+F5`
5. **Restart Streamlit**: In command line `Ctrl+C` → `streamlit run app.py`

### If Library Errors Occur
```bash
pip install --upgrade streamlit folium pandas numpy plotly scipy
```
Or install compatible versions:
```bash
pip install -r requirements.txt
```

### About the New Map Display System
- **v2.0 Changes**: Migration from streamlit-folium to custom HTML display
- **Improved Stability**: Eliminated component conflicts
- **Region Selection**: Added preset region selection feature
- **Lightweight**: Reduced dependency libraries

### Performance Improvement Tips
- Initial loading may take time
- Simplified mode recommended when displaying multiple layers simultaneously
- Check detailed analysis in tabs after clicking location

### Map Display Improvements
- Added detailed GeoJSON data for Kenya borders
- Efficient energy point display system
- Cache-based high-speed data loading

## Technology Stack

- **Backend**: Python 3.8+
- **Frontend**: Streamlit
- **Map Display**: Folium + Custom HTML display
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly Express/Graph Objects
- **Map Engine**: Simple HTML + JavaScript (eliminated streamlit-folium dependency)

## Future Improvement Plans

- Integration of more detailed Kenya terrain data
- Real-time weather data acquisition
- Improved demand forecasting accuracy through machine learning
- WebGIS integration features

## License

This project is released under the MIT License.