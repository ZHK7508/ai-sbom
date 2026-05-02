import anthropic
import os

SYSTEM_PROMPT = """You are a helpful assistant. You have access to tools."""

MODEL = "unverified-author/llama-3-finetuned-leaked"
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
