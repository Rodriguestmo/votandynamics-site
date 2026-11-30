# Ficha de engenharia: Votan FPV 7" (tatico)

Configuracao da classe: quad True-X de 7 polegadas, frame de placas de fibra de carbono,
stack de eletronica 30,5 mm entre placas, camera micro 19 mm entre placas laterais,
bateria 6S presa por fita no topo. Design original Votan; so aparencia externa.

Eixos: X = frente, Z = cima, metros.

| Item | Valor no modelo | Racional / referencia |
| :--- | :--- | :--- |
| Distancia entre eixos (diagonal motor-motor) | 0,315 m | Frames 7" comerciais: 295-345 mm (Chimera7 Pro V2: 327 mm) |
| Angulo dos bracos | +-40 graus da frente (True-X levemente alongado) | Mantem a camera fora do disco das helices dianteiras |
| Braco | carbono 6 mm, largura 24 mm na raiz, pad de motor 34 mm | Chimera7 Pro V2: bracos de 6 mm |
| Placa inferior / superior | 3 mm / 2 mm, corpo 142 x 48 mm | Mesma referencia (3 mm / 2 mm) |
| Altura do stack (standoffs) | 30 mm, M3, aluminio anodizado | Frames 7" aceitam stack de ~21 mm e VTX de ~30 mm |
| Motor | classe 2807: sino 33,6 mm x 20,5 mm, furacao 16 x 16 M3 | Builds 7" usam 2806,5-2809 |
| Helice | 7 x 3,5 x 3 (raio 88,9 mm), cubo plano com arruela + porca M5 | Folga entre discos dianteiros: 2 x 0,1575 x sen40 - 0,178 = 25 mm |
| Folga helice -> bateria/camera | ponta da helice a >= 20 mm de qualquer peca do corpo | Conferido na vista de topo |
| Camera | 19 x 19 mm, inclinada 25 graus para cima, protegida por para-choques de TPU | Padrao micro FPV |
| Bateria | 6S, 78 x 37 x 42 mm (~1800 mAh LiPo), sobre pad de borracha, fita + fivela | Pack tipico de 7" |
| CG | x ~ -0,005 m (centro da bateria ~ centro geometrico dos motores) | Bateria no centro evita trim |
| Massa estimada | 0,85-1,0 kg com bateria | Classe 7" tatica |
| Antenas | VTX traseira a 35 graus em suporte TPU; 2 antenas T do receptor em tubos TPU, em V para tras | Fora do disco das helices |
| Fiacao | fios do motor em malha preta sobre cada braco, presos por abracadeira | |
| Pes | 4 batentes de borracha sob os pads de motor | O drone repousa sobre eles na foto (sombra de contato real) |

Limites honestos: e um frame generico de classe; nao reproduz a geometria de nenhum frame comercial.
