import json, numpy as np
from scipy.io import wavfile
from kokoro_onnx import Kokoro
from pathlib import Path
KD=next(Path.home().glob('.faceless-shorts/**/kokoro-v1.0.onnx')).parent
k=Kokoro(str(KD/'kokoro-v1.0.onnx'),str(KD/'voices-v1.0.bin'))
L=["न्यूयॉर्क में एक आदमी ने ब्रुकलिन ब्रिज बेच दिया।","एक बार नहीं, बार-बार।","और मज़े की बात, ब्रिज उसका था ही नहीं।",
"जॉर्ज पार्कर, जहाज़ से उतरे नए लोगों को ढूँढता,","और धीरे से एक राज़ बताता:","वो ब्रिज मेरा है, और मैं सस्ते में बेच रहा हूँ।",
"सोचो टोल का पैसा! जो भी गुज़रेगा, तुम्हें पैसे देगा।","उसका तो ब्रिज के पास दफ़्तर भी था।","तो लोगों ने उसे अपने पैसे दे दिए,",
"और अपना टोल बूथ बनाने ब्रिज पर पहुँच गए।","फिर पुलिस आ गई।","बताओ, क्या आप इसके झाँसे में आ जाते? कमेंट करो!",
"कहते हैं, पार्कर ने इसे हफ़्ते में दो बार, सालों तक बेचा।","उन्नीस सौ अट्ठाईस में, आख़िरकार क़ानून ने उसे पकड़ लिया,","और उसे सिंग सिंग जेल में उम्र क़ैद मिली।",
"अमेरिका में आज भी कहते हैं, मेरे पास तुम्हें बेचने को एक ब्रिज है!","अब पता चला, ये किसकी देन है।"]
E=json.load(open('en_lines.json')); T=E['lines']; dur=E['duration']
def gen(t,sp):
    a,sr=k.create(t,voice='hm_omega',speed=sp,lang='hi'); a=np.asarray(a,float); i=np.where(np.abs(a)>0.01)[0]; return a[max(0,i[0]-200):i[-1]+800],sr
for i,t in enumerate(L):
    slot=(T[i+1]['start'] if i+1<len(T) else dur-0.6)-T[i]['start']-0.1
    best=None
    for sp in [0.95,1.0,1.05,1.1,1.15,1.2,1.25,1.3,1.35,1.4,1.45,1.5]:
        a,sr=gen(t,sp)
        if len(a)/sr<=slot: best=(a,sr,sp); break
    if best is None: best=(a,sr,sp)
    a,sr,sp=best; wavfile.write(f'l{i}.wav',sr,(a*32767).astype(np.int16)); print(i,sp,round(len(a)/sr,2),'slot',round(slot,2))
