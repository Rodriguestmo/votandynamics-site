# Estado dos renders 3D (pausado em 2026-11-30)

Pausado a pedido do Thales: o site vai usar as imagens de referencia que ele gerou.

- C-UAS: heroes 4:5 e 16:10 finais novos (`out/cuas/blender_*.png`, 160 spp, luz superior menor
  e mais alta para sombra de contato curta, 120 mm). Vistas frente/lado/traseira novas; topo,
  conferencia e GLB em `out/cuas/` ainda sao da rodada anterior (render interrompido). Ajuste pendente: no 16:10 (az 38) uma
  nacele fica bem na frente do corpo; trocar para az ~22 ou ~55.
- FPV e VTOL hibrido: rodada 2 de correcoes esta no codigo; previas em `out/` sao da rodada anterior.
- OWA: script novo (`blender/owa.py`) sem render; `out/owa/` e da versao antiga.
- Studio (`blender/lib/studio.py`): softbox superior reduzida (sombra nitida); luzes de recorte e
  preenchimento sem sombra; `STUDIO_OFF=sb_rim,...` zera luzes para depuracao.
- Retomar: `blender -b -P render3d/blender/<drone>.py -- --mode quick` (previa, ~1 min) e
  `--mode all` (final, ~15 min no Mac de 8 GB; um por vez). Pendente: QA de 2 rodadas em
  FPV/VTOL/OWA, finais, relatorio com checklist.
