# Bygga 3D-platserna

Körs på dator, inte vid publicering. Kräver `pip install bpy` och `npx gltf-transform`.

1. `python3 tools/3d/bygg_platser.py /tmp/platser` bygger modellerna med Blender.
2. `npx gltf-transform meshopt /tmp/platser/kok.glb 3d/platser/kok-2.glb` krymper en modell. Ge den ett nytt namn och ändra
   sökvägen i `hamtaPlats` i `3d/js/rummet.js`, annars ligger den gamla kvar i webbläsaren i sju dagar.
3. `python3 tools/3d/platser_layout.py .` skriver `3d/data/platser.json`: ljus, kameror, ljud och vilken story som hör till vilken plats.

`mat_intervjuer.py BREDD HÖJD` mäter för alla 120 storyer om källans svar syns ovanför frågorna.
Den behöver Playwright, Chrome, en lokal server på port 8107 och three.js i `node_modules`.
