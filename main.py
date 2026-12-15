import os


def run_agent():

    print("Initializing Multi-platform Agent...")
    # Access configured API secrets
    openai_api_key = os.getenv("OPENAI_API_KEY")
    yt_api_key = os.getenv("YOUTUBE_API_KEY")

    if openai_api_key and yt_api_key:
        print("Credentials loaded. Ready for automation.")
    else:
        print("Checking environment setup.")


if __name__ == "__main__":
    run_agent()
  
