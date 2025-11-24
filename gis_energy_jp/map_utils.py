import folium
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
import random
import json

class KenyaMapGenerator:
    """ケニアの地図生成と再生可能エネルギーリソースマッピング"""
    
    # ケニアの中心座標
    KENYA_CENTER = [-0.0236, 37.9062]
    KENYA_BOUNDS = [
        [-4.8, 33.9],  # 南西
        [5.5, 41.9]    # 北東
    ]
    
    def __init__(self):
        self.counties = self._get_kenya_counties()
        
    def _get_kenya_counties(self) -> List[Dict]:
        """ケニアの主要な県とその座標を返す"""
        return [
            {"name": "Nairobi", "lat": -1.2921, "lon": 36.8219, "population": 4397073},
            {"name": "Mombasa", "lat": -4.0435, "lon": 39.6682, "population": 1208333},
            {"name": "Nakuru", "lat": -0.3031, "lon": 36.0800, "population": 2162202},
            {"name": "Uasin Gishu", "lat": 0.5143, "lon": 35.2698, "population": 1163186},
            {"name": "Kiambu", "lat": -1.1748, "lon": 36.8356, "population": 2417735},
            {"name": "Machakos", "lat": -1.5177, "lon": 37.2634, "population": 1421932},
            {"name": "Meru", "lat": 0.0467, "lon": 37.6556, "population": 1545714},
            {"name": "Kilifi", "lat": -3.5110, "lon": 39.9094, "population": 1453787},
            {"name": "Kisumu", "lat": -0.0917, "lon": 34.7680, "population": 1155574},
            {"name": "Kakamega", "lat": 0.2827, "lon": 34.7519, "population": 1867579},
            {"name": "Turkana", "lat": 3.1190, "lon": 35.5966, "population": 926976},
            {"name": "Garissa", "lat": -0.4536, "lon": 39.6401, "population": 841353},
            {"name": "Nyeri", "lat": -0.4167, "lon": 36.9500, "population": 759164},
            {"name": "Laikipia", "lat": 0.1021, "lon": 36.7820, "population": 518560},
            {"name": "Rift Valley", "lat": 0.5000, "lon": 35.5000, "population": 600000}
        ]
    
    def _get_kenya_boundary_coordinates(self) -> List[List[float]]:
        """ケニアの国境座標を返す（緯度、経度の順）"""
        # より詳細なケニア国境の近似（lat, lonの順序）
        detailed_coords = [
            [4.67677, 33.90371],    # 北西
            [5.50600, 35.29800],    
            [4.77600, 35.81700],
            [4.44700, 36.15900],
            [3.67700, 37.76900],
            [3.59400, 38.41000],
            [3.61000, 38.67900],
            [2.78400, 39.20222],
            [2.78400, 40.98105],
            [1.68957, 41.58513],
            [0.00000, 41.85508],
            [-1.68957, 41.85508],
            [-3.47900, 40.98105],
            [-4.67677, 40.16462],
            [-4.34500, 39.57200],
            [-4.67677, 39.04400],
            [-3.67700, 37.76900],
            [-3.72900, 37.53900],
            [-1.68957, 36.79200],
            [-0.59700, 36.51900],
            [-0.21200, 35.81700],
            [-0.46900, 34.95700],
            [-1.05982, 34.07262],
            [-1.68957, 33.90371],
            [1.68957, 33.90371],
            [4.67677, 33.90371]     # 北西（閉じる）
        ]
        
        return detailed_coords
    
    def create_base_map(self) -> folium.Map:
        """ケニアのベースマップを作成"""
        m = folium.Map(
            location=self.KENYA_CENTER,
            zoom_start=6,
            tiles='OpenStreetMap',
            prefer_canvas=True  # パフォーマンス向上
        )
        
        # ケニア国境を追加（Polygonを使用してGeoJSONエラーを回避）
        kenya_coords = self._get_kenya_boundary_coordinates()
        folium.Polygon(
            locations=kenya_coords,
            color='blue',
            fillColor='lightblue',
            fillOpacity=0.1,
            weight=2,
            popup=folium.Popup("ケニア共和国", max_width=200),
            tooltip="ケニア共和国"
        ).add_to(m)
        
        return m
    
    def generate_solar_potential_data(self) -> pd.DataFrame:
        """太陽光発電ポテンシャルデータを生成（サンプルデータ）"""
        data = []
        
        # グリッドベースでサンプルデータを生成
        lat_range = np.arange(-4.5, 5.0, 0.5)
        lon_range = np.arange(34.0, 42.0, 0.5)
        
        for lat in lat_range:
            for lon in lon_range:
                # ケニア国内の大まかな判定
                if self._is_in_kenya_bounds(lat, lon):
                    # 緯度に基づく太陽光ポテンシャル（赤道に近いほど高い）
                    solar_potential = max(0, 100 - abs(lat) * 15 + np.random.normal(0, 10))
                    solar_potential = min(100, max(0, solar_potential))
                    
                    data.append({
                        'lat': lat,
                        'lon': lon,
                        'solar_potential': solar_potential,
                        'solar_irradiance': 4.5 + (solar_potential / 100) * 2.5  # kWh/m²/day
                    })
        
        return pd.DataFrame(data)
    
    def generate_wind_potential_data(self) -> pd.DataFrame:
        """風力発電ポテンシャルデータを生成（サンプルデータ）"""
        data = []
        
        lat_range = np.arange(-4.5, 5.0, 0.5)
        lon_range = np.arange(34.0, 42.0, 0.5)
        
        for lat in lat_range:
            for lon in lon_range:
                if self._is_in_kenya_bounds(lat, lon):
                    # 高地と海岸部で風力ポテンシャルが高い設定
                    elevation_factor = abs(lat - 0.5) * 20  # 高地シミュレーション
                    coast_factor = max(0, 50 - abs(lon - 39.5) * 10)  # 海岸効果
                    
                    wind_potential = min(100, max(0, elevation_factor + coast_factor + np.random.normal(0, 15)))
                    wind_speed = 3.0 + (wind_potential / 100) * 7.0  # m/s
                    
                    data.append({
                        'lat': lat,
                        'lon': lon,
                        'wind_potential': wind_potential,
                        'wind_speed': wind_speed
                    })
        
        return pd.DataFrame(data)
    
    def generate_geothermal_potential_data(self) -> pd.DataFrame:
        """地熱発電ポテンシャルデータを生成（サンプルデータ）"""
        # ケニアの主要地熱地域
        geothermal_zones = [
            {"lat": -0.9, "lon": 36.3, "potential": 95, "name": "Olkaria"},
            {"lat": -0.4, "lon": 36.2, "potential": 85, "name": "Menengai"},
            {"lat": 0.6, "lon": 36.1, "potential": 70, "name": "Eburru"},
            {"lat": 1.8, "lon": 36.0, "potential": 60, "name": "Silali"},
            {"lat": 2.4, "lon": 36.2, "potential": 75, "name": "Paka"},
            {"lat": 3.2, "lon": 35.9, "potential": 65, "name": "Korosi"}
        ]
        
        data = []
        for zone in geothermal_zones:
            # 各地熱ゾーン周辺にデータポイントを生成
            for i in range(20):
                lat_offset = np.random.normal(0, 0.2)
                lon_offset = np.random.normal(0, 0.2)
                potential_variance = np.random.normal(0, 10)
                
                data.append({
                    'lat': zone['lat'] + lat_offset,
                    'lon': zone['lon'] + lon_offset,
                    'geothermal_potential': max(0, min(100, zone['potential'] + potential_variance)),
                    'zone_name': zone['name'],
                    'temperature': 150 + (zone['potential'] / 100) * 100  # °C
                })
        
        return pd.DataFrame(data)
    
    def generate_biomass_potential_data(self) -> pd.DataFrame:
        """バイオマス発電ポテンシャルデータを生成（サンプルデータ）"""
        data = []
        
        lat_range = np.arange(-4.5, 5.0, 0.5)
        lon_range = np.arange(34.0, 42.0, 0.5)
        
        for lat in lat_range:
            for lon in lon_range:
                if self._is_in_kenya_bounds(lat, lon):
                    # 農業地域でバイオマスポテンシャルが高い設定
                    # ケニア西部と中央部で高い
                    agricultural_factor = max(0, 80 - abs(lon - 36) * 10)
                    rainfall_factor = max(0, 60 - abs(lat - 0.5) * 15)
                    
                    biomass_potential = min(100, max(0, 
                        (agricultural_factor + rainfall_factor) / 2 + np.random.normal(0, 15)))
                    
                    data.append({
                        'lat': lat,
                        'lon': lon,
                        'biomass_potential': biomass_potential,
                        'biomass_yield': (biomass_potential / 100) * 15  # tons/hectare/year
                    })
        
        return pd.DataFrame(data)
    
    def _is_in_kenya_bounds(self, lat: float, lon: float) -> bool:
        """座標がケニア国内にあるかの大まかな判定"""
        return (self.KENYA_BOUNDS[0][0] <= lat <= self.KENYA_BOUNDS[1][0] and
                self.KENYA_BOUNDS[0][1] <= lon <= self.KENYA_BOUNDS[1][1])
    
    def add_renewable_energy_layers(self, base_map: folium.Map, 
                                  show_solar: bool = True,
                                  show_wind: bool = True,
                                  show_geothermal: bool = True,
                                  show_biomass: bool = True) -> folium.Map:
        """再生可能エネルギーレイヤーを地図に追加"""
        
        # 地熱ゾーンを先に追加（最も重要な情報）
        if show_geothermal:
            geothermal_zones = [
                {"lat": -0.9, "lon": 36.3, "potential": 95, "name": "Olkaria"},
                {"lat": -0.4, "lon": 36.2, "potential": 85, "name": "Menengai"},
                {"lat": 0.6, "lon": 36.1, "potential": 70, "name": "Eburru"},
                {"lat": 1.8, "lon": 36.0, "potential": 60, "name": "Silali"},
                {"lat": 2.4, "lon": 36.2, "potential": 75, "name": "Paka"},
                {"lat": 3.2, "lon": 35.9, "potential": 65, "name": "Korosi"}
            ]
            
            for zone in geothermal_zones:
                folium.CircleMarker(
                    location=[zone['lat'], zone['lon']],
                    radius=15,
                    popup=f"<b>{zone['name']}地熱地域</b><br>ポテンシャル: {zone['potential']}%",
                    color='red',
                    fillColor='orange',
                    fillOpacity=0.7,
                    weight=2
                ).add_to(base_map)
        
        # その他のエネルギー源は効率的に表示（サンプル地点のみ）
        if show_solar:
            self._add_sample_energy_points(base_map, 'solar', 'yellow', '太陽光')
        
        if show_wind:
            self._add_sample_energy_points(base_map, 'wind', 'blue', '風力')
        
        if show_biomass:
            self._add_sample_energy_points(base_map, 'biomass', 'green', 'バイオマス')
        
        return base_map
    
    def _add_sample_energy_points(self, map_obj: folium.Map, energy_type: str, 
                                color: str, display_name: str):
        """サンプルエネルギーポイントを効率的に追加"""
        # 主要地域にサンプルポイントを配置
        sample_locations = [
            {"lat": -1.2, "lon": 36.8, "name": "Nairobi周辺"},
            {"lat": -4.0, "lon": 39.7, "name": "Mombasa周辺"},
            {"lat": 0.5, "lon": 35.3, "name": "Eldoret周辺"},
            {"lat": -0.1, "lon": 34.8, "name": "Kisumu周辺"},
            {"lat": 1.0, "lon": 37.0, "name": "Meru周辺"},
            {"lat": -3.5, "lon": 39.9, "name": "Kilifi周辺"}
        ]
        
        for loc in sample_locations:
            # エネルギータイプに応じてポテンシャルを設定
            if energy_type == 'solar':
                potential = max(60, 90 - abs(loc['lat']) * 10)
            elif energy_type == 'wind':
                # 海岸部で高い
                potential = 70 if abs(loc['lon'] - 39.7) < 1 else 50
            else:  # biomass
                # 西部で高い
                potential = 80 if loc['lon'] < 37 else 40
            
            folium.CircleMarker(
                location=[loc['lat'], loc['lon']],
                radius=8,
                popup=f"<b>{display_name}</b><br>{loc['name']}<br>ポテンシャル: {potential:.0f}%",
                color=color,
                fillColor=color,
                fillOpacity=0.6,
                weight=1
            ).add_to(map_obj)
    
    def _add_heatmap_layer(self, map_obj: folium.Map, data: pd.DataFrame, 
                          value_col: str, name: str, colormap: str):
        """ヒートマップレイヤーを追加（簡易版）"""
        # 簡易実装：CircleMarkerでヒートマップ風に表示
        for _, row in data.iterrows():
            if row[value_col] > 20:  # 閾値以上のみ表示
                folium.CircleMarker(
                    location=[row['lat'], row['lon']],
                    radius=max(1, row[value_col] / 20),
                    popup=f"{name}: {row[value_col]:.1f}%",
                    color='blue',
                    fillColor=self._get_color_by_value(row[value_col]),
                    fillOpacity=0.4,
                    weight=1
                ).add_to(map_obj)
    
    def _get_color_by_value(self, value: float) -> str:
        """値に基づいて色を返す"""
        if value >= 80:
            return 'red'
        elif value >= 60:
            return 'orange'
        elif value >= 40:
            return 'yellow'
        else:
            return 'green'
    
    def add_infrastructure_markers(self, base_map: folium.Map) -> folium.Map:
        """インフラストラクチャマーカーを追加"""
        
        # 主要都市マーカー
        for county in self.counties:
            folium.Marker(
                location=[county['lat'], county['lon']],
                popup=f"<b>{county['name']}</b><br>人口: {county['population']:,}",
                icon=folium.Icon(color='blue', icon='city')
            ).add_to(base_map)
        
        # 主要道路（サンプル）
        major_roads = [
            [[-1.2921, 36.8219], [-4.0435, 39.6682]],  # Nairobi-Mombasa
            [[-1.2921, 36.8219], [-0.0917, 34.7680]],  # Nairobi-Kisumu
            [[-1.2921, 36.8219], [0.5143, 35.2698]]    # Nairobi-Eldoret
        ]
        
        for i, road in enumerate(major_roads):
            folium.PolyLine(
                road,
                color='red',
                weight=3,
                popup=f"主要道路 {i+1}"
            ).add_to(base_map)
        
        return base_map