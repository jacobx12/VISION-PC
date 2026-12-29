# VISION PC 1.4.0 — návod

PC verzia asistenta **VISION** (rovnaký projekt ako mobilná VISION 8.13.0).
Beží lokálne na tvojom počítači ako webové rozhranie v prehliadači — nič sa
neinštaluje na internet a nič sa nikam neodosiela okrem volaní na AI
providerov, ktorých si sám vyberieš a zapneš.

## Čo potrebuješ

- Windows PC (funguje aj na Linuxe a macOS cez priložené štartovacie súbory)
- **Python 3** — ak ho nemáš: https://www.python.org/downloads/
  (pri inštalácii zaškrtni „Add python.exe to PATH")
- Prehliadač — na hlasové ovládanie najlepšie **Chrome alebo Edge**
  (rozpoznávanie hlasu je funkcia prehliadača)

## Spustenie

1. Rozbaľ ZIP niekam na disk (napr. do Dokumentov).
2. Dvojklik na **`Start VISION.cmd`**.
3. Otvorí sa okno servera a po chvíli aj **vlastné okno programu VISION**
   (Edge/Chrome v režime aplikácie — vlastné okno a ikona na lište, bez
   kariet prehliadača; keď sa taký prehliadač nenájde, otvorí sa bežný
   prehliadač na `http://127.0.0.1:8770/`).
4. Vypnutie: zatvor okno servera (alebo v ňom stlač Ctrl+C).

### Beh na pozadí (nové v 1.2.0)

VISION je čisto Python kód (žiadne .exe), v štýle Ultron PC:

- **`Start VISION Pozadie.cmd`** — spustí VISION **bez čierneho okna**
  (cez `pythonw`). Okno programu sa otvorí, server beží ďalej na pozadí
  aj po zatvorení okna programu.
- **`Otvor VISION.cmd`** — keď VISION už beží, len znovu otvorí jej okno.
  Druhý server sa nikdy nespustí (druhý štart len ukáže okno).
- **`Stop VISION.cmd`** — pozadie čisto zastaví (zavolá lokálne
  `/api/shutdown`, prípadne ukončí proces podľa `data/vision.pid`).

Server počúva **len na 127.0.0.1** — z iného počítača v sieti sa k nemu
nedostane nikto.

## Prvé nastavenie (API kľúče)

1. V appke choď do sekcie **API**.
2. Pri providerovi vlož **svoj vlastný API kľúč** a stlač **Uložiť kľúč**.
   - Free: OpenRouter (openrouter.ai), NVIDIA (build.nvidia.com),
     Google Gemini (Google AI Studio), Groq (console.groq.com)
   - Platené (zapínajú sa ručne): Claude, OpenAI, Cloudflare Workers AI
     (treba aj Account ID)
   - „Another AI (Custom)": ľubovoľná OpenAI-kompatibilná adresa (…/v1)
3. Tlačidlom **Test** overíš, či kľúč funguje. Šípkou ↻ vieš načítať
   aktuálny katalóg modelov zo svojho účtu.
4. V Chate nechaj model na **Auto (FREE FIRST)** — VISION skúša najprv
   free providerov a pri chybe prejde na ďalšieho, ako v mobile.

**Kľúče sa ukladajú len na tomto PC** do súboru `data/config.json`, ktorý
vznikne až po prvom uložení. V balíku ZIP žiadny kľúč nie je a nikdy
nebude. Na rozdiel od telefónu (šifrované úložisko) je tu súbor obyčajný
JSON — priečinok appky preto drž v súkromí svojho účtu.

## Čo vie PC verzia

- **Domov** — modré časticové jadro (animované, reaguje na premýšľanie
  a rozprávanie), pozdrav podľa dennej doby (neutrálny — meno sa zobrazí
  len ak si ho nastavíš v Nastaveniach), Dve správy (čo je hotové /
  čo čaká alebo chýba)
- **Chat** — rozhovor s providermi ako v mobile (Gemini, OpenRouter,
  NVIDIA, Groq, Cloudflare, OpenAI, Claude, Custom), režim Auto
  s FREE FIRST a fallbackom, výber konkrétneho modelu, tlačidlo Stop,
  história konverzácie, pamäť sa pridáva do kontextu
- **Hlas** — mikrofón a predčítanie odpovedí cez Web Speech API
  prehliadača (SK aj EN). Ak prehliadač rozpoznávanie nepodporuje,
  appka to poctivo ukáže odznakom „voice limited" a textový chat
  funguje ďalej
- **Studio** — z popisu podnikania vygeneruje návrh jednostránkového
  webu (3 štýly), náhľad a stiahnutie HTML. Len návrh, nič sa nepublikuje
- **Pamäť** — fakty o tebe: pridanie, úprava a mazanie po jednom,
  vymazanie všetkého; príkaz v chate „zapamätaj si: …" / „remember: …"
  fakt uloží priamo
- **Nástroje** — počasie (Open-Meteo, bez kľúča), kalkulačka, generátor
  hesiel, systémové info
- **Pilot PC** — ovládanie počítača podľa vzoru ChatGPT Skydive
  (podrobne nižšie)
- **Nastavenia** — jazyk rozhrania **English (základ) / Slovenčina**,
  meno používateľa (nepovinné), jazyk a rýchlosť hlasu, export pamäte
  a nastavení, zmazanie kľúčov a pamäte

## Pilot PC (nové v 1.1.0)

Režim, v ktorom VISION za teba ovláda tento počítač — podobne ako
ChatGPT Skydive od OpenAI. Úprimné porovnanie schopnosť za schopnosťou
je v súbore `SKYDIVE-CHECKLIST.md` (v projektovom priečinku).

**Ako to funguje:** zadáš úlohu (textom alebo hlasom) → Pilot urobí
snímku obrazovky → pošle ju vision modelu providera, ktorého si vyberieš
(tvoj vlastný kľúč zo sekcie API) → model vráti **jednu akciu** vo
formáte JSON (klik, dvojklik, písanie, klávesa, scroll, čakanie,
opýtať sa používateľa, hotovo) → akcia sa vykoná a zapíše do živého
logu → slučka pokračuje, najviac po nastavený počet krokov (default 25).

**Čo na to potrebuješ:**
- **Windows** — reálne klikanie a písanie beží cez Win32 (ctypes,
  bez doinštalovania čohokoľvek). Na Linuxe/macOS Pilot len plánuje
  v Test režime.
- **Vision model** — v sekcii API si pri zvolenom providerovi nastav
  model, ktorý rozumie obrázkom (napr. Gemini Flash, GPT-4o/mini,
  Claude, vision modely na OpenRouter/NVIDIA). Textový model Pilota
  „nevidí" a úlohy mu nepôjdu.
- Snímky obrazovky sa posielajú **tomuto providerovi** — pred štartom
  pozatváraj súkromné veci (heslá, bankovníctvo), rovnako ako pri
  Skydive.

**Bezpečnosť (ako pri Skydive):**
- Veľké tlačidlo **STOP** úlohu okamžite ukončí. Rovnako funguje
  kláves **Escape** a presunutie myši do **ľavého horného rohu**
  obrazovky.
- **Pohyb tvojej myši Pilota pozastaví** — pokračuje až po tlačidle
  Pokračovať.
- Pred **citlivými akciami** (odoslanie, mazanie, platba, objednávka,
  publikovanie…) Pilot zastaví a čaká na tvoje **Potvrdiť / Preskočiť**.
  Rozpozná ich podľa označenia od modelu aj podľa kľúčových slov.
  Vypnúť sa to dá odškrtnutím v rozhraní — neodporúčame.
- **Test režim (dry-run)** — Pilot akcie len plánuje a zapisuje,
  nič nevykonáva. Ideálne na prvé overenie s novým modelom.

## Agent a pripojenia (nové v 1.4.0)

**Agent** je samostatná sekcia, kde VISION sama rozmýšľa a pracuje.
Zadáš úlohu a ona krok za krokom volí nástroje, pozerá sa na výsledky
a pokračuje, kým nemá odpoveď:

- **Web** — sama vyhľadáva (DuckDuckGo, bez kľúča) a číta stránky.
  V sekcii Agent je aj panel „Web vo VISION": vyhľadávanie a čítanie
  stránok priamo v aplikácii.
- **Tento PC** — hľadá súbory v tvojich priečinkoch (Domov, Dokumenty,
  Stiahnuté, Plocha), číta textové súbory, listuje priečinky, vidí
  bežiace procesy a systémové info, vie si uložiť poznámku do
  `data/agent/`.
- **Aplikácie** — cez sekciu **Pripojenia** si sám napojíš: GitHub
  (repozitáre a issues), Telegram bot, Discord webhook, Notion
  (vyhľadávanie), Todoist (úlohy), Home Assistant (stavy zariadení),
  Spotify (vyhľadávanie skladieb). Pri každom je pole na token/kľúč
  a tlačidlo **Test**, ktoré pripojenie naozaj overí.
- **Bezpečnosť** — otváranie aplikácií a odosielanie správ (Telegram,
  Discord) Agent bez tvojho **Potvrdiť** neurobí. STOP ho zastaví.
  Čítanie súborov je obmedzené na tvoje používateľské priečinky
  a textové typy súborov.
- **Bez AI kľúča** Agent nevie rozmýšľať, ale stále vie priamo
  vyhľadať na webe a ukázať výsledky aj s prečítanou prvou stránkou.

Limity povedané rovno: prístup má ku všetkému, čo na PC smie tvoj
používateľský účet a čo dovoľujú tokeny, ktoré si sám zadal. Nemá
admin práva, nevidí heslá a Spotify vie len vyhľadávať (prehrávanie
potrebuje plné OAuth prihlásenie, to tu nie je).

**Nové v 1.3.0:**
- **Zmena úlohy počas behu** — do poľa pod úlohou napíšeš nový pokyn
  a stlačíš „Zmeniť úlohu"; Pilot od ďalšieho kroku pokračuje podľa
  nového zadania (históriu krokov vidí ďalej).
- **Režimy rýchlosti** — Rozvážna / Vyvážená / Rýchla (pauza medzi
  krokmi Pilota).
- **Zdravie providerov v chate** — po 3 prechodných chybách za sebou
  (timeout, 429, 5xx) Auto providera na chvíľu preskočí (60 s, pri
  opakovaní dvojnásobok) namiesto toho, aby na ňom zakaždým viselo;
  úspech počítadlo vynuluje. Chyby typu zlý kľúč/kvóta sa nepočítajú.

**Limity, povedané rovno:** žiadny živý video stream (slučka
snímka → akcia je pomalšia, rádovo sekundy na krok), žiadne kreslenie
na obrazovku, prepínanie aplikácií len klikom alebo Alt+Tab, a
úspešnosť závisí od kvality zvoleného vision modelu. Podrobnosti
a zdroje sú v `SKYDIVE-CHECKLIST.md`.

## Čo je oproti mobilnej verzii inak / čo chýba

- **Offline lokálny model** (Qwen v telefóne) tu nie je — PC verzia
  používa len cloudových providerov s tvojimi kľúčmi
- **Wake word** a práca na pozadí tu nie sú — stránka musí byť otvorená
- **Ovládanie telefónu, fotoaparátu a senzorov** je vec mobilnej
  verzie; PC verzia telefón neovláda. Svoj vlastný počítač však od
  verzie 1.1.0 ovláda cez **Pilot PC** (pozri vyššie)
- Hlas závisí od prehliadača (najlepšie Chrome/Edge); Firefox
  rozpoznávanie reči nepodporuje
- Kľúče sú na PC v nešifrovanom lokálnom súbore (pozri vyššie)

## Úprimná poznámka k testovaniu

Appka bola otestovaná v našom Linux prostredí (server, API, pamäť,
router vrátane živého testu cez lokálneho falošného providera).
Z Pilota PC je tu otestovaná celá plánovacia slučka vrátane brány
citlivých akcií (simulovaný model: klik/písanie/klávesa/hotovo,
potvrdiť aj preskočiť, STOP počas čakania) a PNG kódovanie snímok.
**Reálne klikanie a písanie na skutočnom Windowse sme overiť nemohli**
(Win32 vrstva je oddelená a na Linuxe sa nespúšťa) — prvý živý test
Pilota preto urob najprv v Test režime (dry-run) a až potom naostro
pri jednoduchej úlohe. Ak niečo na Windowse nepojde, pošli nám presný
text chyby z okna servera a opravíme to.

## Súbory

- `vision_pc.py` — celý server (len štandardná knižnica Pythonu)
- `web/` — rozhranie (HTML/CSS/JS)
- `data/` — vznikne pri prvom spustení: `config.json` (kľúče a
  nastavenia), `memory.json` (pamäť). Tieto súbory do ničoho nekopíruj —
  obsahujú tvoje kľúče
