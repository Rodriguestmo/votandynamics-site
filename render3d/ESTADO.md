# Estado dos renders 3D (pausado em 2026-11-30)

Pausado a pedido do Thales: o site vai usar as imagens de referencia que ele gerou.

- C-UAS: hero 4:5 final novo (`out/cuas/blender_4x5.png`, 160 spp, luz superior menor e mais alta
  para sombra de contato curta, camera az 68 / el 14 / 120 mm). O 16:10, as vistas e o GLB em
  `out/cuas/` ainda sao da rodada anterior (o render final foi interrompido no 16:10).
- FPV e VTOL hibrido: rodada 2 de correcoes esta no codigo; previas em `out/` sao da rodada anterior.
- OWA: script novo (`blender/owa.py`) sem render; `out/owa/` e da versao antiga.
- Studio (`blender/lib/studio.py`): softbox superior reduzida (sombra nitida); luzes de recorte e
  preenchimento sem sombra; `STUDIO_OFF=sb_rim,...` zera luzes para depuracao.
- Retomar: `blender -b -P render3d/blender/<drone>.py -- --mode quick` (previa, ~1 min) e
  `--mode all` (final, ~15 min no Mac de 8 GB; um por vez). Pendente: QA de 2 rodadas em
  FPV/VTOL/OWA, finais, relatorio com checklist.
