# Fonts i criteri de les cotes — 0.3.2

Aquest catàleg independent conté envolupants CAD esquemàtiques, no models de fabricació ni de càlcul. El criteri geomètric és la separació entre eixos dels muntants/centres dels nodes; no la llargada física del tub o de l'accessori. No es verifica l'encaix mecànic, el costat interior/exterior d'una diagonal, la càrrega ni la disponibilitat comercial.

- Layher France, *Notice de montage 2021*, pàgina 19, «Pièces principales et dimensions»: [manual](https://www.layher.fr/docs/notice_de_montage_layher_2021_v14.pdf#page=19). Travessers 732, 1088, 1572, 2072, 2572, 3072; muntants mètrics i separació de rosetes 500 mm.
- DIBt, homologació de Layher Allround LWv Z-8.22-949, annex B, pàgines 36 i 38: [plànols](https://www.dibt.de/pdf_storage/2013/Z-8.22-949%281.8.22-11%2113%29.pdf#page=60). Les cotes de camp inclouen 1036, 1088, 1400, 1572, 2072, 2572, 3072 mm; les diagonals tenen cotes de camp i de peça diferents.
- Layher France, *Catalogue des éléments*, pàgines 6 i 66: [travessers mètrics](https://www.layher.fr/permadoc/Catalogue_des_elements.pdf#page=6), [diagonals i accessoris d'esdeveniments](https://www.layher.fr/permadoc/Catalogue_des_elements.pdf#page=66). Les diagonals de planta corresponen a mòduls 2,07 × 2,07, 2,57 × 2,07, 2,07 × 1,04, 1,04 × 1,04, 2,57 × 2,57 i 2,00 × 2,00. Les diagonals verticals de 2,00 i 2,07 m inclouen alçades 0,5, 1, 1,5 i 2 m.
- Layher, *Allround catalogue*, [p. 15](https://www.freskoyapi.com/wp-content/uploads/2023/05/EN_Allround_CATALOGUE.pdf#page=15): els travessers de 1,04 i 1,29 corresponen a la meitat dels mòduls 2,07 i 2,57, respectivament. Per tant, les cotes modulars de meitat són 1036 i 1286 mm.

| Denominació comercial | Connexió CAD (mm) |
|---|---:|
| 0,73 | 732 |
| 1,04 | 1036 |
| 1,09 | 1088 |
| 1,29 | 1286 |
| 1,40 | 1400 |
| 1,57 | 1572 |
| 2,07 | 2072 |
| 2,57 | 2572 |
| 3,07 | 3072 |

Sèrie mètrica separada: 500, 1000, 1500, 2000, 2500, 3000 mm. `LYDEFAULT` pot persistir SYSTEM, METRIC o BOTH. `LYLINE` permet canviar-los dins d'una cadena amb E/M/B. Les diagonals en planta tenen les dues longituds de camp declarades; es col·loquen amb WCS exacte i escala unitària.

El preset EV104 és una preferència de dibuix, no una configuració aprovada de bastida. Els codis MOD són identificadors independents i no referències comercials de Layher. Les altres combinacions de diagonals són envolupants de traçat nominal; comprova la disponibilitat del producte i la variant concreta al catàleg vigent. Les plataformes i sòcols representen l'espai de la crugia, no una llargada física de fabricació.

## Ampliació Event / perfil U — v0.4.0

- Layher, *Sistemas para espectáculos*, [p. 7 i 15](https://acmandamios.com/uploads/content/documentos/Sistemas-para-Espectaculos-Layher.pdf#page=15): referències 5400.020, 5400.050, biga Event amb cantell de 180 mm; plataforma EV 5402.080, mòdul 1,04 x 2,07 m; mòduls EV100 i quadrats EV104. [Catàleg Event actual, p. 15](https://layher-content-prod.s3.eu-central-1.amazonaws.com/s3fs-public/2026-05/EN_Catalogue_Event.pdf#page=15) identifica també les bigues 5400.010, 5400.040 i 5400.070. Les cotes entre eixos són 1000, 1036, 2000, 2072 i 2572 mm. Les plataformes es representen per la crugia rectangular i no per la mida física de fabricació; origen a la meitat del costat curt, cara superior Z=0.
- Layher France, [catàleg, p. 7](https://www.layher.fr/permadoc/Catalogue_des_elements.pdf#page=7), i [Allround, p. 17](https://www.freskoyapi.com/wp-content/uploads/2023/05/EN_Allround_CATALOGUE.pdf#page=17): famílies U LW reforçada 2613 i U pont 2624; mòduls 1572, 2072, 2572, 3072. Seccions transversals, reforços i caps dibuixats de manera esquemàtica, no cotes de fabricació.
- Layher, [Allround p. 13](https://www.freskoyapi.com/wp-content/uploads/2023/05/EN_Allround_CATALOGUE.pdf#page=13), gat articulat 4003.000, classe nominal 60. [Allround p. 33](https://www.layher.it/cataloghi/EN_Allround_Catalogue.pdf#page=33) identifica abraçadora doble 4700.022. El model simbòlic de l'abraçadora té només una interfície nominal de tub de 48,3 mm; ni el gat ni l'abraçadora tenen ports o mecanisme certificats.

Les famílies noves no es declaren intercanviables amb un travesser O per capacitat o encaix, malgrat la mateixa longitud de camp. No s'han importat malles de fabricants ni de fitxers de projectes.

- [Layher Allround DOC0228, abril de 2026](https://layher-content-prod.s3.eu-central-1.amazonaws.com/s3fs-public/2026-04/NL-FR%20Catalogus%20Allround%20DOC0228%2004-2026.pdf#page=17): diagonals verticals LW de mig mòdul (1036 mm entre centres), referències 2680/104, 2681/104, 2682/104 i 2683/104 per alçades de 500, 1000, 1500 i 2000 mm.
