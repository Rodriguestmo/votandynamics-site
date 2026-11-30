# Ficha de engenharia: Votan VTOL hibrido (quadplane)

Configuracao da classe: fuselagem pod, asa alta reta com afilamento, duas longarinas de
carbono com 4 rotores de sustentacao (2 a frente, 2 atras da asa), cauda em V invertido
ligando as pontas das longarinas, helice de cruzeiro empurradora na cauda da fuselagem,
bola EO/IR estabilizada sob o nariz, 4 pernas de pouso. Design original Votan.

Eixos: X = frente, Z = cima, metros.

| Item | Valor no modelo | Racional / referencia |
| :--- | :--- | :--- |
| Envergadura | 2,40 m | Classe de mapeamento VTOL: Trinity F90+ 2,394 m |
| Corda raiz / ponta | 0,290 / 0,185 m (afilamento 0,64), enflechamento de BA ~0,5 grau | Asa reta de alto alongamento |
| Area alar / alongamento | ~0,57 m2 / ~10 | |
| Diedro / torcao | 2 graus / -1,5 grau na ponta | Estabilidade lateral, estol suave na ponta |
| Perfil | 13,5 % na raiz -> 11 % na ponta, arqueamento 3,5 % | |
| Comprimento total | 1,59 m (nariz 0,566 a cauda -1,026) | Quadplanes de 2,4 m: 1,4-1,7 m |
| Fuselagem | 1,07 m x 0,170 m x 0,188 m | Cabe bateria 6S/12S Li-ion, payload e avionica |
| Longarinas | tubo de carbono 25 mm, y = +-0,42 m, 1,64 m de comprimento | |
| Rotores de sustentacao | 4 x helice 15" (0,381 m) 2 pas, motor sino 49 x 30 mm (classe 4114-5010) | Folga disco-asa: dianteiro 0,21 m a frente do BA; traseiro 0,37 m atras do BF |
| Folga disco traseiro -> cauda | 0,04 m | Conferido (disco ate x = -0,81; BA da cauda em -0,85) |
| Helice de cruzeiro | 13" (0,33 m) 2 pas, empurradora, eixo z = 0,022 | Estacionada na horizontal para o pouso |
| Cauda V invertido | 2 superficies de 0,49 m, corda 0,185 -> 0,150, apice 0,26 m acima das longarinas; profundores-leme com folga de 3 mm | |
| Ailerons | y = 0,64 a 1,10 m, dobradica a 74 % da corda, folgas de 1,4 mm | |
| Trem | 4 pernas de carbono 17 mm com pes de borracha, altura livre 0,205 m | Bola EO/IR fica 41 mm acima do chao |
| Bola EO/IR | 80 mm de diametro em garfo, janela inclinada 20 graus para baixo | |
| CG | x ~ 0,13 m (25-30 % da corda media) | Bateria no compartimento sob a tampa superior frontal |
| MTOW estimado | 6,5-7,5 kg | Carga alar ~12 kg/m2; empuxo VTOL 4 x 3 kg |
| Fixadores / tampas | tampa de payload com 4 parafusos, 2 entradas de refrigeracao laterais no nariz, parafusos de pilone, abracadeiras dos motores, junta de asa em y = +-0,50 m | |
