# import the json module to work with JSON data
# Import the os module to access environment variables
# Import the Request and urlopen functions from the urllib.request module to make HTTP requests
# Import the load_dotenv function from the dotenv module to load environment variables from a .env file
import json
import os
from urllib.request import Request, urlopen
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get the YouTube API key and video ID from environment variables
api_key = os.getenv("YOUTUBE_API_KEY")
video_id = os.getenv("VIDEO_ID")

# Construct the YouTube API URL to fetch video details
url = f"https://www.googleapis.com/youtube/v3/videos?part=snippet&id={video_id}"
# Create a request object with the API key in the headers
search = Request(url, headers={"x-goog-api-key": api_key})

# Fetch the video details from the YouTube API
with urlopen(search, timeout=10) as response:
    # Read the response and parse it as JSON
    data = json.load(response)

# Extract the list of video items from the response data
findingsa = data["items"]

# Check if any video items were found and print the relevant information
if findingsa:
    info = findingsa[0]["snippet"]
    print(f"Title: {info['title']}")
    print (f"Live Broadcast Content: {info['liveBroadcastContent']}")
    #print(f"Description: {info['description']}")
else:
    print("No video found with the provided ID.")