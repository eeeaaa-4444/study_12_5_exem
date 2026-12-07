import os

from dotenv import load_dotenv


#
from openai import OpenAI

def DeepSeek_api():
    load_dotenv()
    api_key = os.getenv("api_key")
    base_url = os.getenv("base_url")
    client = OpenAI(
        api_key = api_key,
        base_url=base_url
    )

    return client,api_key