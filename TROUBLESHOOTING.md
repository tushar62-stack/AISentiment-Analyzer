# Troubleshooting - Sentiment Analyzer Not Working

## Common Issues and Solutions

### 1. Model Not Loading

**Symptoms:**
- Error message: "Sentiment model not loaded"
- Analysis fails immediately

**Solutions:**
- Make sure you have internet connection (first time model download requires internet)
- Check if transformers library is installed: `pip install transformers torch`
- Check server console for model loading errors
- The model loads when the server starts - wait for "Model loaded successfully!" message

### 2. Analysis Returns Error

**Symptoms:**
- Button shows "Analyzing..." but then shows error
- Browser console shows error

**Solutions:**
- Check server console (terminal) for detailed error messages
- Make sure the text is not empty
- Try a simple test: "I love this product!"
- Check if model is loaded by visiting: `http://127.0.0.1:5001/api/info`

### 3. MongoDB Connection Issues

**Symptoms:**
- Analysis works but history doesn't show
- Error about database connection

**Solutions:**
- MongoDB is optional - analysis will still work without it
- If you want history, make sure MongoDB is running: `mongod`
- Or set `MONGO_URI` environment variable for remote MongoDB

### 4. Server Not Starting

**Symptoms:**
- Port already in use error
- Server crashes on startup

**Solutions:**
- Make sure port 5001 is free (or change PORT in app.py)
- Kill other Flask processes: `taskkill /F /IM python.exe` (Windows)
- Check if all dependencies are installed: `pip install -r requirements.txt`

### 5. Browser Shows Old Content

**Symptoms:**
- Still seeing previous project
- Changes not reflecting

**Solutions:**
- Hard refresh: `Ctrl + Shift + R` or `Ctrl + F5`
- Clear browser cache
- Make sure you're accessing port 5001 (not 5000)
- Check browser console for errors (F12)

## Testing Steps

1. **Check Model Status:**
   ```
   Visit: http://127.0.0.1:5001/api/info
   Should show: "model_status": "loaded"
   ```

2. **Test Analysis:**
   ```
   Visit: http://127.0.0.1:5001/api/test (POST request)
   Or use the test button on homepage
   ```

3. **Check Server Console:**
   - Look for "Model loaded successfully!" message
   - Check for any error messages in red

4. **Check Browser Console:**
   - Press F12 to open developer tools
   - Go to Console tab
   - Look for JavaScript errors

## Quick Fixes

### Reinstall Dependencies
```bash
pip install --upgrade transformers torch flask pymongo
```

### Restart Server
1. Stop the server (Ctrl+C)
2. Start again: `python app.py`

### Clear Browser Cache
- Chrome/Edge: Settings > Privacy > Clear browsing data
- Firefox: Settings > Privacy > Clear Data

## Still Not Working?

1. Check the server console output for specific error messages
2. Check browser console (F12) for JavaScript errors
3. Try the test endpoint: `http://127.0.0.1:5001/api/test`
4. Verify model is loaded: `http://127.0.0.1:5001/api/info`

