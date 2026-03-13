import inspect
from google.genai import live

with open("live_source.txt", "w") as f:
    f.write(inspect.getsource(live._parse_client_message))
