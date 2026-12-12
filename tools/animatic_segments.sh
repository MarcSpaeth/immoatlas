for i in 01 02 03 04 05 06 07 08 09 10; do
d=$(python3 -c "import json;print(json.load(open('shots.json'))[int('$i')-1]['d'])"); n=$((d*25))
z=$([ $i = 10 ] && echo "1" || echo "1+0.0004*on")
ffmpeg -y -loglevel error -loop 1 -framerate 25 -t $d -i base$i.png -loop 1 -framerate 25 -t $d -i ov$i.png -i vo$i.aiff -filter_complex "[0:v]zoompan=z='$z':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1280x720:fps=25,setpts=PTS-STARTPTS[b];[1:v]format=rgba,setpts=PTS-STARTPTS[o];[b][o]overlay=0:0:format=auto,fade=t=in:st=0:d=0.25,fade=t=out:st=$(echo "$d-0.25"|bc):d=0.25,format=yuv420p[v];[2:a]adelay=200|200,apad,atrim=0:$d,aformat=sample_rates=44100:channel_layouts=stereo[a]" -map "[v]" -map "[a]" -t $d -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 128k seg$i.mp4 || echo FAIL $i
done
