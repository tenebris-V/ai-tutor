import os

def env(name, default):
    return type(default)(os.getenv(name, default))

# From the study guide
EMBED_MODEL = env("EMBED_MODEL", "nomic-embed-text")
CHUNK_WORDS = env("CHUNK_WORDS", 80)
OVERLAP_WORDS = env("OVERLAP_WORDS", 16)
TOP_K = env("TOP_K", 4)
TEMPERATURE = env("TEMPERATURE", 0.2)
BATCH = env("BATCH", 16)
NUM_CTX = env("NUM_CTX", 4096)
RETRIES = env("RETRIES", 3)
# Chosen by the student
CHAT_MODEL = env("CHAT_MODEL", "llama3.2:3b")
# SUGGESTED, not fixed by the guide. Calibrate the two scores on your own data.
SIM_THRESHOLD = env("SIM_THRESHOLD", 0.64)  # calibrated on my 11 questions, provisional
IMG_MIN_SIM = env("IMG_MIN_SIM", 0.69)
MAX_PDF_MB = env("MAX_PDF_MB", 20)
MAX_QUESTION = env("MAX_QUESTION", 499)     # guide: 500 or more is rejected
MIN_TEXT_CHARS = env("MIN_TEXT_CHARS", 200) # less means a scanned PDF
TIMEOUT = env("TIMEOUT", 120)
OLLAMA_URL = env("OLLAMA_URL", "http://localhost:11434")
DATA_DIR = env("DATA_DIR", "data")

REFUSAL = "I couldn't find that in this chapter."
