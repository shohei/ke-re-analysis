import streamlit as st
import folium
import tempfile
import os
from typing import Dict, List, Tuple, Optional
import streamlit.components.v1 as components

class SimpleMapDisplay:
    """Simple map display class (alternative to streamlit-folium)"""
    
    def __init__(self):
        pass
    
    def display_folium_map(self, folium_map: folium.Map, width: int = 700, height: int = 500) -> Dict:
        """Display Folium map in HTML format"""
        
        # Save map to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8') as tmp_file:
            # Save map as HTML
            folium_map.save(tmp_file.name)
            
            # Read HTML file
            with open(tmp_file.name, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            # Delete temporary file
            os.unlink(tmp_file.name)
            
            # Add click functionality with custom HTML
            enhanced_html = self._add_click_functionality(html_content, width, height)
            
            # Display in Streamlit
            components.html(enhanced_html, width=width, height=height, scrolling=False)
            
            # Get click information (simple implementation)
            return self._get_click_data()
    
    def _add_click_functionality(self, html_content: str, width: int, height: int) -> str:
        """Add map click functionality to HTML"""
        
        # Add custom JavaScript
        click_js = f"""
        <script>
        let clickedLocation = null;
        
        // Handle map click events
        function onMapClick(e) {{
            clickedLocation = {{
                lat: e.latlng.lat,
                lng: e.latlng.lng
            }};
            
            // Send information to Streamlit
            window.parent.postMessage({{
                type: 'mapClick',
                data: clickedLocation
            }}, '*');
            
            console.log('Map clicked at:', clickedLocation);
        }}
        
        // Add event listener after map initialization
        setTimeout(function() {{
            if (typeof map !== 'undefined') {{
                map.on('click', onMapClick);
            }}
        }}, 1000);
        </script>
        """
        
        # Modify HTML to add JavaScript
        if '</body>' in html_content:
            html_content = html_content.replace('</body>', f'{click_js}</body>')
        else:
            html_content += click_js
        
        return html_content
    
    def _get_click_data(self) -> Dict:
        """Get click information (from session state)"""
        
        # Get click information from session state
        if 'map_click_lat' in st.session_state and 'map_click_lon' in st.session_state:
            return {
                'last_clicked': {
                    'lat': st.session_state.map_click_lat,
                    'lng': st.session_state.map_click_lon
                }
            }
        
        return {'last_clicked': None}

class InteractiveMapHandler:
    """Interactive map operation handling"""
    
    @staticmethod
    def create_clickable_areas() -> List[Dict]:
        """Define clickable areas"""
        
        # Define major regions of Kenya as clickable areas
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
        """Display area selection UI"""
        
        st.sidebar.subheader("🎯 Region Selection")
        st.sidebar.info("Instead of clicking on the map, you can select preset regions")
        
        areas = InteractiveMapHandler.create_clickable_areas()
        
        area_names = ["Please select"] + [area["name"] for area in areas]
        selected_area_name = st.sidebar.selectbox("Analysis Target Region", area_names)
        
        if selected_area_name != "Please select":
            selected_area = next(area for area in areas if area["name"] == selected_area_name)
            
            # Save to session state
            st.session_state.map_click_lat = selected_area["lat"]
            st.session_state.map_click_lon = selected_area["lon"]
            
            return {
                'last_clicked': {
                    'lat': selected_area["lat"],
                    'lng': selected_area["lon"]
                }
            }
        
        return {'last_clicked': None}