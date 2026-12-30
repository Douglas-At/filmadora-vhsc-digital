# Filmadora VHS-C de 1995 gravando em digital

Uma JVC GR-AX700 de fita, gravando no celular e funcionando com bateria de lítio. O visual de VHS não é filtro: é o sinal da própria câmera.

| A câmera | O que ela grava hoje |
|---|---|
| ![Frente da JVC GR-AX700](fotos/camera-frente.jpg) | ![Árvore de Natal filmada pela câmera](fotos/vlog-arvore.jpg) |

**▶ Demonstração:** [primeiro passeio com a câmera na rua](https://youtu.be/SlaPKYz18NE) (6 min 51 s, com legenda).

**Estado (dezembro de 2026):** V1 pronta e V1.5 funcionando na rua. A EasyCap é só o começo: o objetivo é um gravador próprio, com ESP32-P4-NANO, dentro da câmera. [Veja o roteiro](#roteiro-da-v1-à-v3).

## Como funciona

Com a chave em CAMERA, a filmadora manda a imagem ao vivo pela saída VIDEO, mesmo sem fita. É só pegar esse sinal e gravar.

```
Vídeo e som
filmadora ── VIDEO e AUDIO (RCA) ── EasyCap ── OTG ── celular Android
                                        └──── ou USB ── PC

Energia
pack 3S (+) ── fusível 3 A ──┬── chave ── XL4015 (6,3 V) ── acoplador ── filmadora
                             └── entrada de carga (12,6 V)
```

O acoplador é a "bateria falsa" que vem com a fonte original. Ele encaixa no lugar da bateria e leva a energia para a câmera.

## Peças

| Peça | Preço | Para quê |
|---|---|---|
| JVC GR-AX700 (NTSC, 6 V) | já tinha; uma segunda, "com defeito", R$ 120 | a câmera |
| Placa EasyCap USB | R$ 37,99 | digitaliza o vídeo e o som |
| Cabo RCA macho-macho | R$ 19 | câmera → EasyCap |
| Adaptador OTG USB-C | a partir de R$ 17 | EasyCap → celular |
| Pack 18650 3S2P com BMS e carregador | R$ 81,36 | bateria |
| Regulador XL4015 | R$ 18,90 | baixa para 6,3 V |
| Acoplador JVC | veio com a câmera | encaixe e contatos |
| Chave, fusível de 3 A e entrada P4 | — | ligar, proteger e carregar |

Preços pagos ou vistos no Brasil entre novembro e dezembro de 2026.

## Passo a passo

### 1. Veja se a câmera ainda funciona

Ligue pela fonte original e olhe o visor. Confira na etiqueta a tensão e o sistema: a minha é 6 V e NTSC.

![Visor da câmera gravando](fotos/visor-gravando.jpg)

**Confira o multímetro antes de culpar a câmera.** O meu mostrou 7,27 V no acoplador e depois 0 V. A câmera ligava mesmo assim: quem tinha quebrado era o multímetro.

![Medição de 7,27 V no acoplador](fotos/medicao-acoplador.jpg)

### 2. Grave no PC

1. Ligue VIDEO e AUDIO da câmera na EasyCap.
2. Descubra o nome da placa: `ffmpeg -list_devices true -f dshow -i dummy`
3. Ajuste os nomes nos scripts, se forem diferentes.
4. Rode `scripts/capturar.bat` para gravar, ou `sh scripts/aovivo.sh` para gravar vendo a imagem.

Chave em PLAY digitaliza a fita. Chave em CAMERA grava ao vivo.

A minha EasyCap só entrega MJPEG 640×480, já com perda. Os scripts guardam o vídeo como ele chega, sem comprimir de novo.

![Saídas de vídeo e áudio da câmera](fotos/tomadas.jpg)

### 3. Troque a bateria

1. Alimente o XL4015 com o pack e **regule a saída em 6,3 V antes de ligar a câmera**.
2. Trave o parafuso de ajuste com cola quente. Se ele girar, a tensão sobe e pode queimar a câmera.
3. Corte o fio do acoplador e ligue na saída do XL4015.
4. Confira a polaridade nos contatos do acoplador com o multímetro.
5. Só então encaixe na câmera.

| Acoplador original | Pack, XL4015 e carregador |
|---|---|
| ![Acoplador](fotos/acoplador.jpg) | ![Pack e XL4015](fotos/pack-xl4015.jpg) |

> A foto do pack é de antes da montagem, com fio exposto. Isole tudo antes de energizar.

Um pack 2S não serve com o XL4015: a tensão fica baixa demais para manter os 6,3 V.

### 4. Leve para a rua

Troque o PC por um celular Android com OTG. Eu uso um aplicativo próprio, que ainda não está neste repositório; no meu teste, um aplicativo comum de câmera USB também reconheceu a placa.

Primeira gravação portátil: 145 segundos, 4334 quadros, nenhum quadro perdido em tela azul.

## Problemas que apareceram

| Problema | O que era | Situação |
|---|---|---|
| Acoplador e bateria medindo 0 V | multímetro quebrado | resolvido com outro multímetro |
| Fita com imagem e sem som | mau contato na saída AUDIO da primeira câmera | em aberto; uso a segunda para o som |
| Chuvisco ao tocar a fita na segunda câmera | TRACKING desajustado | resolvido no botão da câmera |
| Imagem correndo na frente do som | a EasyCap marca errado o tempo dos quadros | corrigido no `aovivo.sh` |
| "Câmera sem MJPEG" no celular | aparece ao religar a EasyCap em poucos segundos | esperar alguns minutos antes de religar |
| Ondas nas partes claras | causa não confirmada, só na primeira câmera ao vivo | em aberto |
| Caixa 3D saindo espelhada | eixos trocados no modelo | corrigido, com checagem automática |

![Ondas na parte clara da imagem](fotos/ondas-na-imagem.jpg)

## Caixa 3D da bateria (rascunho)

| Na câmera | Por dentro | Desmontada |
|---|---|---|
| ![Caixa na câmera](fotos/caixa-na-camera.jpg) | ![Por dentro](fotos/caixa-por-dentro.jpg) | ![Desmontada](fotos/caixa-desmontada.jpg) |

**Não imprima ainda:** as medidas são estimadas por foto. O modelo é paramétrico, então basta trocar os números em `medidas.toml` e rodar de novo:

```sh
pip install cadquery matplotlib reportlab
cd hardware/caixa_bateria
python caixa.py        # STL e STEP, com checagem de colisões
python molde.py        # imagens e molde de papel 1:1
python visualizar.py   # visualizador 3D para o navegador
```

## Segurança

- Bateria de lítio em curto pode pegar fogo. Use pack com BMS **e** fusível perto do pack.
- Meça os 6,3 V toda vez que mexer no regulador.
- Solde com o pack desconectado e isole cada emenda.
- Carregue com carregador de 12,6 V para 3S, com a chave desligada e por perto.

Isto é o registro do que funcionou para mim, não um projeto certificado.

## Roteiro: da V1 à V3

A EasyCap provou que a ideia funciona, mas ela entrega o vídeo já comprimido e depende de um PC ou celular. As próximas versões trocam essa parte por um gravador próprio.

| Versão | O que é | Equipamentos | Situação |
|---|---|---|---|
| **V1** | Gravar no PC e digitalizar as fitas | EasyCap, cabo RCA, ffmpeg | pronta |
| **V1.5** | Levar para a rua | celular Android, OTG, pack 18650 3S, XL4015, caixa 3D | funcionando; falta a caixa |
| **V2** | Gravador próprio, sem PC nem celular | ESP32-P4-NANO, TVP5150, microSD | a fazer |
| **V3** | A V2 dentro do compartimento da fita | tudo da V2, sem o mecanismo da fita | a fazer |

### V2: o gravador próprio

```
VIDEO ── TVP5150 (vídeo analógico → digital) ──┐
                                               ├── ESP32-P4-NANO ── microSD
AUDIO ── ES8311 (já vem na placa) ─────────────┘
```

- **Por que o ESP32-P4:** tem entrada de vídeo paralela e compressão H.264 em hardware.
- **Meta:** gravar 720×480 entrelaçado sem perda. São cerca de 21 MB/s, e ainda preciso testar se o cartão aguenta. O plano B é H.264 a 20 Mbit/s.
- **Parte difícil:** fazer o TVP5150 conversar com o ESP32-P4. O software da Espressif não traz o driver pronto.

### V3: tudo dentro da câmera

A ideia é tirar o mecanismo da fita, colocar o gravador no lugar e usar o botão REC original. Antes disso, todas as fitas precisam estar digitalizadas, porque a câmera deixa de tocá-las.

Cada versão vai ganhar um post e os arquivos aqui. Para acompanhar, clique em **Watch**.

## Licença

[MIT](LICENSE). JVC é marca da sua dona; este projeto não tem ligação com ela.
