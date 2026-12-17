# LayherSnap — biblioteca de blocs de bastides per a AutoCAD

[English](../README.md) · [Català](README.ca.md) · [Col·labora](../CONTRIBUTING.ca.md)

LayherSnap és un projecte comunitari independent per treballar amb bastides modulars a AutoCAD, inclòs el flux de treball amb Layher Allround. Proporciona blocs CAD 3D reutilitzables, ordres AutoLISP per situar-los i connectar-los i un inventari de materials.

**Ajuda a fer créixer la biblioteca!** Hi trobes a faltar un muntant, travesser, diagonal, plataforma o accessori? Obre una [petició de peça](https://github.com/Jordi-14/layher-autocad-library/issues/new?template=component_request.md) o envia una pull request.

## v0.5.0 — Nivells de detall reversibles

`LYDETAIL` → `Light`, `Detailed` o `Mesh`. Canvia nomes les definicions canonques de la biblioteca al dibuix: manté insercions, coordenades, girs, codis, ports i nodes. Els blocs nous segueixen el mode del dibuix, que es desa per dibuix. Els dibuixos nous comencen en Light. Status mostra el mode; fes REGEN separadament si cal.

- **Light**: un cilindre per muntant, un per roseta, un per travesser/diagonal/tub; plataformes i accessoris com envolupants. Sense detall visual d'espigues o caps.
- **Detailed**: manté unions, perfils, espigues, cares planes dels caps i caixes nominals. Les parets cilíndriques són cercles amb gruix d'extrusió natiu, no malles triangulades (12.674 → 8.512 entitats al catàleg nominal).
- **Mesh**: malla exacta anterior v0.4.0.

Els cilindres són superfícies extruïdes natives, no sòlids ACIS. Detailed conserva els caps poligonals originals, amb una petita diferència a la vora respecte a la superfície circular. No modifica blocs personals, privats, antics ni xrefs. Fes una còpia i comprova el funcionament; la prova interactiva en AutoCAD Mac encara està pendent. No és una validació estructural.

## v0.4.0 — Peces especials Event i perfil U

19 blocs esquemàtics de generació pròpia: cinc bigues Event, vuit travessers U reforçats i bigues pont U, quatre envolupants de plataforma Event, un gat articulat i una abraçadora doble. 126 definicions en total. Els centres de connexió horitzontals corresponen a la graella modular exacta; Tab alterna perfils i F desa una preferida. El travesser ordinari continua sent el predeterminat. Les plataformes i els accessoris de referència no tenen nodes inferits. No es declara equivalència mecànica entre productes ni es redistribueixen geometries de tercers.

## v0.3.3 — Creació de capes a AutoCAD per a Mac

Corregits els marcadors DXF que faltaven en crear capes noves. Verificat a AutoCAD 2026 per a Mac: LYINIT crea les capes necessàries i inicialitza els nodes. Es mantenen les capes existents i les geometries del catàleg. Torna a carregar el LayherSnap.lsp actualitzat a la teva carpeta 0.3.2.

## v0.3.2 — Cotes exactes i famílies de graella

Les cotes comercials arrodonides (p. ex., 2,07 m) ja no determinen la geometria. Les separacions horitzontals entre eixos són 732, 1036, 1088, 1286, 1400, 1572, 2072, 2572 i 3072 mm. La sèrie mètrica separada inclou 500, 1000, 1500, 2000, 2500 i 3000 mm. Els muntants mantenen les seves alçades mètriques i rosetes cada 500 mm. Les sis diagonals en planta tenen parelles de mòduls definides explícitament.

**Actualització:** instal·la aquesta versió en una carpeta nova (no sobreescriguis una altra edició); carrega-la amb APPLOAD, executa LYSETROOT i comprova LYINFO. Els codis i noms de bloc amb cotes corregides canvien (`MOD-H-2070` → `MOD-H-2072`, etc.). Els blocs antics inserits es reconeixen com a LEGACY i LYCHECK els marca; no es modifiquen ni s'escalen. Replanteja'ls amb les noves cotes, després executa LYREFRESH. No barregis les dues edicions.

**Preset d'escenari:** `LYDEFAULT` → `EV104` desa la graella SYSTEM i nou preferències, inclosos muntants d'1 i 1,5 m sense espiga esquemàtica, 2 i 4 m amb espiga, travesser 2072, diagonals verticals 2072 × 1000/1500/2000 i diagonal en planta 2072 × 2072. `LYDEFAULT` → `METRIC`, `SYSTEM` o `BOTH` tria la graella persistent. Les preferències no prohibeixen altres longituds de la mateixa família.

Les cotes són d'implantació entre nodes; les malles de caps, tubs, plataformes i espigues continuen sent esquemàtiques, no models de fabricació. Vegeu [fonts de dimensions](DIMENSIONS.ca.md).

## v0.3.1 — Correcció de connexions a AutoCAD Mac

Es reconeixen els blocs normals quan AutoCAD retorna zero files o columnes (grups DXF 70/71). Els arrays i les escales no unitàries es continuen rebutjant. La selecció acaba si no hi ha cap node compatible i, si falla la preparació de capes, l'ordre s'atura amb un missatge clar. `LYINFO` mostra la versió. Executa `LYREFRESH` en un dibuix existent després de carregar 0.3.1. No carreguis més d'una edició de LayherSnap en el mateix dibuix.

## Com començar

1. Descarrega el [ZIP](https://github.com/Jordi-14/layher-autocad-library/archive/refs/heads/main.zip) i descomprimeix-lo en una carpeta.
2. Obre un dibuix nou a AutoCAD, a l'espai model i en mil·límetres (INSUNITS = 4).
3. Executa `APPLOAD` i carrega `LayherSnap.lsp` de la carpeta descomprimida.
4. Executa `LYSETROOT` i selecciona el mateix LISP per configurar la carpeta de blocs.
5. Executa `LYINIT`. Consulta `LYLIST` per veure les peces i `LYHELP` per veure les ordres.
6. Quan acabis, executa `LYSNAPRESTORE` per recuperar la configuració anterior de referències a objectes.

Els noms de totes les ordres són en anglès. Amb `LYLANG` pots canviar els missatges entre anglès (predeterminat) i català.

## Dibuixa com amb LINE: `LYLINE`

1. Selecciona una vista **paral·lela** en planta, alçat o isomètrica (isomètrica per als tres eixos).
2. Executa `LYLINE` i escull el primer punt. Pots fer servir l'entrada normal de coordenades i les referències a objectes.
3. Mou el cursor cap al següent punt. Una línia i una creu verdes mostren l'extrem vàlid més proper; les malles lleugeres també es previsualitzen en fils de color cian. A la línia d'ordres apareixen el codi i la longitud.
4. Fes clic per inserir el bloc real, sense escalar-lo. El punt final ajustat es converteix en el següent origen i pots continuar dibuixant.
5. Prem Enter o Esc per acabar.

La graella es genera entorn del primer punt, amb les dimensions disponibles al catàleg, la direcció horitzontal de l'eix X de l'UCS i la vertical del món. Els travessers segueixen els eixos de la graella i les diagonals verticals els plans verticals corresponents. El cursor es compara amb els extrems projectats: sempre s'escull una peça existent, mai una longitud inventada. Els blocs `DEMO-` de prova queden exclosos d'aquesta ordre.

| Tecla durant LYLINE | Acció |
| --- | --- |
| A | Automàtic: muntants, travessers i diagonals disponibles |
| H | Travessers horitzontals |
| V | Muntants verticals |
| D | Diagonals verticals |
| P | Diagonals en planta, si el catàleg inclou una peça compatible |
| E / M / B | Canviar la graella d’aquesta cadena: SYSTEM / METRIC / BOTH |
| Tab | Alternar referències amb el mateix extrem exacte |
| F | Desar la referència actual com a preferida per a aquesta família i mida |
| Enter / Esc | Acabar |

En una vista en planta no es poden distingir canvis d'alçada. Per a muntants i diagonals verticals, empra una vista isomètrica o d'alçat. Pots girar l'UCS respecte de la vertical per canviar la direcció de la graella en planta. Només s'ofereixen diagonals en planta quan existeix una peça amb longitud compatible amb dos travessers ortogonals; la versió 0.3.2 inclou sis combinacions de diagonals en planta. Tubs i accessoris es mantenen com a ordres separades. És una eina de col·locació geomètrica, no de verificació de connexions físiques ni de muntatge.

### Defineix les teves peces preferides

Quan diverses peces tinguin el mateix extrem vàlid, prem **Tab** per escollir la que vols i després **F** per desar-la com a preferida. La pròxima vegada que dibuixis aquella mida, apareixerà primer. Cada família i mida té la seva preferència (en diagonals, tant l'amplada com l'alçada). Les preferències es desen a la configuració local d'AutoCAD; no modifiquen el catàleg ni les preferències d'altres usuaris.

Executa `LYDEFAULT` per consultar les preferències i definir-ne una pel codi exacte de peça. Introdueix `-CODI` per restablir la preferència d'aquella mida, o prem Enter per sortir. Sempre pots alternar variants amb Tab.

## Catàleg CAD — 126 definicions

Consulta el [catàleg CSV](../CAD/catalog.csv), amb 120 models de dimensions nominals. Els sis blocs `DEMO-` continuen disponibles.

| Família | Models nominals |
| --- | ---: |
| Muntants amb/sense espiga esquemàtica | 14 |
| Travessers O | 15 |
| Bigues Event | 5 |
| Travessers i bigues U | 8 |
| Diagonals | 26 |
| Diagonals en planta | 6 |
| Tubs | 8 |
| Plataformes | 21 |
| Plataformes Event | 4 |
| Sòcols | 7 |
| Collar inicial | 1 |
| Gats de base esquemàtics | 4 |
| Abraçadores | 1 |
| **Total nominal** | **120** |

Obre [LayherSnap-Nominal-Catalog.dxf](../CAD/LayherSnap-Nominal-Catalog.dxf) per veure els blocs 3D amb nom i [LayherSnap-Connection-Demo.dxf](../CAD/LayherSnap-Connection-Demo.dxf) per inspeccionar un exemple de connexió geomètrica. La geometria està en mil·límetres; configura INSUNITS = 4 en obrir un DXF R12. Pots fer servir INSERT, WBLOCK i DesignCenter/Tool Palettes quan estiguin disponibles.

Els codis `MOD-` descriuen mides nominals, no referències comercials ni disponibilitat. Les cares 3D simplificades són per al dibuix: perfils, espigues i envolupants de connexió són aproximades i cal verificar les variants i mides reals abans d'utilitzar-les.

## Prova-ho

Amb `LYFIND` pots buscar per codi o descripció. Per provar els sis blocs inicials:

- Executa `LYSTANDARD` i escriu `DEMO-V`. Tria Base i situa el primer muntant a 0,0,0.
- Repeteix-ho amb un segon muntant a 1000,0,0.
- Amb `LYLEDGER`, selecciona un punt de connexió de cada muntant a la mateixa alçada.
- Amb `LYDIAGONAL`, selecciona dos punts amb 500 mm de diferència d'alçada.
- Executa `LYBOM` per comptar els blocs i, opcionalment, exportar un CSV.

També pots carregar una definició amb `LYLOAD` i inserir-la amb l'ordre nativa `INSERT`. Després de moure, copiar, girar o eliminar blocs, executa `LYREFRESH`.

## Ordres

| Ordre | Funció |
| --- | --- |
| `LYLINE` | Dibuixar una cadena de peces del catàleg amb ajust i previsualització |
| `LYDEFAULT` | Consultar, definir o restablir peces preferides per família i mida |
| `LYSETROOT` | Seleccionar la carpeta de la biblioteca |
| `LYLANG` | Triar anglès o català |
| `LYINFO`, `LYLIST`, `LYHELP`, `LYFIND` | Informació, llista, ajuda i cerca |
| `LYINIT`, `LYSNAPRESTORE` | Activar i restaurar les referències a objectes |
| `LYLOAD`, `LYPART` | Carregar un bloc o inserir un accessori |
| `LYBASE`, `LYSTANDARD` | Situar un collar o muntant |
| `LYLEDGER`, `LYDIAGONAL`, `LYTUBE` | Situar un travesser, diagonal o tub de longitud fixa |
| `LYCOPY`, `LYREFRESH` | Copiar blocs i regenerar punts de connexió |
| `LYNODESON`, `LYNODESOFF` | Mostrar o amagar punts de connexió |
| `LYGUIDESON`, `LYGUIDESOFF` | Mostrar o amagar guies externes |
| `LYCHECK`, `LYBOM` | Revisió geomètrica i inventari de materials |

## Col·labora

La biblioteca està pensada per créixer amb la comunitat. Consulta [les instruccions de contribució](../CONTRIBUTING.ca.md) i el [format dels blocs](block-format.md) per afegir geometries, comunicar errors o millorar el codi. S'accepten contribucions en català i anglès.

## Estat del projecte

La versió comunitària portable utilitza AutoLISP natiu i ha passat comprovacions estàtiques. El nucli geomètric de LYLINE ha passat comprovacions independents. Encara cal provar-lo interactivament en AutoCAD per a macOS i Windows, inclòs el seguiment del cursor i la previsualització. Les comprovacions geomètriques són per al dibuix i la visualització: no són càlcul estructural, comprovació de càrregues, certificació de muntatge ni llista de compra certificada. Consulta la documentació vigent del fabricant i personal tècnic qualificat.

Projecte comunitari independent, sense afiliació ni aval de Layher o Autodesk. Publicat amb [llicència MIT](../LICENSE).
