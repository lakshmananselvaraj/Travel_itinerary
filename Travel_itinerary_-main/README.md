# Travel Itinerary Generator

A Flask web application that generates personalized travel itineraries using Google's Gemini AI.

## Features

- Generate detailed travel itineraries based on preferences
- Smart caching to reduce API calls
- Robust error handling with retry logic
- Rate limiting protection
- Mobile-responsive design
- PDF download capability

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure API Key**
   - Copy `.env.template` to `.env`
   - Get your Gemini API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Replace `your_gemini_api_key_here` with your actual API key in the `.env` file

3. **Run the Application**
   ```bash
   python app.py
   ```

## Handling Quota Issues

### What is the ResourceExhausted Error?

The `ResourceExhausted` error occurs when you exceed Google Gemini API quota limits. This can happen due to:

- **Free Tier Limits**: 15 requests per minute, 1,500 requests per day
- **Token Limits**: Limited input/output tokens per minute
- **Concurrent Requests**: Too many simultaneous requests

### Solutions Implemented

1. **Model Optimization**: Switched from `gemini-1.5-pro` to `gemini-1.5-flash` for better quota efficiency
2. **Smart Caching**: Identical requests are cached to avoid redundant API calls
3. **Retry Logic**: Automatic retries with exponential backoff
4. **Error Handling**: User-friendly error messages with recovery suggestions

### Managing Quotas

1. **Check Cache Status**: Visit `/cache-status` to see current cache usage
2. **Clear Cache**: Visit `/clear-cache` to reset the cache
3. **Monitor Usage**: Check your [Google AI Studio quota dashboard](https://aistudio.google.com/app/quotas)

### Best Practices

- **Wait Between Requests**: Allow a few seconds between generating itineraries
- **Use Specific Inputs**: More specific requests lead to better caching
- **Upgrade Plan**: Consider upgrading to Gemini Pro for higher limits

### Troubleshooting

#### Error: "You exceeded your current quota"
1. Wait for quota to reset (usually 1 hour for free tier)
2. Clear cache to remove any cached error messages
3. Try again with the same inputs (will use cache if available)
4. Consider upgrading to a paid plan

#### Error: "GEMINI_API_KEY is not set"
1. Ensure your `.env` file exists in the project root
2. Verify the API key is correctly set in the `.env` file
3. Restart the application after making changes

## Configuration

Edit `config.py` to adjust:

- `MAX_RETRIES`: Number of retry attempts (default: 3)
- `BASE_RETRY_DELAY`: Initial delay between retries (default: 1 second)
- `MAX_RETRY_DELAY`: Maximum delay between retries (default: 30 seconds)
- `DEFAULT_MODEL`: AI model to use (default: "models/gemini-1.5-flash")

## API Endpoints

- `/` - Main page for generating itineraries
- `/cache-status` - View cache statistics
- `/clear-cache` - Clear the application cache

## Tech Stack

- **Backend**: Flask (Python)
- **AI**: Google Gemini API
- **Frontend**: HTML, CSS, JavaScript
- **PDF Generation**: jsPDF
- **Environment**: python-dotenv

## License

This project is for educational purposes. Please review Google's Gemini API terms of service for commercial use.
