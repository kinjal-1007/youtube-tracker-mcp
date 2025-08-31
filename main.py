from mcp.server.fastmcp import FastMCP
import logging, asyncio, re
from datetime import datetime, timedelta
from playwright.async_api import async_playwright

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("youtube-tracker")

mcp = FastMCP("YouTubeTracker")

_playwright_instance = None
_browser_instance = None

FAV_CHANNELS = [
    "codebasics",
    "krishnaik06", 
    "GregIsenberg",
    "ConfluentDeveloper",
    "AK_devving",
    "ArshGoyal",
    "WebDevSimplified",
    "mrdbourke",
    "TinaHuang1",
    "mohammadfraz"
]

async def get_browser():
    global _playwright_instance, _browser_instance
    if _playwright_instance is None:
        _playwright_instance = await async_playwright().start()
    if _browser_instance is None or not _browser_instance.is_connected():
        # 🔧 Add user agent and other options to avoid detection
        _browser_instance = await _playwright_instance.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-blink-features=AutomationControlled',
                '--disable-web-security',
                '--disable-dev-shm-usage'
            ]
        )
    return _browser_instance

def parse_time(text: str) -> datetime:
    now = datetime.utcnow()
    text = text.lower().strip()
    
    # Handle different time formats
    time_patterns = [
        (r'(\d+)\s*day', lambda x: now - timedelta(days=int(x))),
        (r'(\d+)\s*hour', lambda x: now - timedelta(hours=int(x))),
        (r'(\d+)\s*week', lambda x: now - timedelta(weeks=int(x))),
        (r'(\d+)\s*month', lambda x: now - timedelta(days=30*int(x))),
        (r'(\d+)\s*year', lambda x: now - timedelta(days=365*int(x)))
    ]
    
    for pattern, calc in time_patterns:
        match = re.search(pattern, text)
        if match:
            return calc(match.group(1))
    
    return now

@mcp.tool()
async def get_recent_videos() -> dict:
    """
    Fetch long-form videos uploaded in the last 15 days
    from your favorite YouTubers (predefined in server).
    """
    browser = await get_browser()
    # 🔧 Set user agent to avoid bot detection
    context = await browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    
    results = {}

    for handle in FAV_CHANNELS:
        logger.info(f"Processing channel: {handle}")
        page = await context.new_page()
        
        try:
            # 🔧 Navigate and wait for proper loading
            url = f"https://www.youtube.com/@{handle}/videos"
            await page.goto(url, timeout=60000, wait_until="networkidle")
            
            # 🔧 Wait for page to fully load and try multiple selectors
            await asyncio.sleep(3)  # Give page time to render
            
            # Try different selectors that YouTube might use
            video_selectors = [
                "ytd-rich-item-renderer",
                "ytd-grid-video-renderer", 
                "div#contents ytd-rich-item-renderer",
                "[data-video-id]"
            ]
            
            videos = []
            for selector in video_selectors:
                try:
                    await page.wait_for_selector(selector, timeout=10000)
                    videos = await page.query_selector_all(selector)
                    if videos:
                        logger.info(f"Found {len(videos)} videos using selector: {selector}")
                        break
                except:
                    continue
            
            if not videos:
                logger.warning(f"No videos found for {handle}")
                results[handle] = []
                await page.close()
                continue

            channel_videos = []
            
            for i, video in enumerate(videos[:30]):  # Limit to first 30
                try:
                    # 🔧 Try multiple title selectors
                    title_selectors = [
                        "#video-title",
                        "h3 a",
                        ".ytd-rich-grid-media #video-title",
                        "a#video-title-link"
                    ]
                    
                    title_el = None
                    link_el = None
                    
                    for selector in title_selectors:
                        title_el = await video.query_selector(selector)
                        if title_el:
                            link_el = title_el
                            break
                    
                    if not title_el:
                        continue
                    
                    title = await title_el.inner_text()
                    link = await link_el.get_attribute("href")
                    
                    # Skip shorts
                    if link and "/shorts/" in link:
                        continue
                    
                    # 🔧 Try multiple metadata selectors
                    metadata_selectors = [
                        "#metadata-line span",
                        ".ytd-video-meta-block span",
                        "[aria-label*='views'], [aria-label*='ago']"
                    ]
                    
                    views = "N/A"
                    time_text = "Unknown"
                    
                    for selector in metadata_selectors:
                        meta_elements = await video.query_selector_all(selector)
                        if len(meta_elements) >= 2:
                            try:
                                views = await meta_elements[0].inner_text()
                                time_text = await meta_elements[1].inner_text()
                                break
                            except:
                                continue
                    
                    # Parse upload time
                    upload_date = parse_time(time_text)
                    days_old = (datetime.utcnow() - upload_date).days
                    
                    if days_old > 15:
                        continue
                    
                    channel_videos.append({
                        "title": title.strip(),
                        "link": f"https://www.youtube.com{link}" if link else None,
                        "views": views.strip() if views else "N/A",
                        "uploaded": time_text.strip(),
                        "days_ago": days_old
                    })
                    
                except Exception as e:
                    logger.debug(f"Error processing video {i} for {handle}: {e}")
                    continue
            
            results[handle] = channel_videos
            logger.info(f"Found {len(channel_videos)} recent videos for {handle}")
            
        except Exception as e:
            logger.error(f"Error processing channel {handle}: {e}")
            results[handle] = []
            
        finally:
            await page.close()
            # Small delay between channels
            await asyncio.sleep(2)
    
    await context.close()
    return results

# Cleanup
async def cleanup():
    global _browser_instance, _playwright_instance
    if _browser_instance:
        await _browser_instance.close()
    if _playwright_instance:
        await _playwright_instance.stop()

if __name__ == "__main__":
    logger.info("Starting YouTube Tracker MCP...")
    try:
        mcp.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        asyncio.run(cleanup())