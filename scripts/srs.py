# srs.py IN OUT [IN OUT ...] : vocal restoration with Smule Renaissance Small (MIT, HF smulelabs/Smule-Renaissance-Small).
#   Lowers the "radio" harmonic harshness Seed-VC adds (GJ: 2-6k harshness 21 -> 18.5 dB). Mono in/out, keeps sample rate and length.
#   Env: SRS_DIR = folder with model.py, spectral_ops.py, smule-renaissance-small.pt. Run with the SRS python (torch 2.7, torchaudio).
import os,sys,warnings; warnings.filterwarnings("ignore")
D=os.environ["SRS_DIR"]; sys.path.insert(0,D)
import torch,torchaudio,soundfile as sf
from model import Renaissance
from spectral_ops import STFT,iSTFT
m=Renaissance(); m.load_state_dict(torch.load(f"{D}/smule-renaissance-small.pt",map_location="cpu",weights_only=True)); m.eval()
stft=STFT(n_fft=4096,hop_length=2048,win_length=4096); istft=iSTFT(n_fft=4096,hop_length=2048,win_length=4096)
for inp,out in zip(sys.argv[1::2],sys.argv[2::2]):
    x,fs=sf.read(inp,dtype="float32"); x=torch.from_numpy(x.mean(1) if x.ndim>1 else x)[None]
    w=torchaudio.functional.highpass_biquad(torchaudio.functional.resample(x,fs,48000),48000,60.0)
    k=w.abs().max().clamp_min(1e-9)
    with torch.no_grad(): y=istft(m(stft(w/k)))*k
    y=torchaudio.functional.resample(y,48000,fs)[0,:x.shape[1]]
    if len(y)<x.shape[1]: y=torch.nn.functional.pad(y,(0,x.shape[1]-len(y)))
    sf.write(out,y.numpy(),fs,subtype="PCM_24"); print("srs",out)
