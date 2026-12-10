import json, base64, urllib.request, sys
KEY = open('/tmp/claude-0/s/313037314181/scratchpad/secret/gemini_key').read().strip()
model = sys.argv[1]
prompt = ("Slow, sparse, intimate ambient piano and soft warm string drone, 60 bpm, melancholic but tender, "
          "like an old memory at night, lots of space and silence, felt piano, vinyl crackle, no drums, no vocals. "
          "Gently rising towards the end with a soft warm resolution. About 85 seconds.")
body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseModalities": ["AUDIO"]}}
req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
      data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
try:
    d = json.load(urllib.request.urlopen(req, timeout=600))
except urllib.error.HTTPError as e:
    print(e.code, e.read()[:400]); sys.exit(1)
for p in d['candidates'][0]['content']['parts']:
    if 'inlineData' in p:
        print(p['inlineData']['mimeType']); open(f'voix/musique_{model}.bin', 'wb').write(base64.b64decode(p['inlineData']['data']))
    elif 'text' in p: print('texte:', p['text'][:200])
