#!/usr/bin/env python3
"""
Instagram Scraper for Fractals Website
Scrapes images from @fractals.live Instagram page and organizes them by content type
"""

import os
import asyncio
import json
import requests
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright
import cv2
import numpy as np
from PIL import Image
import argparse

class FractalsInstagramScraper:
    def __init__(self, download_dir="scraped_images"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        
        # Create category directories
        self.categories = {
            'crowd': 'crowd_shots',
            'dj': 'dj_artists', 
            'venue': 'venue_atmosphere',
            'branding': 'event_branding',
            'behind_scenes': 'behind_scenes',
            'other': 'uncategorized'
        }
        
        for category_dir in self.categories.values():
            (self.download_dir / category_dir).mkdir(exist_ok=True)
    
    async def scrape_instagram_page(self, instagram_url, max_images=50):
        """Scrape images from Instagram page using Playwright"""
        print(f"🔍 Scraping {instagram_url}")
        
        async with async_playwright() as p:
            # Launch browser (headless=False to see what's happening)
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            )
            page = await context.new_page()
            
            try:
                # Navigate to Instagram page
                await page.goto(instagram_url, wait_until="networkidle")
                await asyncio.sleep(3)
                
                # Close any login dialogs
                try:
                    await page.click('button:has-text("Not Now")', timeout=3000)
                except:
                    pass
                
                images_data = []
                scrolls = 0
                max_scrolls = 10
                
                while len(images_data) < max_images and scrolls < max_scrolls:
                    # Get all image elements
                    image_elements = await page.query_selector_all('article img')
                    
                    for img_element in image_elements:
                        if len(images_data) >= max_images:
                            break
                            
                        try:
                            # Get image URL and alt text
                            img_url = await img_element.get_attribute('src')
                            alt_text = await img_element.get_attribute('alt') or ""
                            
                            if img_url and img_url not in [item['url'] for item in images_data]:
                                # Get post link if available
                                post_link = await self.get_post_link(img_element)
                                
                                images_data.append({
                                    'url': img_url,
                                    'alt_text': alt_text,
                                    'post_link': post_link,
                                    'scraped_at': datetime.now().isoformat()
                                })
                                print(f"📸 Found image {len(images_data)}: {alt_text[:50]}...")
                        except Exception as e:
                            print(f"❌ Error processing image: {e}")
                            continue
                    
                    # Scroll down to load more content
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await asyncio.sleep(2)
                    scrolls += 1
                    print(f"📜 Scrolled {scrolls}/{max_scrolls} times, found {len(images_data)} images")
                
                print(f"✅ Scraped {len(images_data)} images")
                return images_data
                
            except Exception as e:
                print(f"❌ Error scraping Instagram: {e}")
                return []
            finally:
                await browser.close()
    
    async def get_post_link(self, img_element):
        """Try to get the post link from the image element"""
        try:
            # Look for parent anchor tag
            post_link_element = await img_element.evaluate_handle(
                "img => img.closest('a[href*=\"/p/\"]')"
            )
            if post_link_element:
                href = await post_link_element.get_attribute('href')
                return f"https://instagram.com{href}" if href else None
        except:
            pass
        return None
    
    def download_image(self, img_url, filename):
        """Download image from URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            response = requests.get(img_url, headers=headers, timeout=10)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            return True
        except Exception as e:
            print(f"❌ Error downloading {img_url}: {e}")
            return False
    
    def classify_image(self, image_path, alt_text=""):
        """Classify image based on content analysis"""
        try:
            # Simple keyword-based classification using alt text and filename
            text_to_analyze = (alt_text + " " + image_path.name).lower()
            
            # DJ/Artist keywords
            if any(word in text_to_analyze for word in ['dj', 'artist', 'performer', 'stage', 'decks', 'mixer', 'turntables']):
                return 'dj'
            
            # Crowd keywords  
            elif any(word in text_to_analyze for word in ['crowd', 'audience', 'dancing', 'people', 'hands up', 'rave']):
                return 'crowd'
            
            # Venue keywords
            elif any(word in text_to_analyze for word in ['lights', 'venue', 'warehouse', 'club', 'laser', 'smoke']):
                return 'venue'
            
            # Branding keywords
            elif any(word in text_to_analyze for word in ['logo', 'flyer', 'poster', 'fractals', 'event', 'party']):
                return 'branding'
            
            # Behind scenes keywords
            elif any(word in text_to_analyze for word in ['setup', 'backstage', 'soundcheck', 'tech', 'production']):
                return 'behind_scenes'
            
            else:
                # Try basic image analysis if OpenCV is available
                return self.analyze_image_content(image_path)
                
        except Exception as e:
            print(f"⚠️ Classification error for {image_path}: {e}")
            return 'other'
    
    def analyze_image_content(self, image_path):
        """Basic image analysis using OpenCV"""
        try:
            # Load image
            img = cv2.imread(str(image_path))
            if img is None:
                return 'other'
            
            # Convert to HSV for better color analysis
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            
            # Analyze colors (red/dark themes = venue/branding)
            red_mask = cv2.inRange(hsv, (0, 50, 50), (10, 255, 255))
            red_ratio = np.sum(red_mask > 0) / (img.shape[0] * img.shape[1])
            
            # Analyze brightness (dark = venue, bright = crowd)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray)
            
            # Simple heuristics
            if red_ratio > 0.1:  # Lots of red = branding/venue
                return 'branding' if brightness > 100 else 'venue'
            elif brightness < 80:  # Dark image = venue
                return 'venue'
            elif brightness > 150:  # Bright image = crowd/outdoor
                return 'crowd'
            else:
                return 'other'
                
        except Exception as e:
            print(f"⚠️ Image analysis error: {e}")
            return 'other'
    
    async def process_images(self, images_data):
        """Download and organize images by category"""
        print(f"📥 Processing {len(images_data)} images...")
        
        results = {category: [] for category in self.categories.keys()}
        
        for i, img_data in enumerate(images_data):
            try:
                # Generate filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"fractals_{timestamp}_{i+1:03d}.jpg"
                temp_path = self.download_dir / filename
                
                # Download image
                if self.download_image(img_data['url'], temp_path):
                    # Classify image
                    category = self.classify_image(temp_path, img_data.get('alt_text', ''))
                    
                    # Move to appropriate category folder
                    category_dir = self.categories.get(category, self.categories['other'])
                    final_path = self.download_dir / category_dir / filename
                    
                    temp_path.rename(final_path)
                    
                    # Store metadata
                    img_data['local_path'] = str(final_path)
                    img_data['category'] = category
                    results[category].append(img_data)
                    
                    print(f"✅ ({i+1}/{len(images_data)}) {filename} → {category}")
                else:
                    print(f"❌ ({i+1}/{len(images_data)}) Failed to download {filename}")
                    
            except Exception as e:
                print(f"❌ Error processing image {i+1}: {e}")
                continue
        
        # Save metadata
        metadata_file = self.download_dir / "scraped_metadata.json"
        with open(metadata_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        # Print summary
        print("\n📊 SCRAPING SUMMARY:")
        for category, images in results.items():
            if images:
                print(f"  {category.upper()}: {len(images)} images")
        
        return results

async def main():
    parser = argparse.ArgumentParser(description='Scrape Fractals Instagram images')
    parser.add_argument('--url', default='https://www.instagram.com/fractals.live/?hl=en', 
                       help='Instagram URL to scrape')
    parser.add_argument('--max-images', type=int, default=50, 
                       help='Maximum number of images to scrape')
    parser.add_argument('--output-dir', default='scraped_images', 
                       help='Output directory for downloaded images')
    
    args = parser.parse_args()
    
    scraper = FractalsInstagramScraper(args.output_dir)
    
    print("🚀 Starting Fractals Instagram Scraper...")
    print(f"📱 Target: {args.url}")
    print(f"🖼️ Max images: {args.max_images}")
    print(f"📁 Output: {args.output_dir}")
    
    # Scrape images
    images_data = await scraper.scrape_instagram_page(args.url, args.max_images)
    
    if images_data:
        # Process and organize images
        results = await scraper.process_images(images_data)
        print(f"\n🎉 Scraping complete! Check '{args.output_dir}' folder for organized images.")
    else:
        print("❌ No images found. Check the Instagram URL or try again later.")

if __name__ == "__main__":
    asyncio.run(main())