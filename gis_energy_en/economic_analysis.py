import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import plotly.express as px
import plotly.graph_objects as go

class EconomicAnalyzer:
    """Economic analysis and infrastructure assessment"""
    
    def __init__(self):
        self.infrastructure_weights = {
            'road_access': 0.25,
            'population_density': 0.20,
            'grid_connection': 0.15,
            'ev_adoption_potential': 0.20,
            'logistics_cost': 0.20
        }
        
        self.cost_factors = {
            'solar': {'capex_per_kw': 1000, 'opex_per_year': 20},
            'wind': {'capex_per_kw': 1500, 'opex_per_year': 30},
            'geothermal': {'capex_per_kw': 3000, 'opex_per_year': 50},
            'biomass': {'capex_per_kw': 2000, 'opex_per_year': 40},
            'battery': {'capex_per_kwh': 300, 'opex_per_year': 10}
        }
    
    def calculate_infrastructure_score(self, lat: float, lon: float, 
                                     population_data: Optional[Dict] = None) -> Dict:
        """Calculate infrastructure score"""
        
        # Road access score based on distance from major cities
        road_access = self._calculate_road_access_score(lat, lon)
        
        # Population density score
        population_density = self._calculate_population_density_score(lat, lon, population_data)
        
        # Power grid connection score
        grid_connection = self._calculate_grid_connection_score(lat, lon)
        
        # EV adoption potential score
        ev_adoption = self._calculate_ev_adoption_potential(lat, lon)
        
        # Logistics cost score
        logistics_cost = self._calculate_logistics_cost_score(lat, lon)
        
        # Weighted total score
        total_score = (
            road_access * self.infrastructure_weights['road_access'] +
            population_density * self.infrastructure_weights['population_density'] +
            grid_connection * self.infrastructure_weights['grid_connection'] +
            ev_adoption * self.infrastructure_weights['ev_adoption_potential'] +
            logistics_cost * self.infrastructure_weights['logistics_cost']
        )
        
        return {
            'total_score': total_score,
            'road_access': road_access,
            'population_density': population_density,
            'grid_connection': grid_connection,
            'ev_adoption': ev_adoption,
            'logistics_cost': logistics_cost
        }
    
    def _calculate_road_access_score(self, lat: float, lon: float) -> float:
        """Calculate road access score"""
        # Distance to major cities
        major_cities = [
            (-1.2921, 36.8219),  # Nairobi
            (-4.0435, 39.6682),  # Mombasa
            (0.5143, 35.2698),   # Eldoret
            (-0.0917, 34.7680)   # Kisumu
        ]
        
        min_distance = float('inf')
        for city_lat, city_lon in major_cities:
            distance = np.sqrt((lat - city_lat)**2 + (lon - city_lon)**2)
            min_distance = min(min_distance, distance)
        
        # Convert distance to 0-100 score (closer = higher score)
        max_distance = 5.0  # Maximum distance in degrees
        score = max(0, 100 * (1 - min_distance / max_distance))
        return min(100, score)
    
    def _calculate_population_density_score(self, lat: float, lon: float, 
                                          population_data: Optional[Dict] = None) -> float:
        """Calculate population density score"""
        # Population density simulation around major cities
        major_cities_pop = [
            (-1.2921, 36.8219, 4397073),  # Nairobi
            (-4.0435, 39.6682, 1208333),  # Mombasa
            (0.5143, 35.2698, 1163186),   # Eldoret
            (-0.0917, 34.7680, 1155574)   # Kisumu
        ]
        
        population_influence = 0
        for city_lat, city_lon, population in major_cities_pop:
            distance = np.sqrt((lat - city_lat)**2 + (lon - city_lon)**2)
            influence = population / (1 + distance * 100)  # Distance-based attenuation
            population_influence += influence
        
        # Score normalization
        max_influence = 4397073  # Nairobi maximum
        score = (population_influence / max_influence) * 100
        return min(100, score)
    
    def _calculate_grid_connection_score(self, lat: float, lon: float) -> float:
        """Calculate power grid connection score"""
        # Assume power grid is well-developed around major cities and industrial areas
        grid_nodes = [
            (-1.2921, 36.8219, 90),  # Nairobi
            (-4.0435, 39.6682, 85),  # Mombasa
            (0.5143, 35.2698, 70),   # Eldoret
            (-0.0917, 34.7680, 75),  # Kisumu
            (-0.3031, 36.0800, 65)   # Nakuru
        ]
        
        max_score = 0
        for node_lat, node_lon, base_score in grid_nodes:
            distance = np.sqrt((lat - node_lat)**2 + (lon - node_lon)**2)
            score = base_score * np.exp(-distance * 2)  # Exponential decay
            max_score = max(max_score, score)
        
        return min(100, max_score)
    
    def _calculate_ev_adoption_potential(self, lat: float, lon: float) -> float:
        """Calculate EV adoption potential"""
        # Assume high EV demand in urban areas and along major roads
        urban_score = self._calculate_population_density_score(lat, lon)
        road_score = self._calculate_road_access_score(lat, lon)
        
        # Consider economic level (higher around major cities)
        economic_centers = [(-1.2921, 36.8219), (-4.0435, 39.6682)]
        economic_influence = 0
        for center_lat, center_lon in economic_centers:
            distance = np.sqrt((lat - center_lat)**2 + (lon - center_lon)**2)
            economic_influence += 100 / (1 + distance * 5)
        
        combined_score = (urban_score * 0.4 + road_score * 0.3 + 
                         min(100, economic_influence) * 0.3)
        return min(100, combined_score)
    
    def _calculate_logistics_cost_score(self, lat: float, lon: float) -> float:
        """Calculate logistics cost score (lower cost = higher score)"""
        # Consider distance from ports (Mombasa) and major cities
        logistics_hubs = [
            (-4.0435, 39.6682, 90),  # Mombasa Port
            (-1.2921, 36.8219, 70),  # Nairobi
            (0.5143, 35.2698, 60)    # Eldoret
        ]
        
        max_score = 0
        for hub_lat, hub_lon, base_score in logistics_hubs:
            distance = np.sqrt((lat - hub_lat)**2 + (lon - hub_lon)**2)
            score = base_score * np.exp(-distance * 1.5)
            max_score = max(max_score, score)
        
        return min(100, max_score)
    
    def calculate_demand_supply_balance(self, lat: float, lon: float, 
                                      renewable_capacity: Dict[str, float],
                                      estimated_demand: float) -> Dict:
        """Analyze demand and supply balance"""
        
        # Calculate generation from each renewable energy source
        generation = {}
        total_generation = 0
        
        if 'solar' in renewable_capacity:
            # Solar: Consider capacity factor (Kenya ~25%)
            solar_gen = renewable_capacity['solar'] * 24 * 365 * 0.25
            generation['solar'] = solar_gen
            total_generation += solar_gen
        
        if 'wind' in renewable_capacity:
            # Wind: Consider capacity factor (Kenya ~30%)
            wind_gen = renewable_capacity['wind'] * 24 * 365 * 0.30
            generation['wind'] = wind_gen
            total_generation += wind_gen
        
        if 'geothermal' in renewable_capacity:
            # Geothermal: Consider capacity factor (~90%)
            geothermal_gen = renewable_capacity['geothermal'] * 24 * 365 * 0.90
            generation['geothermal'] = geothermal_gen
            total_generation += geothermal_gen
        
        if 'biomass' in renewable_capacity:
            # Biomass: Consider capacity factor (~80%)
            biomass_gen = renewable_capacity['biomass'] * 24 * 365 * 0.80
            generation['biomass'] = biomass_gen
            total_generation += biomass_gen
        
        # Annual demand (kWh)
        annual_demand = estimated_demand * 365
        
        # Supply adequacy ratio
        supply_ratio = total_generation / annual_demand if annual_demand > 0 else 0
        
        # Battery capacity estimation (1 day worth of VRE)
        vre_capacity = renewable_capacity.get('solar', 0) + renewable_capacity.get('wind', 0)
        required_battery = vre_capacity * 6  # 6-hour buffer
        
        return {
            'total_generation_kwh_year': total_generation,
            'annual_demand_kwh_year': annual_demand,
            'supply_ratio': supply_ratio,
            'required_battery_kwh': required_battery,
            'generation_breakdown': generation,
            'excess_generation': max(0, total_generation - annual_demand)
        }
    
    def calculate_economics(self, renewable_capacity: Dict[str, float], 
                          battery_capacity: float, 
                          annual_demand: float,
                          charging_price_per_kwh: float = 0.15) -> Dict:
        """Perform economic analysis"""
        
        # Initial investment cost (CAPEX)
        capex = 0
        for energy_type, capacity in renewable_capacity.items():
            if energy_type in self.cost_factors:
                capex += capacity * self.cost_factors[energy_type]['capex_per_kw']
        
        # Battery cost
        battery_capex = battery_capacity * self.cost_factors['battery']['capex_per_kwh']
        total_capex = capex + battery_capex
        
        # Annual operating cost (OPEX)
        annual_opex = 0
        for energy_type, capacity in renewable_capacity.items():
            if energy_type in self.cost_factors:
                annual_opex += capacity * self.cost_factors[energy_type]['opex_per_year']
        
        battery_opex = battery_capacity * self.cost_factors['battery']['opex_per_year']
        total_annual_opex = annual_opex + battery_opex
        
        # Revenue calculation
        annual_revenue = annual_demand * charging_price_per_kwh
        annual_profit = annual_revenue - total_annual_opex
        
        # ROI calculation (simplified)
        if total_capex > 0:
            payback_period = total_capex / annual_profit if annual_profit > 0 else float('inf')
            roi_10_years = (annual_profit * 10 - total_capex) / total_capex * 100
        else:
            payback_period = 0
            roi_10_years = 0
        
        return {
            'total_capex_usd': total_capex,
            'annual_opex_usd': total_annual_opex,
            'annual_revenue_usd': annual_revenue,
            'annual_profit_usd': annual_profit,
            'payback_period_years': payback_period,
            'roi_10_years_percent': roi_10_years,
            'lcoe_usd_per_kwh': (total_capex / (annual_demand * 10) + 
                               total_annual_opex / annual_demand) if annual_demand > 0 else 0
        }
    
    def estimate_daily_ev_demand(self, lat: float, lon: float, 
                               infrastructure_score: Dict) -> Dict:
        """Estimate daily EV charging demand"""
        
        # Base demand based on population density and economic level
        base_demand = (infrastructure_score['population_density'] / 100) * 50  # Base vehicles/day
        
        # Adjustment based on EV adoption potential
        ev_adjustment = infrastructure_score['ev_adoption'] / 100
        estimated_vehicles = base_demand * ev_adjustment
        
        # Demand distribution by vehicle type
        vehicle_types = {
            'passenger_cars': {'ratio': 0.6, 'energy_per_charge': 40},      # kWh
            'electric_bikes': {'ratio': 0.3, 'energy_per_charge': 2},       # kWh
            'commercial_vehicles': {'ratio': 0.1, 'energy_per_charge': 80}   # kWh
        }
        
        daily_demand_breakdown = {}
        total_daily_energy = 0
        
        for vehicle_type, specs in vehicle_types.items():
            vehicles_per_day = estimated_vehicles * specs['ratio']
            energy_demand = vehicles_per_day * specs['energy_per_charge']
            daily_demand_breakdown[vehicle_type] = {
                'vehicles_per_day': vehicles_per_day,
                'energy_demand_kwh': energy_demand
            }
            total_daily_energy += energy_demand
        
        return {
            'total_daily_energy_kwh': total_daily_energy,
            'estimated_vehicles_per_day': estimated_vehicles,
            'breakdown': daily_demand_breakdown,
            'peak_power_requirement_kw': total_daily_energy * 0.3  # Assume 30% concentration during peak hours
        }