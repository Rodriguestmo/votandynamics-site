# Ficha de engenharia: Votan C-UAS (interceptador compacto)

Configuracao da classe: corpo ogival no eixo de empuxo (nariz pontudo com camera frontal),
4 asas curtas enflechadas em X com as naceles dos motores nas pontas, helices na base
empurrando ao longo do eixo do corpo, 4 pernas/aletas de cauda que formam a base de
lancamento vertical. Design original Votan; so aparencia externa.

Eixos do modelo: X = eixo do corpo (nariz em +X), metros.

| Item | Valor no modelo | Racional / referencia de ordem de grandeza |
| :--- | :--- | :--- |
| Altura total em pe (pe -> ponta do nariz) | 0,54 m | Interceptadores "bala" (classe Sting, Wild Hornets) sao do porte de um FPV 7": ~0,4-0,6 m |
| Diametro maximo do corpo | 0,112 m | Cabe pack 6S + stack 30,5 mm + camera |
| Nariz | ogiva tangente de 0,23 m, truncada em r = 16 mm para a janela da camera | Baixo arrasto a 250-300 km/h |
| Janela da camera | domo de 1,5 mm, IOR 1,52, aro metalico, lente de 15 mm atras | Visada frontal no eixo de voo |
| Eixo do corpo -> eixo do rotor | 0,150 m (diagonal 0,30 m) | Distancia tipica de quad 6-7" |
| Helice | 0,160 m (6,3"), 2 pas de carbono, cubo plano com arruela + porca | Folga entre discos vizinhos 52 mm; ponta da pa a 70 mm do eixo |
| Motor | sino 30 x 17 mm (classe 2306-2207), enrolamento de cobre visivel | Motor usual de 6" em 6S |
| Asas (x4) | corda 150 -> 62 mm, enflechamento de BA ~35 graus, espessura 7,5 -> 6 % | Sustentam as naceles e dao estabilidade em voo rapido |
| Naceles | 43 mm de diametro, 0,18 m, nariz conico | Alojam motor/ESC; ponta conica reduz arrasto |
| Pernas de cauda (x4) | corda 85 -> 35 mm, envergadura 48 mm, pe de borracha | Base de 4 pes, diametro 0,135 m |
| Folga helice-chao (em pe) | 0,054 m | Helices nunca tocam o chao |
| Folga helice-perna | >= 38 mm | Conferido na vista de topo |
| CG estimado | x ~ -0,03 m | Bateria no compartimento central sob a tampa; empuxo no eixo |
| Massa estimada | 1,2-1,5 kg | 6S 1300-1800 mAh + 4 motores + casca |
| Fixadores | 24 parafusos radiais (3 juntas x 8), 4 na tampa da bateria, 2 por nacele, 3 por raiz de asa | Juntas entre secoes do corpo |
| Antenas | 2 chicotes de enlace de dados paralelos ao corpo | |

Limites honestos: dimensoes de interceptadores reais da classe nao sao publicas; os numeros
acima foram derivados dos componentes (helice 6", motor 2306, bateria 6S) e da geometria.
