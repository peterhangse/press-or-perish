# CONTEXT.md — press-or-perish

**"Press or Perish"** — journalistsimulerings-roguelike (Papers Please-inspirerad)
i 1970-talets Småland. Spelaren är nyutexaminerad reporter som måste överleva
5 dagar × 3 städer utan att bli sparkad. Ren vanilla JS/HTML/CSS, **ingen build,**
**ingen backend** — dombaserad rendering, inte `<canvas>`.

## Två versioner, ett spel (dec 2026)

Spelaren väljer 2D eller 3D när hen trycker New Game (`js/ui/version-chooser.js`). **2D är originalet och ska alltid finnas kvar.**
Commit `f1e3b28` är spelet som det såg ut innan 3D kom till.

- `index.html` = 2D. `3d/index.html` = samma spel med 3D-rum bakom.
- Alla kör samma `js/`, `css/`, `data/` och `audio/`. En ändring i en text eller en regel syns i alla.
- `js/rum.js` är krokarna: tomma funktioner som spelet anropar när ett rum kan reagera.
  `3d/index.html` byter via sin import map ut `js/rum.js` mot `3d/js/rummet.js` och
  `js/engine/audio-manager.js` mot `3d/js/audio-manager.js`. En ny krok måste finnas i båda filerna.
- Ska något bara gälla 3D: `if (Rum.aktiv)`. Utseendet för 3D ligger i `3d/3d.css`, som laddas sist.
- `3d/index.html` är en kopia av `index.html` med `<base href="../">`. Ändras HTML-strukturen
  i den ena ska den andra ändras också.
- 2D och 3D delar sparfil, topplista och prestationer (samma localStorage), så en vecka går att fortsätta i den andra.
- Saknas WebGL eller fallerar en fil visar 3D-sidan 2D-utseendet i stället.
- three.js laddas från jsDelivr. Rösterna är AI-gjorda (Kokoro-82M, Apache 2.0) och märkta så på startsidan.
  Alla 120 intervjuer och de tre cheferna är inlästa. En ändrad replik måste läsas in på nytt, annars säger rösten den gamla texten.
  Rader utan röst skrivs ut med skrivmaskinsljud.
- **Trafik:** Firebase gratisnivå är 10 GB i månaden för hela sajten, och går den över stängs även 2D av.
  Lägg därför inget tungt i `3d/` i onödan. Bild-, modell- och ljudfiler i `3d/` ligger i webbläsarens cache i sju dagar,
  så en ändrad fil behöver ett nytt namn. Första 3D-besöket hämtar ungefär 7 MB, varje intervju 0,7 MB till.
- **Intervjuplatser:** 16 platser (kök, gård, hamn, kyrka, krog med flera). `3d/data/platser.json` säger vilken story som
  hör till vilken plats, var kameran står och hur ljuset är. Modellen `3d/platser/<plats>.glb` hämtas när spelaren öppnar papperet.
  En story utan plats hamnar på kaféet. Utomhus väljer storyns id vädret (`DAG` och `UTE` i `rummet.js`). Klockan visar 12.00
  vid intervjun, så det ska vara dagsljus ute.
- **Text i 3D:** texten skrivs i samma takt som i 2D och rösten går bredvid. Källans hela svar ska synas ovanför frågorna.
  Ryms det inte visas "Read it all" (`matta()` i `rummet.js`). Ändras textstorlekar i `3d/3d.css` ska alla storyer kontrolleras,
  de längsta är `skeppsmekanikerns_ritningar`, `lindstroms_ode` och `apotekets_recept`.
- **Startsidan** är samma i båda: `#poster` är en bild av redaktionen (`img/start_liggande.jpg`, `img/start_staende.jpg`) med regn från
  `js/ui/poster.js`. I 3D tar det riktiga rummet över när det är klart. Ändras rummet eller kameran ska bilderna tas om.
  Sidorna skickar spelaren vidare med `#new` och `#continue` i adressen, som `boot()` läser.
- **Intro:** New Game visar alltid öppningsscenerna med knappen "Skip intro scenes". Den som har spelat förut (`pop_run_count`) får
  en rad av Gunnar i stället (`AGAIN` i `onboarding.js`, röst i `rost_gunnar_igen.mp3`) och går direkt till måndag.
- **Pekskärm:** `js/ui/touch.js` och `css/touch.css` gäller 2D och 3D. Klassen `finger` sätts när spelaren använder ett finger.
  Då finns tangenter på skärmen för namnet om skärmen är större än en telefon. Allt går med ett tryck, inga svep.
  I 3D får alla skärmar som är minst 560 px på kortsidan klassen `pek` och utseendet i `3d/large.css`: alla papper läsbara samtidigt
  (`pekbord()` i `rummet.js`). Telefoner har kvar papperen på bordet som man lyfter ett i taget.
- **Kioskläge:** `?kiosk` (eller `?kiosk=300` för 300 sekunder, `?kiosk=0` stänger av). Ligger i `js/kiosk.js`, gäller fliken och följer med
  mellan 2D och 3D. Egen lagring med prefixet `pek_`, topplistan sparar bara initialer, och besökarens spår raderas efter 120 sekunder
  utan tryck. Utan kioskläge raderas aldrig något. Den gamla adressen `/touch/` leder dit.

## Teknik (verifierat)

- Vanilla JS ES-moduler + `fetch()` av JSON. Ingen ramverksfil, ingen buntare.
- `index.html` laddar `js/main.js` + 10 CSS-filer. Cache-busting via `?v=<n>`.
- **UI-språk = engelska** (`lang="en"`) med svensk krydda (namn, platser,
  stämplar som "MOTTAGET"). OBS: äldre beskrivningar påstod svensk UI — det är
  inaktuellt; det är ett internationellt val enligt PRD.
- 2D: all grafik är CSS pixel-art (div-block). Enda bildfilerna är valkorten i `img/`. Google Fonts.
- Ljud: 3 MP3-spår i `audio/` + 12 SFX syntade live i Web Audio (`sfx-engine.js`).

## Struktur

| Sökväg | Roll |
|---|---|
| `js/main.js` | Orkestrerare + flöde (ingen game-loop — event/callback-styrd state-maskin) |
| `js/engine/` | Ren logik utan DOM: `game-state`, `day-generator`, `interview-engine`, `scoring-engine`, `competitor-ai`, `data-loader`, `audio-manager`, `achievements` |
| `js/ui/` | 11 DOM-renderare: desk, interview, publish, results, transition, gameover, onboarding, components (HUD), npc-sprites, achievements-ui, screen-manager |
| `data/` | 4 JSON: `stories.json` (120), `npcs.json` (84), `boss-dialogue.json`, `towns.json` (3) |
| `css/` | 10 tematiska ark (variabler + town-teman `town-{id}`) |
| `js/rum.js` | Krokar för 3D, gör ingenting i 2D |
| `3d/` | 3D-versionen: rum, figurer, röster, texturer och eget utseende |
| `tools/` | Python-auditverktyg (stdlib) — `validate.py`, `audit_prd.py` m.fl. |
| `touch/` | Bara en vidarebefordran till kioskläget |
| `tools/3d/` | Skripten som bygger 3D-platserna, se `LÄSMIG.md` där |
| `PRD.md` | 17 sektioners kravdokument v2.0 (maskinläsbar versionsrad + räknare) |

## Mekanik (dagsslinga)

1. **Dagövergång** (~3 s) → 2. **Desk** (08:15): välj 1 av 8 lead-kort (svårighet
   stiger per dag) → 3. **Intervju** (12:00): Q1 = 1 av 4 arketyper
   (friendly/direct/pressure/silence) → NPC-svar → Q2 = 3 storyspecifika
   följdfrågor → tier 0–3. **Deterministisk lookup**:
   `story.interview.branches[q1].outcomes[q2]` = `{tier, response, perish?}`.
   Poäng = `base_value + tier×2` → 4. **Resultat** (23:00): poäng vs konkurrent,
   deficit ändras → vid **deficit ≤ −10 = PERISHED** (game over).
3 städer × 5 dagar, alla med egna stories, boss och escalation.

**Kända detaljer:**
- `publish-screen.js` (rubrikval + sömn) är **implementerad men förbikopplad** —
  main.js auto-pickar rubrik 0 och hoppar direkt till resultat. Död kod idag.
- Dag 0/tutorial (onboarding 13 steg), räknas inte på deficit.
- Intervjun visar NPC:ns namn och titel från storyn (`npc_name`/`npc_title`),
  samma text som lead-kortet. `npcs.json` ger sprite, demeanor och reservroll. Har personen en annan roll i storyn
  skrivs beskrivningen i storyns eget fält `demeanor`, annars luktar apotekaren fisk.
- **Poängregler:** allt ligger i `js/engine/balance.js`, konkurrentens poäng i `data/towns.json` och vilket öppningssätt som passar vem
  i `data/approaches.json`. Mät med `node tools/bugtest/balans.mjs` innan något ändras. Målet är att den som läser personerna rätt
  sju gånger av tio klarar alla tre städerna i ungefär vart tredje försök.
- **Press:** `todaysStake()` i `main.js` räknar ut vad dagen kräver. Morgonkortet och raden högst upp visar det. Från -7 får `#game-wrapper` klassen `fara`.
  Samma NPC kan ha olika roller i olika stories (t.ex. Gunnar Ek som bonde).
- Dev-knappen "⚙ Skip to town" visas bara i dev-läge: localhost/127.0.0.1
  eller `?dev` i URL:en (`isDevMode()` i main.js).
- `prefers-reduced-motion: reduce` hanteras globalt i `css/variables.css`:
  animationer hoppar till slutläget, flash-overlay stängs av.
- 50 achievements, 1 440 intervjuutfall totalt.
- `difficulty` får bara vara `easy`, `medium` eller `hard`. Andra värden delas aldrig ut.
- Spelet utspelar sig i november 1974. Texter och löner ska stämma med det.

## Regler/kontrakt (viktigt!)

- **"Content IS logic"** — allt sitter i JSON-lookup-tabeller; engine är bara en
  läsare. Ingen dold state/hästartik.
- `js/engine/` = rena funktioner utan DOM ("portabla till Godot"); `js/ui/` =
  DOM + events.
- **Efter ändring:** uppdatera `PRD.md` och kör `tools/audit_prd.py` (gate).
  `tools/validate.py` och `audit_text_lengths.py` kontrollerar innehållsgränser.
- Dock: räkna/sifferdrift finns (PRD säger 44 achievements, kod har 50).

## Köra / deploya

- Lokalt: `python3 -m http.server 8000` (kräver modern webbläsare, ES-moduler).
- Deploy: push till `main` → GitHub Actions (`firebase-hosting-merge.yml`)
  deployar live automatiskt till https://press-or-perish.web.app.
- Firebase-projekt `press-or-perish`, publicerar från reporoten (ignorerar `*.md`,
  dolda filer, `musik_audio/` och `tools/`). Säkerhetsrubrikerna ligger i `firebase.json`.
  Ta inte bort dem, annars försvinner skyddet vid nästa push.
- Cache-busting: höj `?v=<n>` i `index.html` när CSS/JS ändras i `index.html` och `3d/index.html` (nu `v=23`).
- **Bugtest:** `tools/bugtest/` innehåller en testrobot som spelar slumpmässigt och kontrollerar regler efter varje steg.
  `apa.py` spelar (Chrome, `--motor webkit` för Safari, `--motor firefox`), `regler.js` är reglerna, `regler.mjs` prövar
  alla utfall och all text, `ovrigt.py` tar tangentbord, minne och trasigt nät, `kontrast.py` mäter läsbarhet.
  Kör `apa.py --plantera NAMN` ibland: den lägger in ett känt fel som roboten ska hitta. Kör alltid 3D i webkit före publicering.
  Safaris motor kraschade i december 2026 av en övergång på `filter` som Chrome inte brydde sig om.
- `tools/validate.py` är trasig mot nuvarande `npcs.json` (förväntar dict per
  stad, filen är en lista) — känt fel, inte rättat.
## Tillgänglighet och mobil (dec 2026)

- Tangentbord: `js/ui/a11y.js` (`keyClickable`) gör leadkorten och
  dagsövergångarna fokuserbara (Tab) och klickbara med Enter/mellanslag. Enter eller
  mellanslag på startskärmen startar. Fokusring via `:focus-visible`.
- Stående mobil: menyn står upp (`html.meny-upp`). 2D-spelet vrids 90° med CSS (`html.sideways`, `scaleCanvas()` byter bredd och höjd)
  och rättar in sig när telefonen vänds. 3D har ett eget läge för stående mobil.
- Minsta träffytor: chefslappens kryss 24 px, ljud- och prestationsknappen minst 24 px höga.
- Favicon (inline SVG) och metabeskrivning i `index.html`. Cache-bust `?v=23`.
