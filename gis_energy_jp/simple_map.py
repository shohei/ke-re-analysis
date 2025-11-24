import streamlit as st
import folium
import tempfile
import os
from typing import Dict, List, Tuple, Optional
import streamlit.components.v1 as components

class SimpleMapDisplay:
    """シンプルな地図表示クラス（streamlit-foliumの代替）"""
    
    def __init__(self):
        pass
    
    def display_folium_map(self, folium_map: folium.Map, width: int = 700, height: int = 500) -> Dict:
        """FoliumマップをHTML形式で表示"""
        
        # 一時ファイルに地図を保存
        with tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8') as tmp_file:
            # 地図をHTMLとして保存
            folium_map.save(tmp_file.name)
            
            # HTMLファイルを読み込み
            with open(tmp_file.name, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # 一時ファイルを削除
            os.unlink(tmp_file.name)
            
            # カスタムHTMLでクリック機能を追加
            enhanced_html = self._add_click_functionality(html_content, width, height)
            
            # Streamlitに表示
            components.html(enhanced_html, width=width, height=height, scrolling=False)
            
            # クリック情報を取得（簡易実装）
            return self._get_click_data()
    
    def _add_click_functionality(self, html_content: str, width: int, height: int) -> str:
        """HTMLに地図クリック機能を追加"""
        
        # カスタムJavaScriptを追加
        click_js = f"""
        <script>
        let clickedLocation = null;
        
        // 地図クリック時の処理
        function onMapClick(e) {{
            clickedLocation = {{
                lat: e.latlng.lat,
                lng: e.latlng.lng
            }};
            
            // Streamlitに情報を送信
            window.parent.postMessage({{
                type: 'mapClick',
                data: clickedLocation
            }}, '*');
            
            console.log('Map clicked at:', clickedLocation);
        }}
        
        // 地図初期化後にイベントリスナーを追加
        setTimeout(function() {{
            if (typeof map !== 'undefined') {{
                map.on('click', onMapClick);
            }}
        }}, 1000);
        </script>
        """
        
        # HTMLを修正してJavaScriptを追加
        if '</body>' in html_content:
            html_content = html_content.replace('</body>', f'{click_js}</body>')
        else:
            html_content += click_js
        
        return html_content
    
    def _get_click_data(self) -> Dict:
        """クリック情報を取得（セッション状態から）"""
        
        # セッション状態からクリック情報を取得
        if 'map_click_lat' in st.session_state and 'map_click_lon' in st.session_state:
            return {
                'last_clicked': {
                    'lat': st.session_state.map_click_lat,
                    'lng': st.session_state.map_click_lon
                }
            }
        
        return {'last_clicked': None}

class InteractiveMapHandler:
    """インタラクティブ地図の操作処理"""
    
    @staticmethod
    def create_clickable_areas() -> List[Dict]:
        """クリック可能エリアを定義"""
        
        # ケニアの主要地域をクリック可能エリアとして定義
        clickable_areas = [
            {"name": "Nairobi", "lat": -1.2921, "lon": 36.8219, "radius": 50},
            {"name": "Mombasa", "lat": -4.0435, "lon": 39.6682, "radius": 40},
            {"name": "Kisumu", "lat": -0.0917, "lon": 34.7680, "radius": 30},
            {"name": "Nakuru", "lat": -0.3031, "lon": 36.0800, "radius": 30},
            {"name": "Eldoret", "lat": 0.5143, "lon": 35.2698, "radius": 25},
            {"name": "Meru", "lat": 0.0467, "lon": 37.6556, "radius": 20},
            {"name": "Kilifi", "lat": -3.5110, "lon": 39.9094, "radius": 20},
            {"name": "Turkana", "lat": 3.1190, "lon": 35.5966, "radius": 60},
            {"name": "Central Kenya", "lat": -0.5000, "lon": 36.5000, "radius": 40},
            {"name": "Rift Valley", "lat": 0.5000, "lon": 35.5000, "radius": 80}
        ]
        
        return clickable_areas
    
    @staticmethod
    def handle_area_selection():
        """エリア選択UIを表示"""
        
        st.sidebar.subheader("🎯 地域選択")
        st.sidebar.info("地図上でクリックする代わりに、プリセット地域を選択できます")
        
        areas = InteractiveMapHandler.create_clickable_areas()
        
        area_names = ["選択してください"] + [area["name"] for area in areas]
        selected_area_name = st.sidebar.selectbox("分析対象地域", area_names)
        
        if selected_area_name != "選択してください":
            selected_area = next(area for area in areas if area["name"] == selected_area_name)
            
            # セッション状態に保存
            st.session_state.map_click_lat = selected_area["lat"]
            st.session_state.map_click_lon = selected_area["lon"]
            
            return {
                'last_clicked': {
                    'lat': selected_area["lat"],
                    'lng': selected_area["lon"]
                }
            }
        
        return {'last_clicked': None}