import sys,warnings;warnings.filterwarnings("ignore")
import torch,numpy as np,soundfile as sf,librosa
from df.enhance import enhance,init_df
model,state,_=init_df()
for inp,out in zip(sys.argv[1::2],sys.argv[2::2]):
    x,fs=sf.read(inp); x48=librosa.resample(x,orig_sr=fs,target_sr=state.sr())
    y=enhance(model,state,torch.tensor(x48,dtype=torch.float32)[None],atten_lim_db=18)[0].numpy()
    y=librosa.resample(y,orig_sr=state.sr(),target_sr=fs)[:len(x)]
    sf.write(out,y,fs,subtype="PCM_24"); print("done",out)
