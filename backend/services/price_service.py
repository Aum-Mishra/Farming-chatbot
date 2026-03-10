"""
Price Service: Load and retrieve crop mandi prices
Handles price filtering by crop, state, and market
"""

import pandas as pd
import os
from typing import List, Dict, Any, Optional
import re

class PriceService:
    def __init__(self):
        self.prices_df = None
        self.loaded = False
        self.load_prices()
    
    def load_prices(self):
        """Load mand_price.csv into memory"""
        try:
            csv_path = os.path.join(os.path.dirname(__file__), '..', '..', 'mand_price.csv')
            if os.path.exists(csv_path):
                self.prices_df = pd.read_csv(csv_path)
                self.prices_df = self.prices_df.fillna('')
                self.loaded = True
                print(f"[OK] Price Service: Loaded {len(self.prices_df)} price records from CSV")
            else:
                print(f"[WARN] Price Service: CSV not found at {csv_path}")
                self.loaded = False
        except Exception as e:
            print(f"[ERROR] Price Service: Error loading prices: {e}")
            self.loaded = False
    
    def detect_price_intent(self, query: str) -> bool:
        """Detect if query is about mandi prices"""
        price_keywords = [
            'price', 'rate', 'cost', 'mandi', 'market price', 'today price',
            'bhav', 'दाम', 'मूल्य', 'किमत', 'rate today', 'current price',
            'tomorrow price', 'yesterday price', 'price today', 'how much',
            'what is price', 'market rate', 'commodity price', 'value',
            'wholesale', 'selling price', 'buying price'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in price_keywords)
    
    def normalize_crop_name(self, crop: str) -> str:
        """Normalize crop name to match CSV"""
        import re
        crop_lower = crop.lower()
        
        # Crop name mappings
        crop_map = {
            'rice': ['rice', 'chawal', 'चावल'],
            'wheat': ['wheat', 'gehun', 'गेहूं', 'gehu'],
            'maize': ['maize', 'corn', 'makka', 'मक्का'],
            'bajra': ['bajra', 'pearl millet', 'cumbu', 'बाजरा'],
            'jowar': ['jowar', 'sorghum', 'ज्वार'],
            'onion': ['onion', 'pyaz', 'प्याज'],
            'potato': ['potato', 'aloo', 'आलू'],
            'tomato': ['tomato', 'tamatar', 'टमाटर'],
            'cotton': ['cotton', 'kapas', 'कपास'],
            'sugarcane': ['sugarcane', 'ganna', 'गन्ना'],
            'groundnut': ['groundnut', 'peanut', 'moongphali', 'मूंगफली'],
            'pulses': ['pulse', 'dal', 'दाल', 'lentil', 'chickpea', 'chana', 'मसूर'],
        }
        
        for standard_crop, aliases in crop_map.items():
            for alias in aliases:
                # Use word boundaries to avoid "rice" matching in "wheat"
                if re.search(r'\b' + re.escape(alias.lower()) + r'\b', crop_lower):
                    return standard_crop.capitalize()
        
        return crop.capitalize()
    
    def extract_crop_and_state(self, query: str) -> Dict[str, str]:
        """Extract crop and state from query"""
        import re
        context = {
            'crop': '',
            'state': ''
        }
        
        # Common crops
        crops = ['rice', 'wheat', 'maize', 'corn', 'bajra', 'jowar', 'onion', 
                 'potato', 'tomato', 'cotton', 'sugarcane', 'groundnut', 'peanut',
                 'pulse', 'dal', 'lentil', 'chickpea', 'chana', 'soybean', 'mustard',
                 'barley', 'moongphali']
        
        query_lower = query.lower()
        
        # Find crop - use word boundaries to avoid matching "rice" in "wheat"
        for crop in crops:
            # Use word boundary regex to match whole words only
            if re.search(r'\b' + crop + r'\b', query_lower):
                context['crop'] = self.normalize_crop_name(crop)
                break
        
        # Find state
        states = ['maharashtra', 'punjab', 'haryana', 'uttar pradesh', 'rajasthan',
                  'madhya pradesh', 'karnataka', 'kerala', 'tamil nadu', 'assam',
                  'west bengal', 'bihar', 'andhra pradesh', 'telangana', 'odisha',
                  'chhattisgarh', 'jharkhand', 'himachal', 'uttarakhand', 'goa',
                  'tripura', 'mizoram', 'manipur', 'nagaland', 'meghalaya',
                  'arunachal pradesh', 'sikkim', 'ladakh', 'jammu', 'kashmir']
        
        for state in states:
            # Use word boundaries for states too
            if re.search(r'\b' + state + r'\b', query_lower):
                context['state'] = state.upper().replace(' ', '_')
                break
        
        return context
    
    def get_prices(self, query: str) -> Dict[str, Any]:
        """Get relevant mandi prices for a query"""
        if not self.loaded or self.prices_df is None:
            return {
                'status': 'error',
                'message': 'Price database not loaded',
                'prices': [],
                'next_step': 'Please ask about government schemes or try again later.'
            }
        
        # Extract crop and state
        context = self.extract_crop_and_state(query)
        
        if not context['crop']:
            return {
                'status': 'no_crop',
                'message': 'Could not identify the crop in your query',
                'prices': [],
                'next_step': 'Please mention which crop price you want to know (e.g., rice, wheat, cotton).',
                'crops_available': self.get_available_crops()
            }
        
        # ✅ FIX: Map normalized crop names to CSV commodity names
        commodity_map = {
            'Rice': ['Paddy', 'Rice'],
            'Wheat': ['Wheat'],
            'Maize': ['Maize', 'Corn'],
            'Bajra': ['Bajra', 'Pearl Millet'],
            'Jowar': ['Jowar', 'Sorghum'],
            'Onion': ['Onion'],
            'Potato': ['Potato'],
            'Tomato': ['Tomato'],
            'Cotton': ['Cotton'],
            'Sugarcane': ['Sugarcane'],
            'Groundnut': ['Groundnut', 'Peanut'],
            'Pulses': ['Arhar', 'Bengal Gram', 'Black Gram', 'Green Gram', 'Lentil'],
            'Soyabean': ['Soyabean', 'Soybean'],
            'Mustard': ['Mustard'],
            'Sunflower': ['Sunflower']
        }
        
        # Get CSV commodity names to search for
        csv_commodities = commodity_map.get(context['crop'], [context['crop']])
        
        # Filter by crop using multiple commodity names
        filtered_df = self.prices_df[
            self.prices_df['Commodity'].str.contains('|'.join(csv_commodities), case=False, na=False)
        ]
        
        # Check if crop exists at all
        if len(filtered_df) == 0:
            return {
                'status': 'no_match',
                'message': f"No price data found for {context['crop']}",
                'prices': [],
                'next_step': 'Try asking about a different crop or check available crops.',
                'crops_available': self.get_available_crops()
            }
        
        # Try to filter by state if mentioned
        requested_state = None
        state_available = True
        if context['state']:
            requested_state = context['state']
            state_filtered = filtered_df[
                filtered_df['State'].str.upper() == context['state']
            ]
            if len(state_filtered) > 0:
                filtered_df = state_filtered
            else:
                # Requested state not available, but crop exists in other states
                state_available = False
                # Keep filtered_df as is (all states for this crop)
        
        # Convert to price objects
        prices = []
        for idx, row in filtered_df.iterrows():
            price_obj = {
                'crop': str(row['Commodity']),
                'state': str(row['State']).replace('_', ' ').title(),
                'min_price': float(row['Min_Price']) if row['Min_Price'] else 0,
                'max_price': float(row['Max_Price']) if row['Max_Price'] else 0,
                'model_price': float(row['Model_Price']) if row['Model_Price'] else 0,
                'date': str(row['Date']),
                'arrival': float(row['Arrival']) if row['Arrival'] else 0,
                'trend': str(row['Trend']).lower() if row['Trend'] else 'stable'
            }
            prices.append(price_obj)
        
        # Rank by most recent and highest relevance
        prices.sort(key=lambda x: (x['arrival'], x['model_price']), reverse=True)
        
        # Return top 3
        top_prices = prices[:3]
        
        # Determine query context for response
        if requested_state and not state_available:
            query_state = f"{requested_state.replace('_', ' ').title()} (not available, showing {', '.join(set([p['state'] for p in top_prices]))})"
        else:
            query_state = context['state'].replace('_', ' ').title() if context['state'] else 'All States'
        
        result = {
            'status': 'success',
            'message': f"Found {len(top_prices)} market(s) for {context['crop']}",
            'prices': top_prices,
            'query_context': {
                'crop': context['crop'],
                'state': query_state
            },
            'state_warning': requested_state and not state_available
        }
        
        return result
    
    def get_available_crops(self) -> List[str]:
        """Get list of available crops"""
        if not self.loaded or self.prices_df is None:
            return []
        
        crops = self.prices_df['Commodity'].unique().tolist()
        return list(set(crops))[:10]  # Return first 10 unique crops
    
    def get_available_states_for_crop(self, crop: str) -> List[str]:
        """Get available states for a specific crop"""
        if not self.loaded or self.prices_df is None:
            return []
        
        # Find rows matching the crop
        crop_df = self.prices_df[
            self.prices_df['Commodity'].str.contains(crop, case=False, na=False)
        ]
        
        if len(crop_df) == 0:
            return []
        
        states = crop_df['State'].unique().tolist()
        return sorted(states)
    
    def format_price_response(self, price: Dict[str, Any]) -> str:
        """Format price data for chat display"""
        trend_emoji = '📈' if price['trend'] == 'up' else '📉' if price['trend'] == 'down' else '➡️'
        
        response = f"""
**🌾 Crop:** {price['crop']}
**📍 State:** {price['state']}
**💹 Modal Price:** ₹{price['model_price']:.0f} per quintal
**📊 Price Range:** ₹{price['min_price']:.0f} - ₹{price['max_price']:.0f}
**📅 Date:** {price['date']}
**📈 Trend:** {trend_emoji} {price['trend'].capitalize()}
**🚚 Arrival (MT):** {price['arrival']:.1f}
"""
        return response.strip()
    
    def format_bulk_prices(self, prices: List[Dict[str, Any]]) -> str:
        """Format multiple prices for display"""
        if not prices:
            return "No price data available."
        
        header = "📋 **Mandi Prices Available:**\n\n"
        items = []
        
        for i, price in enumerate(prices, 1):
            trend_emoji = '📈' if price['trend'] == 'up' else '📉' if price['trend'] == 'down' else '➡️'
            item = f"""{i}. **{price['state']}** | ₹{price['model_price']:.0f}/qt {trend_emoji}"""
            items.append(item)
        
        return header + "\n".join(items)


# Initialize global instance
price_service = PriceService()
