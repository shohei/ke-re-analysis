import streamlit as st
import folium
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from typing import Dict, List, Tuple
import json

# カスタムモジュールのインポート
from map_utils import KenyaMapGenerator
from economic_analysis import EconomicAnalyzer
from simple_map import SimpleMapDisplay, InteractiveMapHandler

# ページ設定
st.set_page_config(
    page_title="ケニアEV充電ステーション候補地選定",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# アプリのタイトル
st.title("🔋 ケニアEV充電ステーション候補地選定システム")
st.markdown("再生可能エネルギーを活用したEV充電ステーションの最適立地を分析")

# インスタンス初期化
@st.cache_resource
def initialize_components():
    map_gen = KenyaMapGenerator()
    economic_analyzer = EconomicAnalyzer()
    simple_map = SimpleMapDisplay()
    return map_gen, economic_analyzer, simple_map

# セッション状態の初期化
if 'map_generator' not in st.session_state:
    st.session_state.map_generator, st.session_state.economic_analyzer, st.session_state.simple_map = initialize_components()

map_generator = st.session_state.map_generator
economic_analyzer = st.session_state.economic_analyzer
simple_map_display = st.session_state.simple_map

# サイドバー設定
st.sidebar.title("分析オプション")

# 再生可能エネルギーレイヤー選択
st.sidebar.subheader("表示レイヤー")
st.sidebar.info("✅ レイヤーを選択して地図を更新できます")
show_solar = st.sidebar.checkbox("太陽光ポテンシャル", value=False, help="太陽光発電の適地を表示")
show_wind = st.sidebar.checkbox("風力ポテンシャル", value=False, help="風力発電の適地を表示")
show_geothermal = st.sidebar.checkbox("地熱ポテンシャル", value=True, help="地熱発電の適地を表示")
show_biomass = st.sidebar.checkbox("バイオマスポテンシャル", value=False, help="バイオマス発電の適地を表示")
show_infrastructure = st.sidebar.checkbox("インフラストラクチャー", value=True, help="主要都市と道路を表示")

# 分析パラメータ
st.sidebar.subheader("分析パラメータ")
charging_price = st.sidebar.slider("充電料金 (USD/kWh)", 0.05, 0.30, 0.15, 0.01)
min_roi = st.sidebar.slider("最小ROI (%)", 5, 30, 15, 1)

# パフォーマンス設定
st.sidebar.subheader("表示設定")
simple_mode = st.sidebar.checkbox("簡易表示モード", value=False, help="地図の読み込み速度を向上させます")

# キャッシュクリア機能
if st.sidebar.button("🔄 キャッシュクリア", help="地図とデータを再読み込みします"):
    # セッション状態をクリア
    keys_to_clear = [
        'current_map', 'current_map_state', 'base_map', 'map_initialized', 
        'cached_map', 'cached_map_key', 'energy_data_cached', 'solar_data', 
        'wind_data', 'geothermal_data', 'biomass_data', 'map_click_lat', 'map_click_lon'
    ]
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]
    st.success("キャッシュをクリアしました。地図が再生成されます。")
    st.rerun()

# メインコンテンツエリア
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🗺️ 地理的分析")
    
    # 地図の生成と表示
    st.subheader("ケニア全体地図")
    
    # モードと選択レイヤーの表示
    if simple_mode:
        st.info("🚀 簡易表示モード：高速読み込み（最小限の情報のみ表示）")
    else:
        # 選択されたレイヤーを表示
        active_layers = []
        if show_solar: active_layers.append("太陽光")
        if show_wind: active_layers.append("風力")
        if show_geothermal: active_layers.append("地熱")
        if show_biomass: active_layers.append("バイオマス")
        if show_infrastructure: active_layers.append("インフラ")
        
        if active_layers:
            st.success(f"🗺️ 表示中: {', '.join(active_layers)}")
        else:
            st.warning("⚠️ レイヤーが選択されていません。サイドバーでレイヤーを選択してください。")
    
    # 地図の使用方法
    st.info("💡 **使用方法**: 地図上の任意の地点をクリックするか、サイドバーの地域選択で詳細分析を開始")
    
    # 地図機能の説明
    with st.expander("⚙️ 地図機能について"):
        st.markdown("""
        **✨ 新機能**:
        - ✅ **動的レイヤー切り替え**: サイドバーでレイヤーのON/OFFを切り替え可能
        - ✅ **リアルタイム更新**: 選択したレイヤーに応じて地図が自動更新
        - ✅ **プリセット地域選択**: 主要10地域から簡単選択
        - ✅ **安定表示**: カスタムHTML表示で点滅を防止
        
        **使用のコツ**:
        - レイヤー選択後、地図の更新をお待ちください
        - 複数レイヤーを同時選択可能です
        - 問題が発生した場合は「🔄 キャッシュクリア」をお使いください
        """)
    
    # 地図の状態管理（レイヤー選択に基づく）
    map_state_key = f"map_{show_solar}_{show_wind}_{show_geothermal}_{show_biomass}_{show_infrastructure}_{simple_mode}"
    
    # 地図の生成または更新
    if 'current_map_state' not in st.session_state or st.session_state.current_map_state != map_state_key:
        try:
            with st.spinner("地図を更新中..."):
                # 新しい地図を作成
                current_map = map_generator.create_base_map()
                
                # レイヤーの追加
                if any([show_solar, show_wind, show_geothermal, show_biomass]):
                    current_map = map_generator.add_renewable_energy_layers(
                        current_map, show_solar, show_wind, show_geothermal, show_biomass
                    )
                
                if show_infrastructure:
                    current_map = map_generator.add_infrastructure_markers(current_map)
                
                # セッション状態に保存
                st.session_state.current_map = current_map
                st.session_state.current_map_state = map_state_key
            
        except Exception as e:
            st.error(f"地図の更新中にエラーが発生しました: {str(e)}")
            # フォールバック：基本地図
            current_map = folium.Map(
                location=map_generator.KENYA_CENTER,
                zoom_start=6,
                tiles='OpenStreetMap'
            )
            st.session_state.current_map = current_map
            st.session_state.current_map_state = map_state_key
    else:
        # キャッシュされた地図を使用
        current_map = st.session_state.current_map
    
    # 地図表示（新しいシンプル表示システム）
    try:
        # HTML形式で地図を表示
        st.write("**地図が表示されるまでお待ちください...**")
        map_data = simple_map_display.display_folium_map(current_map, width=700, height=500)
        
        # 地域選択UIも提供
        area_selection_data = InteractiveMapHandler.handle_area_selection()
        if area_selection_data['last_clicked'] is not None:
            map_data = area_selection_data
            
    except Exception as e:
        st.error(f"地図の表示中にエラーが発生しました: {str(e)}")
        st.info("代替の地域選択機能を使用してください")
        map_data = InteractiveMapHandler.handle_area_selection()
    
with col2:
    st.header("📊 分析結果")
    
    # 選択された位置の分析
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        st.subheader(f"選択地点分析")
        st.write(f"緯度: {clicked_lat:.3f}, 経度: {clicked_lon:.3f}")
        
        # インフラスコア計算
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        
        # スコア表示
        st.metric("総合インフラスコア", f"{infra_score['total_score']:.1f}/100")
        
        # 詳細スコア
        with st.expander("詳細スコア"):
            st.write(f"道路アクセス: {infra_score['road_access']:.1f}/100")
            st.write(f"人口密度: {infra_score['population_density']:.1f}/100")
            st.write(f"電力網接続: {infra_score['grid_connection']:.1f}/100")
            st.write(f"EV普及可能性: {infra_score['ev_adoption']:.1f}/100")
            st.write(f"物流コスト: {infra_score['logistics_cost']:.1f}/100")
        
        # EV需要推定
        demand_analysis = economic_analyzer.estimate_daily_ev_demand(
            clicked_lat, clicked_lon, infra_score
        )
        
        st.metric("日次充電需要", f"{demand_analysis['total_daily_energy_kwh']:.1f} kWh")
        st.metric("予想車両数/日", f"{demand_analysis['estimated_vehicles_per_day']:.1f} 台")
    
    else:
        st.subheader("候補地統計")
        st.info("地図上の地点をクリックして詳細分析を表示")

# 下部エリア
st.header("🔍 詳細分析")

# タブ設定
tab1, tab2, tab3, tab4 = st.tabs([
    "再生可能エネルギーリソース",
    "経済・インフラ分析", 
    "需要・供給バランス",
    "コスト・収益分析"
])

with tab1:
    st.subheader("再生可能エネルギーポテンシャル")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # 各エネルギー源のポテンシャルデータを取得（セッション状態でキャッシュ）
        if 'energy_data_cached' not in st.session_state:
            with st.spinner("エネルギーデータを生成中..."):
                st.session_state.solar_data = map_generator.generate_solar_potential_data()
                st.session_state.wind_data = map_generator.generate_wind_potential_data()
                st.session_state.geothermal_data = map_generator.generate_geothermal_potential_data()
                st.session_state.biomass_data = map_generator.generate_biomass_potential_data()
                st.session_state.energy_data_cached = True
        
        solar_data = st.session_state.solar_data
        wind_data = st.session_state.wind_data
        geothermal_data = st.session_state.geothermal_data
        biomass_data = st.session_state.biomass_data
        
        # 選択地点に最も近いデータポイントを取得
        def get_nearest_point(data_df, target_lat, target_lon):
            data_df['distance'] = np.sqrt((data_df['lat'] - target_lat)**2 + 
                                        (data_df['lon'] - target_lon)**2)
            return data_df.loc[data_df['distance'].idxmin()]
        
        col1_tab1, col2_tab1 = st.columns(2)
        
        with col1_tab1:
            if not solar_data.empty:
                nearest_solar = get_nearest_point(solar_data, clicked_lat, clicked_lon)
                st.metric("太陽光ポテンシャル", 
                         f"{nearest_solar['solar_potential']:.1f}%",
                         f"{nearest_solar['solar_irradiance']:.1f} kWh/m²/日")
            
            if not geothermal_data.empty:
                nearest_geothermal = get_nearest_point(geothermal_data, clicked_lat, clicked_lon)
                st.metric("地熱ポテンシャル", 
                         f"{nearest_geothermal['geothermal_potential']:.1f}%",
                         f"{nearest_geothermal['temperature']:.0f}°C")
        
        with col2_tab1:
            if not wind_data.empty:
                nearest_wind = get_nearest_point(wind_data, clicked_lat, clicked_lon)
                st.metric("風力ポテンシャル", 
                         f"{nearest_wind['wind_potential']:.1f}%",
                         f"{nearest_wind['wind_speed']:.1f} m/s")
            
            if not biomass_data.empty:
                nearest_biomass = get_nearest_point(biomass_data, clicked_lat, clicked_lon)
                st.metric("バイオマスポテンシャル", 
                         f"{nearest_biomass['biomass_potential']:.1f}%",
                         f"{nearest_biomass['biomass_yield']:.1f} tons/ha/年")
        
        # エネルギーポテンシャル可視化
        potential_data = {
            '太陽光': nearest_solar['solar_potential'] if not solar_data.empty else 0,
            '風力': nearest_wind['wind_potential'] if not wind_data.empty else 0,
            '地熱': nearest_geothermal['geothermal_potential'] if not geothermal_data.empty else 0,
            'バイオマス': nearest_biomass['biomass_potential'] if not biomass_data.empty else 0
        }
        
        fig_potential = px.bar(
            x=list(potential_data.keys()), 
            y=list(potential_data.values()),
            title="再生可能エネルギーポテンシャル比較",
            labels={'x': 'エネルギー源', 'y': 'ポテンシャル (%)'}
        )
        st.plotly_chart(fig_potential, use_container_width=True)
    
    else:
        st.info("地図上の地点をクリックして詳細な再生可能エネルギーポテンシャルを表示")

with tab2:
    st.subheader("経済・インフラストラクチャー")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # インフラスコアの詳細分析
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        
        # レーダーチャート
        categories = ['道路アクセス', '人口密度', '電力網接続', 'EV普及可能性', '物流コスト']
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
            name='インフラスコア'
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=True,
            title="インフラストラクチャー評価"
        )
        st.plotly_chart(fig_radar, use_container_width=True)
        
        # 詳細説明
        st.subheader("評価基準")
        st.markdown("""
        - **道路アクセス**: 主要都市への距離に基づく物流利便性
        - **人口密度**: EV充電需要に影響する人口分布
        - **電力網接続**: 既存電力インフラとの統合可能性
        - **EV普及可能性**: 経済レベルと都市化度による需要予測
        - **物流コスト**: 機器輸送・保守のコスト効率性
        """)
    
    else:
        st.info("地図上の地点をクリックしてインフラストラクチャー分析を表示")

with tab3:
    st.subheader("電力需要と供給のバランス")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # 需要推定
        infra_score = economic_analyzer.calculate_infrastructure_score(clicked_lat, clicked_lon)
        demand_analysis = economic_analyzer.estimate_daily_ev_demand(clicked_lat, clicked_lon, infra_score)
        
        # 容量設定
        st.subheader("設備容量設定")
        col1_cap, col2_cap = st.columns(2)
        
        with col1_cap:
            solar_capacity = st.number_input("太陽光容量 (kW)", 0, 1000, 100, 10, key="solar_cap")
            wind_capacity = st.number_input("風力容量 (kW)", 0, 500, 50, 10, key="wind_cap")
        
        with col2_cap:
            geothermal_capacity = st.number_input("地熱容量 (kW)", 0, 200, 0, 10, key="geo_cap")
            biomass_capacity = st.number_input("バイオマス容量 (kW)", 0, 300, 0, 10, key="bio_cap")
        
        # セッション状態に容量を保存（他のタブで使用）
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
        
        # 需給バランス分析
        balance_analysis = economic_analyzer.calculate_demand_supply_balance(
            clicked_lat, clicked_lon, renewable_capacity, 
            demand_analysis['total_daily_energy_kwh']
        )
        
        # 結果表示
        col1_balance, col2_balance = st.columns(2)
        
        with col1_balance:
            st.metric("年間発電量", f"{balance_analysis['total_generation_kwh_year']:,.0f} kWh")
            st.metric("年間需要", f"{balance_analysis['annual_demand_kwh_year']:,.0f} kWh")
        
        with col2_balance:
            supply_ratio_color = "normal"
            if balance_analysis['supply_ratio'] > 1.2:
                supply_ratio_color = "inverse"
            elif balance_analysis['supply_ratio'] < 0.8:
                supply_ratio_color = "off"
            
            st.metric("供給充足率", f"{balance_analysis['supply_ratio']:.2f}",
                     delta_color=supply_ratio_color)
            st.metric("推奨バッテリー容量", f"{balance_analysis['required_battery_kwh']:.0f} kWh")
        
        # 発電内訳
        if balance_analysis['generation_breakdown']:
            breakdown_df = pd.DataFrame(
                list(balance_analysis['generation_breakdown'].items()),
                columns=['エネルギー源', '年間発電量 (kWh)']
            )
            
            fig_breakdown = px.pie(
                breakdown_df, 
                values='年間発電量 (kWh)', 
                names='エネルギー源',
                title="発電量内訳"
            )
            st.plotly_chart(fig_breakdown, use_container_width=True)
    
    else:
        st.info("地図上の地点をクリックして需給バランス分析を表示")

with tab4:
    st.subheader("投資収益性分析")
    
    if map_data and 'last_clicked' in map_data and map_data['last_clicked'] is not None:
        clicked_lat = map_data['last_clicked']['lat']
        clicked_lon = map_data['last_clicked']['lng']
        
        # 前のタブで設定された容量を使用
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
        
        # 経済性計算
        economics = economic_analyzer.calculate_economics(
            renewable_capacity, 
            balance_analysis['required_battery_kwh'],
            balance_analysis['annual_demand_kwh_year'],
            charging_price
        )
        
        # 投資指標表示
        col1_econ, col2_econ = st.columns(2)
        
        with col1_econ:
            st.metric("初期投資額", f"${economics['total_capex_usd']:,.0f}")
            st.metric("年間運営費", f"${economics['annual_opex_usd']:,.0f}")
            st.metric("年間収益", f"${economics['annual_revenue_usd']:,.0f}")
        
        with col2_econ:
            st.metric("年間利益", f"${economics['annual_profit_usd']:,.0f}")
            
            payback_color = "normal"
            if economics['payback_period_years'] > 10:
                payback_color = "off"
            elif economics['payback_period_years'] < 5:
                payback_color = "inverse"
            
            st.metric("投資回収期間", f"{economics['payback_period_years']:.1f} 年",
                     delta_color=payback_color)
            
            roi_color = "normal"
            if economics['roi_10_years_percent'] < 50:
                roi_color = "off"
            elif economics['roi_10_years_percent'] > 100:
                roi_color = "inverse"
            
            st.metric("10年ROI", f"{economics['roi_10_years_percent']:.1f}%",
                     delta_color=roi_color)
        
        # LCOE
        st.metric("LCOE (電力コスト)", f"${economics['lcoe_usd_per_kwh']:.3f}/kWh")
        
        # キャッシュフロー予測
        st.subheader("キャッシュフロー予測 (10年)")
        
        years = list(range(1, 11))
        cumulative_cashflow = []
        annual_profit = economics['annual_profit_usd']
        initial_investment = -economics['total_capex_usd']
        
        cumulative = initial_investment
        for year in years:
            cumulative += annual_profit
            cumulative_cashflow.append(cumulative)
        
        cashflow_df = pd.DataFrame({
            '年': years,
            '累積キャッシュフロー': cumulative_cashflow
        })
        
        fig_cashflow = px.line(
            cashflow_df, 
            x='年', 
            y='累積キャッシュフロー',
            title="累積キャッシュフロー予測",
            labels={'累積キャッシュフロー': 'USD'}
        )
        fig_cashflow.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig_cashflow, use_container_width=True)
        
        # 投資判定
        if economics['roi_10_years_percent'] >= min_roi and economics['payback_period_years'] <= 8:
            st.success("✅ 投資推奨地点: ROIと回収期間の条件を満たしています")
        else:
            st.warning("⚠️ 投資要検討: 設定した収益性基準を満たしていません")
    
    else:
        st.info("地図上の地点をクリックして投資収益性分析を表示")

if __name__ == "__main__":
    st.write("アプリケーションが起動しました。分析を開始してください。")