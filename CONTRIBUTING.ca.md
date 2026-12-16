# Col·labora amb LayherSnap

[English](CONTRIBUTING.md) · [Català](CONTRIBUTING.ca.md)

Acceptem peticions de peces, blocs CAD, documentació, proves i millores de les ordres AutoLISP.

## Demana una peça

Obre una incidència amb la família, referència (si la coneixes), dimensions nominals en mil·límetres i el punt d'inserció o connexions desitjats.

## Afegeix un bloc

1. Fes un fork del repositori i crea una branca.
2. Assegura't que tens dret a publicar i llicenciar tots els fitxers que aporta la teva contribució amb la llicència MIT del projecte.
3. Treballa en mil·límetres, amb un punt base útil i escala unitària. Evita dependències externes i blocs niats.
4. Afegeix un bloc amb nom únic i la seva especificació seguint el [format dels blocs](docs/block-format.md).
5. Comprova a AutoCAD el punt base, l'orientació i els marcadors. Prova `LYLOAD`, `INSERT`, `LYREFRESH` i `LYBOM`.
6. Executa `python3 tools/check_library.py` i obre una pull request. Indica versió d'AutoCAD, plataforma, proves fetes i limitacions.

S'accepten contribucions en català i anglès. Mantingues un tracte constructiu i respectuós.
