"""Optional script generation using an already running local Ollama service."""
import json
import urllib.request

def generate(topic,model):
    prompt = (
        'Write an original English educational reel about the topic below. '
        'Return JSON with key scenes, an array of exactly six objects. '
        'Each object has title (max 22 characters), keyword (max 18 characters), '
        'and line (7 to 10 spoken words, max 75 characters). All values are strings. '
        'Start with a question, show a concrete example, explain it over three '
        'steps, and end with something to try. Avoid invented numbers or quotes. '
        'Topic: '+topic)
    data=json.dumps(dict(model=model,prompt=prompt,stream=False,format='json')).encode()
    request=urllib.request.Request('http://127.0.0.1:11434/api/generate',data,
                                   {'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=180) as response:
        rows=json.loads(json.load(response)['response'])['scenes']
    return [dict(title=row['title'],line=row['line'],keyword=row['keyword'],
                 start=5*i,end=5*i+5) for i,row in enumerate(rows)]
