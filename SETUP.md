# Setup Guide for Gemini Integration

## Getting Your Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

## Setting Up the API Key

### Option 1: Environment Variable (Recommended)

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

**Windows (Command Prompt):**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY=your_api_key_here
```

To make it permanent, add to your `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export GEMINI_API_KEY="your_api_key_here"' >> ~/.bashrc
source ~/.bashrc
```

### Option 2: Enter When Prompted

The application will prompt you to enter the API key when you run it if it's not set as an environment variable.

### Option 3: Pass as Parameter (Programmatic)

```python
from travel_planner import TravelPlannerAgent

agent = TravelPlannerAgent(api_key="your_api_key_here")
```

## Verifying Setup

Run the application:
```bash
python main.py
```

If Gemini is properly configured, you should see:
```
✓ Gemini AI initialized successfully
🤖 Getting AI recommendations for [destination]...
✓ Received X AI-recommended activities
```

If not configured, you'll see:
```
Warning: GEMINI_API_KEY not found...
Continuing in fallback mode without AI features
```

The application will still work in fallback mode, but without AI-powered features.

## Features Enabled with Gemini

- ✅ Destination-specific activity recommendations
- ✅ Intelligent itinerary insights and suggestions
- ✅ Context-aware activity suggestions based on destination
- ✅ Budget optimization recommendations

## Troubleshooting

**Issue: "google-generativeai not installed"**
- Solution: Run `pip install google-generativeai`

**Issue: "Could not initialize Gemini"**
- Check that your API key is correct
- Ensure you have internet connection
- Verify the API key has proper permissions

**Issue: "Could not get Gemini recommendations"**
- The app will continue in fallback mode
- Check your internet connection
- Verify API key is valid and has quota remaining

