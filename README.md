# MapaTCC – Grudziądz, ul. Narutowicza 29 (Quake 2 / SiN)

Mapa do **Quake 2** (Yamagi Quake II) i **SiN Gold**, wygenerowana z prawdziwej okolicy
ul. Narutowicza 29 w Grudziądzu (ok. 200 × 200 m), z Klubem Komputerowym TCC na końcu podwórka.

![Cała mapa z góry](docs/plany/cala_mapa_z_gory.png)

## Co jest na mapie
- 78 budynków z **OpenStreetMap**, wysokości okapów i kalenic z **LiDAR (Geoportal, 2026)**, dachy dwuspadowe / płaskie tarasy
- fasady rysowane proceduralnie (moduły stylów kamienic, szkoły, willi, oficyn, garaży); oficyna 29A i klub mają fasady w stylu kamienicy nr 29
- spawn zawsze na chodniku przed sklepem **„Delikatesy u Teresy”** (lewe drzwi nr 29, patrząc z ulicy)
- przejścia bramami: **nr 29** i **nr 27** (na środku fasady) z ulicy na podwórka oraz brama przez budynek **nr 24** po drugiej stronie ulicy
- **Klub Komputerowy TCC** (7 stanowisk, bar w rogu z łukiem lady, płotek, słup, napis „TCC WINS”)
- **oficyna 29A**: korytarz ze schodami kręconymi na dach, biuro księgowej, biuro szefowej (bez komputera, fotele dla interesantów), drzwi między biurami
- **piekarnia** z szyldem „PIEKARNIA” i jej dalsza część, **magazyn mąki** (za ścianą z przejściem) i **ciastkarnia** – w magazynie i ciastkarni broń oraz amunicja
- 12 klatek schodowych (schody kręcone) na dachy, broń na dachach
- wrogowie **„Lulek”** na zachodnim końcu ul. Narutowicza (tylko gra jednoosobowa – w deathmatchu gry usuwają potwory)
- osłony do gry: barykady i kontenery, światło skalibrowane
- wersja dla SiN: mapa powiększona 1,3× (gracz SiN ma 72 jednostki i startuje 17 nad punktem), tekstury .swl, muzyka „chemmix” (SinCity)

## Plany
Plany robocze z kolejnych etapów (siatka 2 m, legenda w prawym górnym rogu każdego planu). Wszystkie są w `docs/plany/`.

### Cała mapa i podwórko nr 29
| plan | opis |
|---|---|
| [cała mapa](docs/plany/cala_mapa_z_gory.png) | cała mapa 200 × 200 m, siatka 10 m (kolumny A–T, wiersze 1–20): start gracza, broń, amunicja, Lulki, schody na dachy |
| [podwórko nr 29 z nazwami](docs/plany/podworko_narutowicza29_nazwy.png) | stan aktualny podwórka nr 29 z nazwami pomieszczeń: Ciastkarnia, Piekarnia (z dalszą częścią), Magazyn mąki |
| [nr 29 z góry](docs/plany/narutowicza29_z_gory.png) · [podwórko](docs/plany/narutowicza29_podworko.png) | pierwsze widoki z góry, na których nanoszone były poprawki |

### Oficyna 29A, piekarnia i przejścia (wersje v1–v10)
Kolejne wersje planu poprawek – każda wersja to jedna runda uwag, rysowana przed wstawieniem zmian do mapy.

| wersja | co się zmieniło |
|---|---|
| [v1](docs/plany/29A_v01.png) | pierwsza interpretacja uwag: wejście 12H do kamienicy, biuro księgowej po prawej, drugie drzwi 16H do biura szefowej, szyld „PIEKARNIA” nad wejściem 16G, likwidacja wejścia 17K, przejście 15D do piekarni |
| [v2](docs/plany/29A_v02.png) | przejście do piekarni przesunięte z 15D na 15E, nowe przejścia 18E/F i 20/21F |
| [v3](docs/plany/29A_v03.png) | dodatkowe przejście 13/14E |
| [v4](docs/plany/29A_v04.png) | ścianki korytarza i biur prostopadłe do ściany budynku 31A |
| [v5](docs/plany/29A_v05.png) | korytarz: ściana po lewej (północnej) stronie i schody kręcone na górę |
| [v6](docs/plany/29A_v06.png) | wejście 15E do piekarni na środku ściany |
| [v7](docs/plany/29A_v07.png) | 13/14C jako przejście z nr 29 do nr 27 |
| [v8](docs/plany/29A_v08.png) | likwidacja przejścia 13/14E, biuro księgowej mniejsze niż biuro szefowej |
| [v9](docs/plany/29A_v09.png) | drzwi do biura księgowej bliżej wejścia do 29A – wersja zatwierdzona do wygenerowania |
| [v10](docs/plany/29A_v10.png) | drzwi 14/15J między biurem księgowej a biurem szefowej |
| [zatwierdzony](docs/plany/29A_piekarnia_przejscia_zatwierdzony.png) | plan zatwierdzony, wstawiony do mapy |

### Dalsze zmiany na podwórku i ulicy
| plan | opis |
|---|---|
| [v11](docs/plany/plan_v11_szefowa_brama27.png) | biuro szefowej bez komputera, fotele dla interesantów; brama przez nr 27; fasady 29A i klubu jak nr 29 |
| [v12](docs/plany/plan_v12_brama27_srodek.png) | brama nr 27 przeniesiona na środek fasady |
| [spawn](docs/plany/spawn_delikatesy_u_teresy.png) | wszystkie punkty startu przed Delikatesami u Teresy |
| [v14](docs/plany/plan_v14_podworko_nazwy.png) | ściana z przejściem 7/8 w tylnym budynku nr 29 – za nią magazyn mąki |
| [v15](docs/plany/plan_v15_bron_magazyn_ciastkarnia.png) | broń i amunicja w magazynie mąki i w ciastkarni |
| [brama nr 24](docs/plany/brama_budynek_24.png) | przejście bramą przez budynek nr 24 na południe od ul. Narutowicza |

### Klub Komputerowy TCC
| plan | opis |
|---|---|
| [stan początkowy](docs/plany/klub_rzut_sali_stan_poczatkowy.png) | rzut sali przed poprawkami |
| [v2](docs/plany/klub_plan_v2.png) · [v3](docs/plany/klub_plan_v3.png) · [v5](docs/plany/klub_plan_v5.png) · [v6](docs/plany/klub_plan_v6.png) | kolejne propozycje układu stanowisk, baru i płotka |
| [v4](docs/plany/klub_plan_v4.png) | **wybrany układ** – wstawiony do mapy |

## Struktura
| folder | zawartość |
|---|---|
| `tools/gen_grudziadz.py` | generator mapy (.map) z danych OSM + LiDAR |
| `tools/gen_tex.py`, `facades*.py` | tekstury proceduralne i fasady (.wal) |
| `tools/sin_port.py` | konwersja mapy i tekstur do SiN (.swl, słowa kluczowe powierzchni, encje, potwory, muzyka) |
| `tools/lidar_extract.py`, `lidar_heights.py` | wysokości budynków z chmury punktów Geoportalu |
| `tools/nmt.py` | sprawdzenie terenu (NMT GUGiK) – teren płaski |
| `tools/plan_klub.py`, `draw_poprawki.py`, `render_top2.py`, `nazwy.py` | rysowanie planów, widoku z góry i nazw pomieszczeń |
| `tools/make_pak.py`, `extract_palette.py` | pak z teksturami, paleta Quake 2 z Twojej gry |
| `data/` | `data.json` (OSM), `lidar_h.json` (wysokości z LiDAR) |
| `textures/miasto/` | tekstury .wal |
| `maps/` | wygenerowane .map (Quake 2) i `maps/sin/` (SiN) |
| `docs/plany/` | plany robocze (opis wyżej) |

## Budowanie – Quake 2
```
pip install pillow numpy matplotlib
python tools/extract_palette.py C:\Games\Quake2\baseq2\pak0.pak      # paleta z Twojej gry
python tools/gen_grudziadz.py data/data.json maps/grudziadz.map
python tools/make_pak.py textures/miasto C:\Games\Quake2\baseq2\pak1.pak
q2tool -bsp -vis -rad -threads 12 -subdiv 240 -basedir C:\Games\Quake2\baseq2 maps/grudziadz.map
```
`-subdiv 240` jest potrzebne (limit MAX_PATCHES). W grze: `map grudziadz` (deathmatch: najpierw `deathmatch 1`).

## Budowanie – SiN Gold
```
python tools/sin_port.py textures/miasto maps/grudziadz.map out
```
Skompiluj `out/maps/grudziadz.map` narzędziami z SDK SiN (`qbsp3`, `qvis3`, `qrad3 -chop 128`) w folderze, którego
ścieżka zawiera katalog o nazwie dokładnie `sin` (np. `...\sin\base\maps\`), potem skopiuj `grudziadz.bsp` do
`SiN Gold\base\maps\` i `out\textures\miasto\*.swl` do `SiN Gold\base\textures\miasto\`.

## Czego tu nie ma (celowo)
- plików gier (paki, paleta Quake 2, narzędzia SDK SiN) – potrzebna własna kopia gier;
- fasady nr 29 (`n29.wal`) – powstała ze zdjęcia, które można wykorzystać tylko prywatnie; skrypt `tools/n29_tex.py`
  zrobi ją z Twojego własnego zdjęcia (bez niej ściana nr 29 będzie bez tekstury);
- danych odczytanych ze zrzutów zdjęć lotniczych (kolory dachów, drzewa) – mapa i plany w repozytorium mają drzewa tylko z OSM.

## Źródła danych
- © współtwórcy **OpenStreetMap**, licencja ODbL – `data/data.json`
- **Geoportal / GUGiK**: chmura punktów LiDAR (arkusz N-34-86-D-a-1-1-3-3, 2026) i NMT – `data/lidar_h.json`
- fasady i tekstury: rysowane proceduralnie na podstawie zdjęć referencyjnych (bez użycia pikseli zdjęć)
