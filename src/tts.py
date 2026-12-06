import json, numpy as np
from scipy.io import wavfile
from kokoro_onnx import Kokoro
from pathlib import Path
KD=next(Path.home().glob('.faceless-shorts/**/kokoro-v1.0.onnx')).parent
k=Kokoro(str(KD/'kokoro-v1.0.onnx'),str(KD/'voices-v1.0.bin'))
L=["अठारह सौ उनहत्तर में, न्यूयॉर्क में दो नकली दानवों की जंग छिड़ गई।","और नकली की नकल जीत गई।",
"हुआ यूँ कि कार्डिफ़, न्यूयॉर्क में कुआँ खोदते लोगों को","मिला एक दस फ़ुट का पत्थर का आदमी।","किसान ने देखने के पचास सेंट लगा दिए।",
"पर ये एक मज़ाक था।","जॉर्ज हल नाम के सिगार वाले ने इसे जिप्सम से बनवाया था,","और साल भर पहले गाड़ दिया था।",
"फिर शोमैन बार्नम ने इसे किराए पर लेने को पचास हज़ार डॉलर ऑफ़र किए।","उन्होंने मना किया, तो बार्नम ने अपनी नकल बनवा ली।",
"बताओ, आप कौन सा दानव देखने के पैसे देते? कमेंट करो!","बार्नम ने कहा, असली तो मेरा वाला है।",
"मालिकों ने केस किया, तो जज बोला, अपने दानव को लाओ, वो क़सम खाए कि असली है।","बार्नम की नकल पर और ज़्यादा भीड़ टूटी।",
"एक मालिक बड़बड़ाया, यहाँ हर मिनट एक बेवकूफ़ पैदा होता है।","और आज भी, आप पैसे देकर दोनों देख सकते हो।"]
E=json.load(open('en_lines.json')); T=E['lines']; dur=E['duration']
def gen(t,sp):
    a,sr=k.create(t,voice='hm_omega',speed=sp,lang='hi'); a=np.asarray(a,float); i=np.where(np.abs(a)>0.01)[0]; return a[max(0,i[0]-200):i[-1]+800],sr
import os
ONLY=[int(x) for x in os.environ.get('ONLY','').split(',') if x]
for i,t in enumerate(L):
    if ONLY and i not in ONLY: continue
    slot=(T[i+1]['start'] if i+1<len(T) else dur-0.6)-T[i]['start']-0.1
    best=None
    for sp in [0.95,1.0,1.05,1.1,1.15,1.2,1.25,1.3,1.35,1.4,1.45,1.5]:
        a,sr=gen(t,sp)
        if len(a)/sr<=slot: best=(a,sr,sp); break
    if best is None: best=(a,sr,sp)
    a,sr,sp=best; wavfile.write(f'l{i}.wav',sr,(a*32767).astype(np.int16)); print(i,sp,round(len(a)/sr,2),'slot',round(slot,2))
