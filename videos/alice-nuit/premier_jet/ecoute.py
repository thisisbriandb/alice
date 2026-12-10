# fait écouter un fichier audio à Gemini : transcription (+ option : horodatage mot à mot)
import json, base64, sys, urllib.request
KEY = open('/tmp/claude-0/s/313037314181/scratchpad/secret/gemini_key').read().strip()
def ask(wav, prompt, model='gemini-2.5-flash', json_out=False):
    body = {"contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": base64.b64encode(open(wav, 'rb').read()).decode()}},
                                    {"text": prompt}]}]}
    if json_out: body["generationConfig"] = {"responseMimeType": "application/json"}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                 data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    return d['candidates'][0]['content']['parts'][0]['text']
if __name__ == '__main__':
    for f in sys.argv[1:]:
        print('==', f, '\n', ask(f, "Transcris mot pour mot ce qui est dit, rien d'autre. Puis, sur une seconde ligne, décris la voix en 10 mots (âge, timbre, débit, émotion).").strip())
