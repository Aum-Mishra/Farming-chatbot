#!/usr/bin/env python3
"""Test to verify the price fix for rice"""

import sys
sys.path.insert(0, 'backend')

from services.price_service import price_service

print("\n" + "="*60)
print("PRICE SERVICE FIX TEST")
print("="*60 + "\n")

# Test rice
print("🔍 Testing 'what is the current price of rice'...\n")
result = price_service.get_prices('what is the current price of rice')

print(f"Status: {result['status']}")
print(f"Message: {result['message']}")

if result.get('prices'):
    print(f"✅ SUCCESS! Found {len(result['prices'])} prices:\n")
    for i, p in enumerate(result['prices'][:3], 1):
        print(f"   {i}. {p['crop']} ({p['state']})")
        print(f"      Min: ₹{p['min_price']:.2f}, Max: ₹{p['max_price']:.2f}")
        print(f"      Model Price: ₹{p['model_price']:.2f} per quintal")
        print(f"      Trend: {p['trend'].upper()}")
        print()
else:
    print(f"❌ FAILED! No prices found")
    print(f"Available crops: {price_service.get_available_crops()}")

print("=" * 60 + "\n")
