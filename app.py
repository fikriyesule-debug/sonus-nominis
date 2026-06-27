from flask import Flask, request, send_file, render_template_string, send_from_directory
import numpy as np
import scipy.io.wavfile as wav
import io
import os

app = Flask(__name__)

# Nota frekansları (Major Pentatonik Dizi - Huzurlu ve Mutlu Tını)
PENTATONIK = [261.63, 293.66, 329.63, 392.00, 440.00]

@app.route('/')
def home():
    with open('index.html', 'r', encoding='utf-8') as f:
        return render_template_string(f.read())

@app.route('/<path:filename>')
def serve_files(filename):
    return send_from_directory('.', filename)

@app.route('/cal', methods=['POST'])
def cal():
    isim = request.json.get('isim', '').lower()
    orneklem_hizi = 44100
    # Daha akıcı bir melodi için harf süresini 0.6 saniye yapıyoruz
    tum_ses = np.zeros(int(len(isim) * 0.6 * orneklem_hizi), dtype=np.float32)
    zaman_bas = 0
    
    for i, char in enumerate(isim):
        # Harf koduna göre diziden nota seç (Huzurlu melodi için)
        base = PENTATONIK[ord(char) % len(PENTATONIK)]
        frekanslar = [base, base * 1.5] # Temiz harmonikler
        
        t = np.linspace(0, 0.6, int(0.6 * orneklem_hizi), False)
        # Yumuşak bir zarf (Attack-Decay)
        zarf = t * np.exp(-3 * t)
        
        dalga = np.sum([np.sin(2 * np.pi * f * t) for f in frekanslar], axis=0) * zarf
        
        if zaman_bas + len(dalga) < len(tum_ses):
            tum_ses[zaman_bas:zaman_bas+len(dalga)] += dalga
        
        zaman_bas += int(0.4 * orneklem_hizi) # Notalar arası ritmik boşluk
    
    # Sesin seviyesini düzelt
    tum_ses = (tum_ses / (np.max(np.abs(tum_ses)) + 1e-6) * 32767).astype(np.int16)
    buf = io.BytesIO()
    wav.write(buf, orneklem_hizi, tum_ses)
    buf.seek(0)
    return send_file(buf, mimetype='audio/wav')

if __name__ == '__main__':
    # Mobil cihazlardan erişebilmen için 0.0.0.0
    app.run(host='0.0.0.0', port=5001)