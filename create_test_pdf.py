"""
Create a valid, realistic wheat farming PDF for testing
"""

try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch
except ImportError:
    print("Installing reportlab...")
    import subprocess
    subprocess.check_call(["pip", "install", "reportlab"])
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch

from pathlib import Path

def create_wheat_farming_pdf():
    """Create a realistic wheat farming PDF"""
    
    pdf_path = Path(__file__).parent / "backend" / "data" / "crops" / "wheat" / "Wheat_Farming_Guide.pdf"
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create PDF
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    width, height = letter
    
    # Title page
    c.setFont("Helvetica-Bold", 24)
    c.drawString(inch, height - inch, "Complete Wheat Farming Guide")
    
    c.setFont("Helvetica", 14)
    y = height - 1.5 * inch
    
    # Content
    content = """Wheat is one of the most important staple crops in the world, providing nutrition and livelihood
to millions of farmers. This guide covers all aspects of wheat farming.

VARIETIES AND SELECTION
Choose wheat varieties based on:
- Your regional climate (cool season crop)
- Soil type (prefers well-drained loam)
- Market demand
- Disease resistance

Popular varieties include:
- HUW 234 - High yielding, disease resistant
- PBW 502 - Winter wheat, good quality
- WH 542 - Large grains, good protein content

LAND PREPARATION
1. Choose fields with good drainage
2. Previous year residue should be cleared
3. Plough field 2-3 times
4. Add 5-10 tons of farm manure per hectare
5. Prepare fine tilth for sowing

SOWING SEASON AND TIME
- Optimal planting: Mid-October to Late November
- Soil temperature: 15-20°C
- Seed rate: 100 kg/hectare for line sowing
- Spacing: 20-25 cm between rows
- Depth: 4-5 cm

FERTILIZER MANAGEMENT
Apply in stages:
- Basal: 50 kg N, 25 kg P2O5, 25 kg K2O per hectare
- Top dressing: 50 kg N at 45 days after sowing
- Additional 50 kg N at grain formation stage

Recommended fertilizers:
- Urea (46% N) for nitrogen
- DAP (46% P2O5) for phosphorus
- MOP (60% K2O) for potassium

IRRIGATION SCHEDULE
Critical irrigation stages:
- CRI (Crown Root Initiation): 20-22 days
- Tillering: 50-60 days
- Jointing: 70-80 days
- Ear emergence: 90-100 days
- Grain filling: 110-120 days

Total water requirement: 45-50 cm for the season

PEST AND DISEASE MANAGEMENT
Common pests:
- Armyworm - Use chlorpyrifos @ 1.5 L/ha
- Aphids - Use dimethoate @ 0.03%
- Grasshoppers - Mechanical control or carbaryl

Diseases:
- Loose smut - Use carbendazim seed treatment
- Rusting - Spray mancozeb @ 0.1% at first sign
- Karnal bunt - Follow crop rotation

WEED MANAGEMENT
- Pre-sowing: Paraquat for zero tillage
- At sowing: Mix with linseed: rice bran mixture
- Post-emergence: 2,4-D @ 0.5 kg/ha at 45 days
- Manual weeding at 60 days if needed

HARVESTING
- Maturity indicators:
  - Grains harden and turn golden
  - Moisture drops to 12-14%
  - Time: Mid-March to Mid-April
- Harvesting: Use combine harvester or manual cut-thresh
- Yield: 40-50 quintals per hectare (average)

POST-HARVEST
- Drying: Spread for 2-3 days until moisture is 10-12%
- Storage: In clean, dry godowns with rodent control
- Treatment: Fumigate with phosphine tablets

ECONOMICS
Approximate costs per hectare:
- Land preparation: Rs 3,000-5,000
- Seeds: Rs 1,500-2,000
- Fertilizers: Rs 6,000-8,000
- Pesticides: Rs 2,000-3,000
- Labor: Rs 8,000-10,000
- Irrigation: Rs 5,000-7,000

Expected returns:
- Yield: 45 quintals/hectare
- Price: Rs 2,000-2,500/quintal
- Gross income: Rs 90,000-112,500/hectare
- Net profit: Rs 60,000-80,000/hectare

SOIL TESTING RECOMMENDATIONS
Before planting:
- Test nitrogen, phosphorus, potassium levels
- Check pH (ideal: 7-7.5)
- Test for deficiency of micronutrients
- Soil organic matter should be 2-3%

Based on test results, adjust fertilizer application accordingly.

CLIMATE CONSIDERATIONS
Temperature:
- Optimal: 15-25°C
- Minimum germination: 5°C
- Maximum tolerance: 30°C

Rainfall:
- Optimal: 40-60 cm during season
- Excessive rain causes rust and fungal disease
- Drought stress reduces grain filling

CROP ROTATION
Recommended rotation for sustainable farming:
Year 1: Wheat
Year 2: Legume (peas, chickpea, lentil)
Year 3: Summer crop (rice, maize)

This breaks pest cycle and improves soil nitrogen through legume fixation.

QUALITY MAINTENANCE
For premium market prices:
- Avoid mixing different varieties
- Harvest at proper maturity
- Clean grain after threshing
- Store in moisture-proof containers
- Check for insects regularly

GOVERNMENT SCHEMES AND SUPPORT
- Minimum Support Price (MSP) guarantee
- Crop insurance schemes (PM Fasal Bima)
- Subsidy on seeds and fertilizers
- Agricultural extension services
- Training programs for farmers

For more information, contact your local agriculture office or extension center."""
    
    lines = content.split('\n')
    c.setFont("Helvetica", 10)
    
    page_height = height - 2 * inch
    line_height = 12
    current_y = page_height
    
    for line in lines:
        if current_y < inch:
            # New page
            c.showPage()
            c.setFont("Helvetica", 10)
            current_y = page_height
        
        if line.strip():
            c.drawString(0.75 * inch, current_y, line)
            current_y -= line_height
        else:
            current_y -= line_height // 2
    
    c.save()
    print(f"✓ Created realistic test PDF: {pdf_path}")
    print(f"  Size: {pdf_path.stat().st_size / 1024:.1f} KB")
    return pdf_path

if __name__ == "__main__":
    create_wheat_farming_pdf()
