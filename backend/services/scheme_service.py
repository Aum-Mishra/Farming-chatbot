"""
Scheme Service: Load and retrieve government schemes based on farmer queries
Handles scheme filtering by crop, state, farmer category
"""

import pandas as pd
import os
from typing import List, Dict, Any, Optional
import json
from datetime import datetime

class SchemeService:
    def __init__(self):
        self.schemes_df = None
        self.loaded = False
        self.load_schemes()
    
    def load_schemes(self):
        """Load schemes_export.csv into memory"""
        try:
            csv_path = os.path.join(os.path.dirname(__file__), '..', '..', 'schemes_export.csv')
            if os.path.exists(csv_path):
                self.schemes_df = pd.read_csv(csv_path)
                self.schemes_df = self.schemes_df.fillna('')  # Replace NaN with empty string
                self.loaded = True
                print(f"[OK] Scheme Service: Loaded {len(self.schemes_df)} schemes from CSV")
            else:
                print(f"[WARN] Scheme Service: CSV not found at {csv_path}")
                self.loaded = False
        except Exception as e:
            print(f"[ERROR] Scheme Service: Error loading schemes: {e}")
            self.loaded = False
    
    def detect_scheme_intent(self, query: str) -> bool:
        """Detect if query is about government schemes"""
        scheme_keywords = [
            'scheme', 'yojana', 'subsidy', 'loan', 'subsidy', 'grant',
            'government scheme', 'govt scheme', 'help', 'support', 'benefit',
            'eligibility', 'apply', 'registration', 'assistance', 'aid',
            'compensation', 'insurance', 'support scheme', 'government program',
            'pm-kisan', 'fasal bima', 'credit', 'fund', 'financial support'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in scheme_keywords)
    
    def extract_context(self, query: str) -> Dict[str, str]:
        """Extract crop, state, and farmer type from query"""
        context = {
            'crop': '',
            'state': '',
            'farmer_type': '',
            'original_query': query
        }
        
        # Farmer types
        farmer_types = ['small', 'marginal', 'large', 'landless', 'tenant', 'cooperative']
        for ft in farmer_types:
            if ft in query.lower():
                context['farmer_type'] = ft
                break
        
        # Common crops
        crops = ['rice', 'wheat', 'maize', 'sugarcane', 'cotton', 'soybean', 
                 'pulses', 'onion', 'potato', 'tomato', 'groundnut', 'mustard',
                 'bajra', 'jowar', 'barley', 'lentil', 'chickpea', 'spices']
        for crop in crops:
            if crop in query.lower():
                context['crop'] = crop.capitalize()
                break
        
        # States
        states = ['maharashtra', 'punjab', 'haryana', 'uttar pradesh', 'rajasthan',
                  'madhya pradesh', 'karnataka', 'kerala', 'tamil nadu', 'assam',
                  'west bengal', 'bihar', 'jasndhra pradesh', 'telangana', 'odisha',
                  'chhattisgarh', 'jharkhand', 'himachal', 'uttarakhand', 'goa',
                  'tripura', 'mizoram', 'manipur', 'nagaland', 'meghalaya']
        
        query_lower = query.lower()
        for state in states:
            if state in query_lower:
                context['state'] = state.title()
                break
        
        return context
    
    def filter_schemes(self, context: Dict[str, str]) -> List[Dict[str, Any]]:
        """Filter schemes based on extracted context"""
        if not self.loaded or self.schemes_df is None:
            return []
        
        filtered_df = self.schemes_df.copy()
        
        # Filter by state
        if context['state']:
            state_filter = (filtered_df['States'].str.contains(context['state'], case=False, na=False)) | \
                           (filtered_df['States'] == 'ALL') | \
                           (filtered_df['States'] == '')
            filtered_df = filtered_df[state_filter]
        else:
            # If no state mentioned, include ALL schemes
            filtered_df = self.schemes_df.copy()
        
        # Filter by crop
        if context['crop']:
            crop_filter = (filtered_df['Crops'].str.contains(context['crop'], case=False, na=False)) | \
                          (filtered_df['Crops'] == '')
            filtered_df = filtered_df[crop_filter]
        
        # Convert to list of dicts
        schemes = []
        for idx, row in filtered_df.iterrows():
            scheme = {
                'name': str(row['Name']) if row['Name'] else 'Unknown',
                'type': str(row['Type']) if row['Type'] else 'General',
                'benefit': str(row['Benefit']) if row['Benefit'] else 'Assistance provided',
                'link': str(row['Link']) if row['Link'] else '#',
                'crops': str(row['Crops']) if row['Crops'] else 'Multiple',
                'states': str(row['States']) if row['States'] else 'All',
                'categories': str(row['Categories']) if row['Categories'] else 'General',
                'irrigation': str(row['Irrigation']) if row['Irrigation'] else 'N/A',
                'min_area': str(row['Min Area (ha)']) if row['Min Area (ha)'] else 'N/A',
                'max_area': str(row['Max Area (ha)']) if row['Max Area (ha)'] else 'N/A'
            }
            schemes.append(scheme)
        
        return schemes
    
    def rank_schemes(self, schemes: List[Dict], context: Dict[str, str]) -> List[Dict]:
        """Rank schemes by relevance"""
        scores = []
        
        for scheme in schemes:
            score = 0
            
            # Exact crop match
            if context['crop'] and context['crop'].lower() in scheme['crops'].lower():
                score += 30
            
            # Any crop mentioned in scheme
            elif scheme['crops'] != 'Multiple' and scheme['crops'] != '':
                score += 10
            
            # Exact state match
            if context['state'] and context['state'].lower() in scheme['states'].lower():
                score += 25
            
            # All states
            elif 'all' in scheme['states'].lower():
                score += 15
            
            # Type match (income_support, insurance)
            if 'income' in context['original_query'].lower() and 'income' in scheme['type'].lower():
                score += 20
            elif 'insurance' in context['original_query'].lower() and 'insurance' in scheme['type'].lower():
                score += 20
            elif 'loan' in context['original_query'].lower() and 'credit' in scheme['type'].lower():
                score += 20
            
            scores.append((scheme, score))
        
        # Sort by score descending
        ranked = sorted(scores, key=lambda x: x[1], reverse=True)
        return [scheme for scheme, score in ranked]
    
    def get_schemes(self, query: str) -> Dict[str, Any]:
        """Main method to get relevant schemes for a query"""
        if not self.loaded:
            return {
                'status': 'error',
                'message': 'Scheme database not loaded',
                'schemes': []
            }
        
        # Extract context
        context = self.extract_context(query)
        
        # Filter schemes
        filtered = self.filter_schemes(context)
        
        # Rank schemes
        ranked = self.rank_schemes(filtered, context)
        
        # Return top 2 schemes
        top_schemes = ranked[:2] if ranked else []
        
        result = {
            'status': 'success' if top_schemes else 'no_match',
            'message': f"Found {len(top_schemes)} relevant scheme(s)" if top_schemes else "No schemes found for your query",
            'schemes': top_schemes,
            'context_detected': {
                'crop': context['crop'] if context['crop'] else 'Not specified',
                'state': context['state'] if context['state'] else 'Not specified',
                'farmer_type': context['farmer_type'] if context['farmer_type'] else 'General'
            }
        }
        
        return result
    
    def format_scheme_response(self, scheme: Dict[str, Any]) -> str:
        """Format scheme data for chat display"""
        response = f"""
**📋 Scheme Name:** {scheme['name']}
**💰 Type:** {scheme['type']}
**📝 Benefit:** {scheme['benefit']}
**🏛️ Eligibility:** {scheme['categories'] if scheme['categories'] != 'General' else 'All eligible farmers'}
**🌾 Applicable Crops:** {scheme['crops']}
**📍 States:** {scheme['states']}
**🔗 Official Link:** [{scheme['name']}]({scheme['link']})
"""
        return response.strip()


# Initialize global instance
scheme_service = SchemeService()
