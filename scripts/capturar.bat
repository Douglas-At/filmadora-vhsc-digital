@echo off
rem Captura da filmadora JVC: guarda o MJPEG da EasyCap como veio (sem recomprimir) + audio PCM, num .mkv.
rem A EasyCap (USB2.0 PC CAMERA) so entrega MJPEG 640x480: a perda e dela, o script nao soma outra.
rem Uso: capturar.bat            -> usa a placa de captura (troque os nomes abaixo quando ela chegar)
rem      capturar.bat teste      -> testa com a webcam e o microfone do notebook
rem Para parar a gravacao: tecla q na janela.
rem Ver os nomes dos aparelhos: ffmpeg -list_devices true -f dshow -i dummy

rem ponytail: nomes fixos da EasyCap (07/12/2026); placa nova = rodar o comando acima e trocar
set VIDEO=USB2.0 PC CAMERA
set AUDIO=Microfone (USB2.0 MIC^)
set TAMANHO=-vcodec mjpeg -video_size 640x480 -framerate 30000/1001
set CODEC=-c:v copy

if "%1"=="teste" (
  set VIDEO=Integrated Webcam
  set AUDIO=Microphone (Realtek^(R^) Audio^)
  set TAMANHO=
  set CODEC=-c:v ffv1 -level 3 -g 1 -slices 4 -slicecrc 1
)

if not exist "%~dp0capturas" mkdir "%~dp0capturas"
for /f %%t in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm-ss"') do set NOME=%%t

ffmpeg -hide_banner -f dshow -rtbufsize 512M %TAMANHO% -i video="%VIDEO%":audio="%AUDIO%" ^
  %CODEC% -c:a pcm_s16le ^
  "%~dp0capturas\jvc_%NOME%.mkv"

echo.
echo Arquivo salvo em capturas\jvc_%NOME%.mkv
pause
