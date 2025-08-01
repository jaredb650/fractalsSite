#!/bin/bash

echo "🚀 Setting up Fractals Instagram Scraper..."

# Install Python dependencies
echo "📦 Installing Python packages..."
pip install -r requirements.txt

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium

echo "✅ Setup complete!"
echo ""
echo "🎯 To run the scraper:"
echo "python instagram_scraper.py"
echo ""
echo "📋 Options:"
echo "  --max-images 100     # Scrape up to 100 images"
echo "  --output-dir photos  # Save to 'photos' folder"
echo ""
echo "📁 Images will be organized into:"
echo "  - crowd_shots/       (dancing, audience photos)"
echo "  - dj_artists/        (performers, DJs)"  
echo "  - venue_atmosphere/  (lighting, stage, venue)"
echo "  - event_branding/    (logos, flyers, graphics)"
echo "  - behind_scenes/     (setup, backstage)"
echo "  - uncategorized/     (everything else)"