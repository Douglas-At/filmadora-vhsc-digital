#!/bin/sh
# Grava a filmadora e mostra a gravação com alguns segundos de atraso (o arquivo é o buffer).
# Assim a janela não engasga e som e imagem saem casados. Fechar a janela = parar de gravar.
# BUFFER=5        segundos de atraso da janela
# ATRASO_SOM=0    ajuste fino em segundos se a boca não casar (ex.: 0.1 ou -0.1); vale também para o arquivo
# sh aovivo.sh teste  -> sinal falso, sem a EasyCap
cd "$(dirname "$0")" || exit 1
mkdir -p capturas
N="capturas/jvc_$(date +%Y-%m-%d_%H%M%S)"
if [ "$1" = teste ]; then
  N="capturas/teste_$(date +%H%M%S)"
  gravar() { ffmpeg -hide_banner -nostats -n -re -f lavfi -i testsrc=size=640x480:rate=30 -re -f lavfi -i sine=440:r=44100 -c:v mjpeg "$@"; }
else
  # use_video_device_timestamps 0: a EasyCap manda mais de 30 qps mas carimba como 30; sem isso a imagem corre na frente do som
  # audio_buffer_size 50: sem ele o Windows entrega o som em blocos de 500 ms
  gravar() { ffmpeg -hide_banner -nostats -n -f dshow -use_video_device_timestamps 0 -rtbufsize 512M -audio_buffer_size 50 -video_size 640x480 -vcodec mjpeg \
    -i video="USB2.0 PC CAMERA":audio="Microfone (USB2.0 MIC)" -c:v copy "$@"; }
fi
{
  sleep "${BUFFER:-5}"
  # sync ext: se a EasyCap parar de mandar som, a imagem continua
  ffplay -hide_banner -stats -sync ext -window_title "FITA JVC (fechar = parar de gravar)" \
    -x 960 -y 720 -follow 1 -i "file:$N.mkv" 2>"$N.sync.log"
  echo q   # o q encerra o ffmpeg direito, fechando o arquivo
} | gravar -c:a pcm_s16le -bsf:a "setts=ts=TS+${ATRASO_SOM:-0}/TB" -max_interleave_delta 500000 -flush_packets 1 "$N.mkv" 2>"$N.log"
