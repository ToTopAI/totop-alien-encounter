"""Three-second synchronous excerpt. Same frame and mix inputs as the full edit."""
import grade
from pathlib import Path
import subprocess as sp,sys
target=Path('edit/focus_v03.mp4')
cmd=['ffmpeg','-v','error','-y','-nostdin','-f','rawvideo','-pix_fmt','bgr24','-s','540x960','-framerate','24','-i','-','-i','edit/FETCH_mix.wav','-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p','-af','atrim=start_sample=128000:end_sample=272000,asetpts=PTS-STARTPTS,volume=-0.93dB','-c:v','libx264','-threads','5','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-ar','48000','-b:a','256k','-movflags','+faststart',str(target)]
proc=sp.Popen(cmd,stdin=sp.PIPE)
for n in range(65,137):proc.stdin.write(grade.grade(n).tobytes())
proc.stdin.close()
if proc.wait()!=0:raise RuntimeError('excerpt encode')
print(target)

