from flask import Flask, render_template, request
import google.generativeai as genai
import config
import time
import random
import hashlib
from google.api_core.exceptions import ResourceExhausted, GoogleAPIError

app = Flask(__name__)

# Configure Gemini API Key
genai.configure(api_key=config.GEMINI_API_KEY)

# Simple in-memory cache to reduce API calls
itinerary_cache = {}

def clear_cache():
    """Clear the itinerary cache"""
    global itinerary_cache
    itinerary_cache.clear()
    print("Cache cleared")

def get_cache_size():
    """Get the current size of the cache"""
    return len(itinerary_cache)

def generate_itinerary(from_location, destination, days, interests, transport, activities):
    # Create a cache key based on the input parameters
    cache_key = hashlib.md5(
        f"{from_location}-{destination}-{days}-{interests}-{transport}-{activities}".encode()
    ).hexdigest()
    
    # Check if we have a cached result
    if cache_key in itinerary_cache:
        print("Using cached itinerary")
        return itinerary_cache[cache_key]
    
    prompt = f"""
    Create a {days}-day travel itinerary from {from_location} to {destination}. 
    Preferences:
    - Interests: {interests}
    - Activities: {activities} (e.g., Food, Culture, Games, Temples, Party)
    - Preferred Transport: {transport}

    The itinerary should include:
    - Best travel options from {from_location} to {destination} based on {transport}
    - Day-wise places to visit and things to do
    - Local food recommendations
    - Cultural insights and tips
    - Any events, festivals, or experiences happening during travel dates
    """

    # Use the configured model
    model = genai.GenerativeModel(config.DEFAULT_MODEL)
    
    # Retry logic with exponential backoff
    max_retries = config.MAX_RETRIES
    base_delay = config.BASE_RETRY_DELAY
    
    for attempt in range(max_retries):
        try:
            response = model.generate_content([prompt])
            result = response.text if response and response.text else "Error: Could not generate itinerary."
            
            # Cache the successful result
            if result and not result.startswith("Error:"):
                itinerary_cache[cache_key] = result
            
            return result
            
        except ResourceExhausted as e:
            if attempt == max_retries - 1:
                error_message = """
                <div style="color: red; padding: 20px; border: 1px solid red; border-radius: 5px; margin: 20px 0; background-color: #fff5f5;">
                    <h3>⚠️ API Quota Exceeded</h3>
                    <p>We've temporarily exceeded our Google Gemini API quota. This can happen due to:</p>
                    <ul>
                        <li>Too many requests in a short time period</li>
                        <li>Daily quota limits reached</li>
                    </ul>
                    <p><strong>Please try again in a few minutes.</strong></p>
                    <p>If this issue persists, you may need to:</p>
                    <ul>
                        <li>Wait for the quota to reset (usually within an hour)</li>
                        <li>Upgrade to a paid Google AI plan for higher limits</li>
                        <li>Try using fewer details in your request</li>
                    </ul>
                    <p><em>Tip: We've switched to a more efficient model (Gemini Flash) to help reduce quota usage.</em></p>
                </div>
                """
                # Cache the error message temporarily to prevent repeated API calls
                itinerary_cache[cache_key] = error_message
                return error_message
            
            # Exponential backoff with jitter
            delay = min(base_delay * (2 ** attempt) + random.uniform(0, 1), config.MAX_RETRY_DELAY)
            print(f"Rate limit hit, retrying in {delay:.2f} seconds (attempt {attempt + 1}/{max_retries})")
            time.sleep(delay)
            
        except GoogleAPIError as e:
            error_message = f"""
            <div style="color: red; padding: 20px; border: 1px solid red; border-radius: 5px; margin: 20px 0; background-color: #fff5f5;">
                <h3>⚠️ API Error</h3>
                <p>There was an error with the Google Gemini API: {str(e)}</p>
                <p>Please try again later.</p>
            </div>
            """
            return error_message
            
        except Exception as e:
            error_message = f"""
            <div style="color: red; padding: 20px; border: 1px solid red; border-radius: 5px; margin: 20px 0; background-color: #fff5f5;">
                <h3>⚠️ Unexpected Error</h3>
                <p>An unexpected error occurred: {str(e)}</p>
                <p>Please try again later.</p>
            </div>
            """
            return error_message
    
    return "Error: Could not generate itinerary after multiple attempts."

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        from_location = request.form["from_location"]
        destination = request.form["destination"]
        days = request.form["days"]
        interests = request.form["interests"]
        transport = request.form["transport"]
        activities = request.form.getlist("activities")  # Get multiple selected values
        
        # Convert list to comma-separated string
        activities_str = ", ".join(activities)

        itinerary = generate_itinerary(from_location, destination, days, interests, transport, activities_str)
        
        return render_template("itinerary.html", 
                             itinerary=itinerary, 
                             destination=destination,
                             activities=activities,
                             from_location=from_location,
                             interests=interests)
    
    return render_template("index.html")

@app.route("/clear-cache")
def clear_cache_route():
    """Route to clear the cache and provide cache status"""
    cache_size_before = get_cache_size()
    clear_cache()
    return f"""
    <div style="padding: 20px; border: 1px solid green; border-radius: 5px; margin: 20px; background-color: #f0fff0;">
        <h3>✅ Cache Cleared</h3>
        <p>Cache entries before clearing: {cache_size_before}</p>
        <p>Cache entries after clearing: {get_cache_size()}</p>
        <p><a href="/">← Back to Travel Itinerary Generator</a></p>
    </div>
    """

@app.route("/cache-status")
def cache_status():
    """Route to check cache status"""
    return f"""
    <div style="padding: 20px; border: 1px solid blue; border-radius: 5px; margin: 20px; background-color: #f0f8ff;">
        <h3>📊 Cache Status</h3>
        <p>Current cache entries: {get_cache_size()}</p>
        <p>Model in use: {config.DEFAULT_MODEL}</p>
        <p>Max retries: {config.MAX_RETRIES}</p>
        <p><a href="/clear-cache">Clear Cache</a> | <a href="/">← Back to Travel Itinerary Generator</a></p>
    </div>
    """

if __name__ == "__main__":
    app.run(debug=True)
