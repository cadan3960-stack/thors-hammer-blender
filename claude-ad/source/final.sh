cd "$(dirname "$0")"; O=../out
run(){ for w in 0 1 2 3; do python3 comp.py $O/comp $w 4 $1 $2 1 2>>$O/comp.log & done; wait; }
run 0 89.4; run 97.5 120; run 89.4 97.5; run 89.4 97.5
echo frames $(ls $O/comp | wc -l)
ffmpeg -nostdin -y -loglevel error -i ../aud/MIX_raw.wav -af "loudnorm=I=-15:TP=-1.2:LRA=11,aresample=48000" ../aud/MIX.wav
ffmpeg -nostdin -y -loglevel error -framerate 24 -i $O/comp/%05d.jpg -i ../aud/MIX.wav -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 19 -maxrate 9M -bufsize 18M -c:a aac -b:a 256k -t 120 -movflags +faststart $O/claude_ad.mp4
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,nb_frames -of compact $O/claude_ad.mp4; echo FINAL
