# voix : Gemini TTS -> wav ; le style est décrit en langage naturel
import json, base64, sys, urllib.request, wave, os
KEY = open('/tmp/claude-0/s/313037314181/scratchpad/secret/gemini_key').read().strip()
def tts(text, out, voice='Algenib', model='gemini-3.8-flash-tts', style=None):
    style = style or ("Lis en français, très lentement, avec de longs silences. C'est un très vieil homme, un sage, "
                      "à la fin de sa vie, la voix grave, un peu fatiguée et voilée, mais calme et pleine d'assurance. "
                      "Il parle tout bas à son petit-fils, la nuit, avec tendresse. Rien de théâtral, rien de commercial :")
    body = {"contents": [{"parts": [{"text": f"{style}\n\n{text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
                                 data=json.dumps(body).encode(), headers={'x-goog-api-key': KEY, 'Content-Type': 'application/json'})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    pcm = base64.b64decode(d['candidates'][0]['content']['parts'][0]['inlineData']['data'])
    with wave.open(out, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    return len(pcm)/48000
if __name__ == '__main__':
    print(sys.argv[2], round(tts(sys.argv[1], sys.argv[2], *sys.argv[3:]), 2), 's')
