"""Public model, locally written prompts. Materialize only conditioning vectors and weight offsets."""
from pathlib import Path
import json,struct
import torch
import torch.nn.functional as F
from tokenizers import Tokenizer
from safetensors import safe_open
from transformers import T5Config,T5EncoderModel
from hashlib import sha256
root=Path(__file__).resolve().parents[1]/'scratch'/'parler'
torch.set_num_threads(1)
prompts=[
"The garden gate swung open before the sun reached the hills.",
"At the end of the day, we could hear a train across the river.",
"What time should I meet you at the station tomorrow?",
"This is the first time anyone has climbed the north ridge in winter.",
"A green bicycle leaned against the wall behind the house.",
"Let us try the experiment one more time, with the lights off.",
"Can you show me the path that leads to the old mill?",
"By noon the road was crowded with people heading for the coast.",
"Most of the birds had already flown south by the end of October.",
"Please choose a number between ten and twenty and write it down.",
"A memory request can finish before the processor needs the data.",
"If you look closely, you can see the reflection of the moon.",
"The kitchen filled with the smell of fresh bread and black tea.",
"Did you hear about the new library that opened on Tuesday?",
"There were three tickets on the table and a letter in the drawer.",
"After a long pause, the captain gave the order to return home.",
"A careful observer will notice how the color changes over time.",
"The concert was delayed because the piano had to be tuned.",
"Where would you like to go for a walk this afternoon?",
"That little boat has carried our family across the lake for years.",
"The doors on the left will open when the signal turns green.",
"The committee voted to move the annual meeting to September.",
"How far can a paper airplane travel on a windy day?",
"A river of ice once covered the entire valley below us.",
]
styles=[
"A woman speaks clearly at a moderate pace. The recording is clean and the microphone is close.",
"A male speaker with a deep voice delivers his words slowly in a quiet room.",
"A high pitched female voice speaks quickly and expressively, with very clear audio.",
"A man speaks in a calm and natural tone. There is a little background noise in the recording.",
"An older woman speaks in a low register at a slow pace. The sound is close and clear.",
"A young man with an energetic voice speaks quickly. The audio has a slight echo."
]
def load():
    tok=Tokenizer.from_file(str(root/'tokenizer.json'))
    with safe_open(root/'model.safetensors',framework='pt')as f:
        w={k:f.get_tensor(k)for k in f.keys() if not k.startswith('audio_encoder.')}
    cfg=json.loads((root/'config.json').read_bytes())
    encoder=T5EncoderModel(T5Config.from_dict(cfg['text_encoder'])).eval()
    subset={k[13:]:v for k,v in w.items()if k.startswith('text_encoder.')}
    subset['encoder.embed_tokens.weight']=subset['shared.weight']
    encoder.load_state_dict(subset,strict=True)
    return tok,w,encoder
def arrays():
    tok,w,e=load()
    voices=[]
    for s in styles:
        ids=torch.tensor([tok.encode(s).ids])
        assert ids[0,-1].item()==1
        x=e(input_ids=ids).last_hidden_state[0]
        voices.append(F.linear(x,w['enc_to_dec_proj.weight'],w['enc_to_dec_proj.bias']))
    for i,text in enumerate(prompts):
        ids=tok.encode(text).ids;assert ids[-1]==1
        yield w['embed_prompts.weight'][ids],voices[i%len(voices)]
@torch.no_grad()
def write():
    with (root/'model.safetensors').open('rb')as f,(root/'weights.tsv').open('w')as out:
        n,=struct.unpack('<Q',f.read(8));h=json.loads(f.read(n))
        for k,x in h.items():
            if k.startswith('decoder.'):
                a,b=x['data_offsets'];assert x['dtype']=='F32'
                print(k,n+8+a,(b-a)//4,file=out)
    dest=root/'cond.bin'
    with dest.open('wb') as f:
        f.write(struct.pack('<i',len(prompts)))
        for i,(a,b) in enumerate(arrays()):
            assert a.shape[1]==b.shape[1]==1024 and len(a)<64 and len(b)<64
            f.write(struct.pack('<ii',len(a),len(b)))
            f.write(a.contiguous().numpy().tobytes());f.write(b.contiguous().numpy().tobytes())
            print(i,len(a),len(b),round(a.norm().item(),4),round(b.norm().item(),4))
    print(sha256(dest.read_bytes()).hexdigest())
if __name__=='__main__':write()
