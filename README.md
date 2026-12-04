# MapaTCC – Grudziądz, ul. Narutowicza 29 (Quake 2 / SiN)

Mapa multiplayer do **Quake 2** (Yamagi Quake II) i **SiN Gold**, wygenerowana z prawdziwej okolicy
ul. Narutowicza 29 w Grudziądzu (ok. 200 × 200 m), z Klubem Komputerowym TCC na końcu podwórka.

## Co jest na mapie
- 78 budynków z **OpenStreetMap**, wysokości okapów i kalenic z **LiDAR (Geoportal, 2026)**, dachy dwuspadowe / płaskie tarasy
- fasady rysowane proceduralnie (moduły stylów kamienic, szkoły, willi, oficyn, garaży), szyldy „Delikatesy u Teresy” i „Klub Komputerowy TCC”
- przejście bramą nr 29 na podwórko, **Klub Komputerowy TCC** (7 stanowisk, bar w rogu z łukiem lady, płotek, słup, napis „TCC WINS”)
- 12 klatek schodowych (schody kręcone) na dachy + schody kręcone w korytarzu oficyny 29A, cała broń na dachach
- oficyna 29A: wejście z podwórka na korytarz, biuro księgowej, biuro szefowej (osobne wejście), ścianki prostopadłe do ściany 31A
- piekarnia z szyldem „PIEKARNIA” (lada, regały z chlebem, piec) i wewnętrzne przejścia: nr 27 ↔ tył nr 29 ↔ piekarnia ↔ zaplecze ↔ sklep nr 29
- osłony do gry: barykady i kontenery, światło skalibrowane
- wersja dla SiN: mapa powiększona 1,3× (gracz SiN ma 72 jednostki i startuje 17 nad punktem), tekstury .swl

## Struktura
| folder | zawartość |
|---|---|
| `tools/gen_grudziadz.py` | generator mapy (.map) z danych OSM + LiDAR |
| `tools/gen_tex.py`, `facades*.py` | tekstury proceduralne i fasady (.wal) |
| `tools/sin_port.py` | konwersja mapy i tekstur do SiN (.swl, słowa kluczowe powierzchni, encje) |
| `tools/lidar_extract.py`, `lidar_heights.py` | wysokości budynków z chmury punktów Geoportalu |
| `tools/nmt.py` | sprawdzenie terenu (NMT GUGiK) – teren płaski |
| `tools/plan_klub.py` | rysunek planu klubu |
| `tools/make_pak.py`, `extract_palette.py` | pak z teksturami, paleta Quake 2 z Twojej gry |
| `data/` | `data.json` (OSM), `lidar_h.json` (wysokości z LiDAR) |
| `textures/miasto/` | tekstury .wal |
| `maps/` | wygenerowane .map (Quake 2) i `maps/sin/` (SiN) |
| `docs/plany/` | plany robocze: Klub TCC (wersje v2–v6, wybrana v4), widok z góry, plan 29A / piekarni / przejść |
| `docs/` | podgląd modułów fasad |
| `tools/plan_klub.py`, `draw_poprawki.py`, `render_top2.py` | rysowanie planów i widoku z góry |

## Budowanie – Quake 2
```
pip install pillow numpy matplotlib
python tools/extract_palette.py C:\Games\Quake2\baseq2\pak0.pak      # paleta z Twojej gry
python tools/gen_grudziadz.py data/data.json maps/grudziadz.map
python tools/make_pak.py textures/miasto C:\Games\Quake2\baseq2\pak1.pak
q2tool -bsp -vis -rad -threads 12 -subdiv 240 -basedir C:\Games\Quake2\baseq2 maps/grudziadz.map
```
`-subdiv 240` jest potrzebne (limit MAX_PATCHES). W grze: `map grudziadz`.

## Budowanie – SiN Gold
```
python tools/sin_port.py textures/miasto maps/grudziadz.map out
```
Skompiluj `out/maps/grudziadz.map` narzędziami z SDK SiN (`qbsp3`, `qvis3`, `qrad3 -chop 300`) w folderze, którego
ścieżka zawiera katalog o nazwie dokładnie `sin` (np. `...\sin\base\maps\`), potem skopiuj `grudziadz.bsp` do
`SiN Gold\base\maps\` i `out\textures\miasto\*.swl` do `SiN Gold\base\textures\miasto\`.

## Czego tu nie ma (celowo)
- plików gier (paki, paleta Quake 2, narzędzia SDK SiN) – potrzebna własna kopia gier;
- fasady nr 29 (`n29.wal`) – powstała ze zdjęcia, które można wykorzystać tylko prywatnie; skrypt `tools/n29_tex.py`
  zrobi ją z Twojego własnego zdjęcia (bez niej ściana nr 29 będzie bez tekstury);
- danych odczytanych ze zrzutów zdjęć lotniczych (kolory dachów, drzewa) – mapa z repozytorium ma drzewa tylko z OSM.

## Źródła danych
- © współtwórcy **OpenStreetMap**, licencja ODbL – `data/data.json`
- **Geoportal / GUGiK**: chmura punktów LiDAR (arkusz N-34-86-D-a-1-1-3-3, 2026) i NMT – `data/lidar_h.json`
- fasady i tekstury: rysowane proceduralnie na podstawie zdjęć referencyjnych (bez użycia pikseli zdjęć)
