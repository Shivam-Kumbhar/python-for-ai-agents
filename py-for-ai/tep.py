import os

from dotenv import load_dotenv

load_dotenv()
n = os.getenv("NAME")
print(n)
