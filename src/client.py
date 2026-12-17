import anthropic
from dotenv import load_dotenv


load_dotenv()

def get_client():
    return anthropic.Anthropic()