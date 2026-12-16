# LayherSnap — biblioteca de blocs de bastides per a AutoCAD

[English](../README.md) · [Català](README.ca.md) · [Col·labora](../CONTRIBUTING.ca.md)

LayherSnap és un projecte comunitari independent per treballar amb bastides modulars a AutoCAD, inclòs el flux de treball amb Layher Allround. Proporciona blocs CAD 3D reutilitzables, ordres AutoLISP per situar-los i connectar-los i un inventari de materials.

**Ajuda a fer créixer la biblioteca!** Hi trobes a faltar un muntant, travesser, diagonal, plataforma o accessori? Obre una [petició de peça](https://github.com/Jordi-14/layher-autocad-library/issues/new?template=component_request.md) o envia una pull request.

## Com començar

1. Descarrega el [ZIP](https://github.com/Jordi-14/layher-autocad-library/archive/refs/heads/main.zip) i descomprimeix-lo en una carpeta.
2. Obre un dibuix nou a AutoCAD, a l'espai model i en mil·límetres (INSUNITS = 4).
3. Executa `APPLOAD` i carrega `LayherSnap.lsp` de la carpeta descomprimida.
4. Executa `LYSETROOT` i selecciona el mateix LISP per configurar la carpeta de blocs.
5. Executa `LYINIT`. Consulta `LYLIST` per veure les peces i `LYHELP` per veure les ordres.
6. Quan acabis, executa `LYSNAPRESTORE` per recuperar la configuració anterior de referències a objectes.

Els noms de totes les ordres són en anglès. Amb `LYLANG` pots canviar els missatges entre anglès (predeterminat) i català.

## Catàleg CAD — 80 definicions

Consulta el [catàleg CSV](../CAD/catalog.csv), amb 74 models de dimensions nominals. Els sis blocs `DEMO-` continuen disponibles.

| Família | Models nominals |
| --- | ---: |
| Muntants amb/sense espiga esquemàtica | 14 |
| Travessers | 6 |
| Diagonals | 18 |
| Tubs | 8 |
| Plataformes | 18 |
| Sòcols | 6 |
| Collar inicial | 1 |
| Gats de base esquemàtics | 3 |
| **Total nominal** | **74** |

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

La versió comunitària portable utilitza AutoLISP natiu i ha passat comprovacions estàtiques. Encara cal provar-la interactivament en AutoCAD per a macOS i Windows. Les comprovacions geomètriques són per al dibuix i la visualització: no són càlcul estructural, comprovació de càrregues, certificació de muntatge ni llista de compra certificada. Consulta la documentació vigent del fabricant i personal tècnic qualificat.

Projecte comunitari independent, sense afiliació ni aval de Layher o Autodesk. Publicat amb [llicència MIT](../LICENSE).
