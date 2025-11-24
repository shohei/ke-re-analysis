import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import plotly.express as px
import plotly.graph_objects as go

class EconomicAnalyzer:
    """経済性分析とインフラストラクチャー評価"""
    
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
        """インフラストラクチャスコアを計算"""
        
        # 主要都市からの距離に基づく道路アクセススコア
        road_access = self._calculate_road_access_score(lat, lon)
        
        # 人口密度スコア
        population_density = self._calculate_population_density_score(lat, lon, population_data)
        
        # 電力網接続スコア
        grid_connection = self._calculate_grid_connection_score(lat, lon)
        
        # EV普及ポテンシャルスコア
        ev_adoption = self._calculate_ev_adoption_potential(lat, lon)
        
        # 物流コストスコア
        logistics_cost = self._calculate_logistics_cost_score(lat, lon)
        
        # 重み付き総合スコア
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
        """道路アクセススコアを計算"""
        # 主要都市への距離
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
        
        # 距離を0-100のスコアに変換（近いほど高スコア）
        max_distance = 5.0  # 度数での最大距離
        score = max(0, 100 * (1 - min_distance / max_distance))
        return min(100, score)
    
    def _calculate_population_density_score(self, lat: float, lon: float, 
                                          population_data: Optional[Dict] = None) -> float:
        """人口密度スコアを計算"""
        # 主要都市周辺での人口密度シミュレーション
        major_cities_pop = [
            (-1.2921, 36.8219, 4397073),  # Nairobi
            (-4.0435, 39.6682, 1208333),  # Mombasa
            (0.5143, 35.2698, 1163186),   # Eldoret
            (-0.0917, 34.7680, 1155574)   # Kisumu
        ]
        
        population_influence = 0
        for city_lat, city_lon, population in major_cities_pop:
            distance = np.sqrt((lat - city_lat)**2 + (lon - city_lon)**2)
            influence = population / (1 + distance * 100)  # 距離による減衰
            population_influence += influence
        
        # スコア正規化
        max_influence = 4397073  # Nairobi最大
        score = (population_influence / max_influence) * 100
        return min(100, score)
    
    def _calculate_grid_connection_score(self, lat: float, lon: float) -> float:
        """電力網接続スコアを計算"""
        # 主要都市と工業地域周辺で電力網が発達していると仮定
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
            score = base_score * np.exp(-distance * 2)  # 指数的減衰
            max_score = max(max_score, score)
        
        return min(100, max_score)
    
    def _calculate_ev_adoption_potential(self, lat: float, lon: float) -> float:
        """EV普及ポテンシャルを計算"""
        # 都市部と主要道路沿いでEV需要が高いと仮定
        urban_score = self._calculate_population_density_score(lat, lon)
        road_score = self._calculate_road_access_score(lat, lon)
        
        # 経済レベルも考慮（主要都市周辺ほど高い）
        economic_centers = [(-1.2921, 36.8219), (-4.0435, 39.6682)]
        economic_influence = 0
        for center_lat, center_lon in economic_centers:
            distance = np.sqrt((lat - center_lat)**2 + (lon - center_lon)**2)
            economic_influence += 100 / (1 + distance * 5)
        
        combined_score = (urban_score * 0.4 + road_score * 0.3 + 
                         min(100, economic_influence) * 0.3)
        return min(100, combined_score)
    
    def _calculate_logistics_cost_score(self, lat: float, lon: float) -> float:
        """物流コストスコアを計算（低コストほど高スコア）"""
        # 港湾（Mombasa）と主要都市からの距離を考慮
        logistics_hubs = [
            (-4.0435, 39.6682, 90),  # Mombasa港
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
        """需要と供給のバランスを分析"""
        
        # 各再生可能エネルギーの発電量計算
        generation = {}
        total_generation = 0
        
        if 'solar' in renewable_capacity:
            # 太陽光：容量係数を考慮（ケニアは約25%）
            solar_gen = renewable_capacity['solar'] * 24 * 365 * 0.25
            generation['solar'] = solar_gen
            total_generation += solar_gen
        
        if 'wind' in renewable_capacity:
            # 風力：容量係数を考慮（ケニアは約30%）
            wind_gen = renewable_capacity['wind'] * 24 * 365 * 0.30
            generation['wind'] = wind_gen
            total_generation += wind_gen
        
        if 'geothermal' in renewable_capacity:
            # 地熱：容量係数を考慮（約90%）
            geothermal_gen = renewable_capacity['geothermal'] * 24 * 365 * 0.90
            generation['geothermal'] = geothermal_gen
            total_generation += geothermal_gen
        
        if 'biomass' in renewable_capacity:
            # バイオマス：容量係数を考慮（約80%）
            biomass_gen = renewable_capacity['biomass'] * 24 * 365 * 0.80
            generation['biomass'] = biomass_gen
            total_generation += biomass_gen
        
        # 年間需要（kWh）
        annual_demand = estimated_demand * 365
        
        # 供給充足率
        supply_ratio = total_generation / annual_demand if annual_demand > 0 else 0
        
        # バッテリー容量の推定（VRE分の1日分）
        vre_capacity = renewable_capacity.get('solar', 0) + renewable_capacity.get('wind', 0)
        required_battery = vre_capacity * 6  # 6時間分のバッファ
        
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
        """経済性分析を実行"""
        
        # 初期投資コスト（CAPEX）
        capex = 0
        for energy_type, capacity in renewable_capacity.items():
            if energy_type in self.cost_factors:
                capex += capacity * self.cost_factors[energy_type]['capex_per_kw']
        
        # バッテリーコスト
        battery_capex = battery_capacity * self.cost_factors['battery']['capex_per_kwh']
        total_capex = capex + battery_capex
        
        # 年間運営コスト（OPEX）
        annual_opex = 0
        for energy_type, capacity in renewable_capacity.items():
            if energy_type in self.cost_factors:
                annual_opex += capacity * self.cost_factors[energy_type]['opex_per_year']
        
        battery_opex = battery_capacity * self.cost_factors['battery']['opex_per_year']
        total_annual_opex = annual_opex + battery_opex
        
        # 収益計算
        annual_revenue = annual_demand * charging_price_per_kwh
        annual_profit = annual_revenue - total_annual_opex
        
        # ROI計算（簡易）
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
        """日次EV充電需要を推定"""
        
        # 人口密度と経済レベルに基づく基本需要
        base_demand = (infrastructure_score['population_density'] / 100) * 50  # 基本台数/日
        
        # EV普及ポテンシャルによる調整
        ev_adjustment = infrastructure_score['ev_adoption'] / 100
        estimated_vehicles = base_demand * ev_adjustment
        
        # 車両タイプ別の需要分布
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
            'peak_power_requirement_kw': total_daily_energy * 0.3  # ピーク時は30%集中と仮定
        }