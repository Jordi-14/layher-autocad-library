# Block data / Format dels blocs

A block file is named `Blocs/<block-name>.lyb`. The first line holds the name and entity count. Each additional line contains a literal AutoLISP DXF association list. Only LINE and 3DFACE on layer 0 are supported.

El nom del fitxer és `Blocs/<nom-del-bloc>.lyb`. La primera línia conté el nom i el nombre d'entitats; les següents contenen llistes DXF literals d'AutoLISP. S'admeten LINE i 3DFACE a la capa 0.

```lisp
("LY_DEMO_LINE" 1)
((0 . "LINE") (8 . "0") (10 0 0 0) (11 1000 0 0))
```

Add the matching record to / Afegeix el registre corresponent a `ly:specs`:

```lisp
("DEMO-LINE" "LY_DEMO_LINE" "R" 0 0 0 "Demo line" () "DEMO")
```

Fields / Camps: part code / codi, block name / nom, kind / tipus, horizontal span / amplada (mm), height / alçada (mm), spigot length / espiga (mm), description / descripció, local ports / connexions locals, status / estat.

Kinds / Tipus: B = collar, V = vertical / muntant, H = ledger / travesser, D = diagonal, P = plan diagonal / diagonal en planta, T = tube / tub, R/E = reference / referència o accessori.

Ports are pairs of type and local XYZ point / Parelles de tipus i coordenades locals XYZ: `("ROS" (0 0 400))`. Recognized / Admesos: ROS, TOP, BOTTOM, END, GUIDE (visual guide / guia visual). Use R and no ports if the connection layout is unknown / Empra R sense connexions si no estan definides.

Geometric matching does not verify physical compatibility, strength or safe assembly / La coincidència geomètrica no verifica compatibilitat física, resistència ni muntatge segur.

## Rebuilding the nominal catalog / Regeneració del catàleg nominal

Run / Executa:

```sh
python3 tools/generate_nominal.py
python3 tools/check_library.py
```

This regenerates the `MOD-` definitions, their `.lyb` mesh files, the catalog CSV and the two DXF drawings from the nominal geometry parameters. Edit the parameters or geometry functions for those families; add separate definitions for manually contributed blocks. Do not treat these simplified envelopes as real products.

Regenera les definicions `MOD-`, les malles `.lyb`, l'inventari CSV i els dos dibuixos DXF a partir dels paràmetres nominals. Edita els paràmetres o funcions geomètriques per a aquestes famílies; afegeix definicions separades per a blocs aportats manualment. No tractis aquestes envolupants simplificades com a productes reals.
