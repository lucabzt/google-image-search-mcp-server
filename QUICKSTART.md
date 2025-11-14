# Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment

Copy `.env.example` to `.env` and add your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your API keys:
```env
GCS_DEVELOPER_KEY=AIzaSy...
GCS_CX=017576662512...
```

### 3. Test It Works

```bash
python test_image_search.py
```

### 4. Run the MCP Server

```bash
python image_search_mcp_server.py
```

## 🎯 Key Features Explained

### Parallel Processing Architecture

```
Google Search (1-2s)
    ↓
20 Images Found
    ↓
┌────────────────────────────────────┐
│   Process in Parallel (10 threads)  │
│                                      │
│  Image 1:  ┌──────────┬──────────┐ │
│            │ Get Size │ Get Alt  │ │
│            └──────────┴──────────┘ │
│                                      │
│  Image 2:  ┌──────────┬──────────┐ │
│            │ Get Size │ Get Alt  │ │
│            └──────────┴──────────┘ │
│                                      │
│  ... (up to 10 concurrent)           │
└────────────────────────────────────┘
    ↓
Filter Invalid Images (width/height = -1)
    ↓
Return Valid Results (3-5s total)
```

### What Makes It Fast?

1. **Two-Level Threading**:
   - Level 1: Process 10 images simultaneously
   - Level 2: For each image, fetch size & alt text in parallel

2. **Header-Only Image Reading**:
   - Reads only first 24KB of image
   - Doesn't download entire image
   - Uses `imagesize` library for fast parsing

3. **Smart Filtering**:
   - Discards invalid images immediately
   - Doesn't wait for slow referrer pages if dimensions fail

### Example Results

```
Image Search Results for: 'coffee'
Found 20 images, 18 valid
Search time: 1.23s
Processing time: 3.45s
Total time: 4.68s

================================================================================

Image 1:
  URL: https://example.com/coffee.jpg
  Referrer: https://example.com/page
  Dimensions: 1920x1080
  Alt text: Fresh coffee

Image 2:
  URL: https://example.com/coffee2.jpg
  Referrer: https://example.com/page2
  Dimensions: 1280x720

...
```

For any error conditions (API failure, no results, network timeout), the tool returns:
```
Image Search currently not available
```

## 🔧 Using with Claude Desktop

Add this to your Claude config (`~/Library/Application Support/Claude/claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "google-image-search": {
      "command": "python",
      "args": ["/full/path/to/image_search_mcp_server.py"],
      "env": {
        "GCS_DEVELOPER_KEY": "your_key_here",
        "GCS_CX": "your_cx_here"
      }
    }
  }
}
```

Then restart Claude Desktop and try:
- "Search for clipart images of dogs"
- "Find large photos of sunset"
- "Get me xlarge red images of sports cars"

## 🎨 Search Parameters Reference

### Image Type (`img_type`)
- `clipart` - Clipart images
- `face` - Images with faces
- `lineart` - Line drawings
- `stock` - Stock photos
- `photo` - Photos
- `animated` - Animated images

### Image Size (`img_size`)
- `icon` - Very small
- `small` - Small
- `medium` - Medium
- `large` - Large
- `xlarge` - Extra large
- `xxlarge` - Extra extra large
- `huge` - Huge

### Dominant Color (`img_dominant_color`)
- `black`, `blue`, `brown`, `gray`, `green`
- `orange`, `pink`, `purple`, `red`, `teal`
- `white`, `yellow`

### Color Type (`img_color_type`)
- `color` - Color images
- `gray` - Grayscale
- `mono` - Black and white
- `trans` - Transparent background

## 📊 Performance Tips

### Maximize Speed
- Use on a fast network connection
- Google API usually responds in 1-2 seconds
- Most time is spent on parallel fetching (3-5s)

### Handle Rate Limits
- Google Custom Search has daily quota limits
- Free tier: 100 queries/day
- Paid tier: Up to 10,000 queries/day

### Optimize Results
- More specific queries = better results
- Use image filters to narrow down results
- Alt text availability varies by website

## 🐛 Troubleshooting

### "No images found"
✓ Check API credentials in `.env`
✓ Verify Custom Search Engine is set to "Search the entire web"
✓ Try a different search query

### Missing alt text
✓ This is normal - not all images have alt text
✓ Field is simply omitted if not found
✓ Some websites don't provide alt attributes

### Slow performance
✓ Check network connection
✓ Some referrer pages are slow to load
✓ This is why we have timeout settings (10s)

## 🔐 Security Notes

- API keys should never be committed to git
- Use `.env` for local development
- Use environment variables in production
- The server only reads public web data

## 📚 Additional Resources

- [MCP Documentation](https://modelcontextprotocol.io/)
- [Google Custom Search API](https://developers.google.com/custom-search)
- [FastMCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

## 🎉 Next Steps

1. ✅ Test the basic functionality
2. ✅ Connect to Claude Desktop
3. ✅ Try different search parameters
4. ✅ Build your own MCP tools!

Happy searching! 🔍
