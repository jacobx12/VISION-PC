# Skydive (OpenAI) — checklist schopností a porovnanie s naším Pilot PC

Výskum: 2026-12-29. Zdroje sú uvedené pri položkách; kľúčové fakty sú
krížovo overené aspoň z dvoch zdrojov. Skydive = režim ovládania počítača
v desktopovej appke ChatGPT, spustený 14. 12. 2026 (macOS), Windows verzia
18. 12. 2026, model GPT-6.1 Terra.

Stav u nás znamená stav nového režimu **Pilot PC** vo VISION PC 1.1.0.

## Ako vidí a koná

| # | Schopnosť Skydive | U nás | Zdroj / poznámka |
|---|---|---|---|
| 1 | Živý video stream celej plochy — model vidí obrazovku kontinuálne, aj počas akcií | **NEROBÍME** | OpenAI oznámenie „Meet Skydive" (cez SmashingApps, Zeniteq). My používame klasickú slučku screenshot → akcia → screenshot. Je to pomalšie, ale funguje s bežnými vision API a bez špeciálnej infraštruktúry. |
| 2 | Vníma kontext zo snímok obrazovky a reaguje naň | **ROBÍME** | Po každom kroku nová snímka, ktorú model vyhodnotí. |
| 3 | Klik myšou (vlastný kurzor) | **ROBÍME** | Win32 `SetCursorPos` + `mouse_event` (ctypes). |
| 4 | Dvojklik | **ROBÍME** | Akcia `double_click`. |
| 5 | Písanie textu | **ROBÍME** | Akcia `type` (SendInput, Unicode). |
| 6 | Klávesy a skratky (Enter, Alt+Tab, Ctrl+…) | **ROBÍME** | Akcia `key` vrátane kombinácií. |
| 7 | Scroll | **ROBÍME** | Akcia `scroll`. |
| 8 | Prepínanie medzi aplikáciami | **ČIASTOČNE** | Len klikom (taskbar, okno) alebo Alt+Tab — žiadne priame API na správu okien ani spúšťanie programov. (Skydive prepína appky natívne; Lexology, iForAI.) |
| 9 | Režim „Guide": kreslí a zvýrazňuje na obrazovke, kružkuje tlačidlá, píše poznámky do overlayu | **NEROBÍME** | OpenAI Help Center / Zeniteq. Nemáme overlay vrstvu nad plochou; Pilot len koná, nevysvetľuje kreslením. |
| 10 | Začne konať ešte počas toho, ako používateľ hovorí | **NEROBÍME** | Dôsledok streamovania (Zeniteq). U nás sa úloha zadá celá a až potom beží slučka. |
| 11 | „Zmysel pre čas" — vidí, ako dlho sa niečo načítava | **ČIASTOČNE** | Akcia `wait` + nová snímka po každom kroku; bez kontinuálneho videa nevie rozlíšiť všetko (napr. krátke bliknutie na obrazovke medzi snímkami minie). |
| 12 | Pinch-to-zoom | **NEROBÍME** | Nepodporuje ani Skydive (VentureBeat cez Zeniteq). |

## Pokyny a interakcia

| # | Schopnosť Skydive | U nás | Zdroj / poznámka |
|---|---|---|---|
| 13 | Hlasové pokyny (reč ide do modelu ako audio stream, bez prepisu) | **ČIASTOČNE** | U nás mikrofón cez Web Speech API prehliadača — prepis na text a ten sa pošle ako úloha. Nie kontinuálne počúvanie počas úlohy. (OpenAI cez Zeniteq.) |
| 14 | Písané pokyny | **ROBÍME** | Textové pole úlohy. |
| 15 | Zmena pokynu počas úlohy (hlasom alebo klávesnicou, prepínanie v rámci relácie) | **ROBÍME** | Od 1.3.0 pole „Zmeniť úlohu" počas behu: nový pokyn sa použije od ďalšieho kroku, model vidí históriu krokov aj nové zadanie (endpoint `/api/pilot/instruct`). Úlohu možno aj kedykoľvek stopnúť a zadať novú; model sa navyše môže sám opýtať (akcia `ask_user`). (Zeniteq, iForAI.) |
| 16 | Pracuje v aplikáciách a účtoch, kde je používateľ prihlásený | **ROBÍME** | Pilot ovláda skutočnú plochu používateľa, rovnaký princíp. (VGV Studio, SiliconANGLE.) |

## Bezpečnosť a kontrola

| # | Schopnosť Skydive | U nás | Zdroj / poznámka |
|---|---|---|---|
| 17 | Veľké tlačidlo STOP — okamžité ukončenie úlohy | **ROBÍME** | STOP v UI + navyše kláves Escape a failsafe (myš do ľavého horného rohu obrazovky). |
| 18 | Stop cez dvojitý Escape (2× do 1 sekundy) | **ČIASTOČNE** | OpenAI Help Center (cez iForAI, Zeniteq). U nás stačí jeden Escape (polling cez `GetAsyncKeyState` počas slučky) — jednoduchšie, nie identické. |
| 19 | Pohyb myši / písanie používateľa úlohu pozastaví (vstup používateľa má prednosť) | **ROBÍME** | Detekcia: poloha myši sa líši od poslednej Pilotom nastavenej → pauza; pokračovanie tlačidlom v UI. Help Center zároveň varuje, že u Skydive „niektoré akcie môžu pokračovať" — u nás sa po pauze nevykoná nič, kým používateľ nepotvrdí pokračovanie. |
| 20 | Pred citlivými akciami (odoslanie správy, trvalé zmazanie súboru) pauza a žiadosť o potvrdenie | **ROBÍME** | OpenAI Help Center (cez SmashingApps, SiliconANGLE). U nás: model môže akciu označiť `sensitive: true` a navyše beží heuristika na kľúčové slová (odoslať/send, zmazať/delete, zaplatiť/pay, objednať, publikovať…) v texte a zdôvodnení akcie. Používateľ volí Potvrdiť / Preskočiť. Vypínateľné v UI (odporúčané nechať zapnuté). |
| 21 | Dvojstupňový bezpečnostný monitoring v reálnom čase (rýchle „probes" + druhý reasoning stupeň, akcia čaká na kontrolu) | **NEROBÍME** | GPT-6.1 Terra system card (cez Zeniteq). Máme len heuristiku z bodu 20 — slabšie; kompenzuje to povinné sledovanie behu a STOP. |
| 22 | Snímky/video a audio sa neukladajú; pri bezpečnostnom flagu sa môže uložiť prepis, textový súhrn obrazovky a záznam akcií | **ČIASTOČNE** | OpenAI (cez Zeniteq, VGV Studio). U nás sa snímky na disk neukladajú vôbec a log krokov žije len v pamäti servera počas behu — ale snímky odchádzajú zvolenému AI providerovi používateľa (inak by model nevidel). To je vlastnosť zvoleného providera, nie nás. |
| 23 | Bezpečnostné zistenia z testov: po opravách sa škoda zopakovala v 6 z 24 pretestovaných nálezov ľudského red-teamu; prvostupňové sondy majú recall 82–95 % | — (informácia) | System card cez Zeniteq. Dôvod, prečo aj u nás ostávajú potvrdenia citlivých akcií a STOP ako tvrdé pravidlá, nie voliteľná kozmetika. |

## Rýchlosť a limity

| # | Fakt o Skydive | U nás | Zdroj / poznámka |
|---|---|---|---|
| 24 | Reakcia 17× rýchlejšie (Default) / 26× (Fastest) oproti starému computer-use; úlohy OSWorld 2.1 cca 2 min namiesto 11 min (čísla OpenAI, nezávisle neoverené, úspešnosť nezverejnená) | **NEROBÍME** (takú rýchlosť) | OpenAI (cez Zeniteq, SmashingApps, Geeky Gadgets). Naša slučka čaká na odpoveď API po každom kroku — rádovo sekundy na krok. |
| 25 | Režimy rýchlosti modelu Default / Fastest (Fastest len Pro 500, spaľuje kvótu cca 9× rýchlejšie) | **NEROBÍME** | Rýchlosť určuje provider/model, ktorého si používateľ vybral; žiadne vlastné režimy. (Zeniteq, Interlinkey.) |
| 26 | Nastavenie rýchlosti akcií Deliberate / Balanced / Fast | **ROBÍME** | Od 1.3.0 výber rýchlosti v rozhraní Pilota (Rozvážna 1,5 s / Vyvážená 0,5 s / Rýchla 0,1 s pauza medzi krokmi). (Zeniteq.) |
| 27 | Len jeden model (GPT-6.1 Terra), bez možnosti voľby | **ROBÍME inak** | U nás si providera/model vyberá používateľ v sekcii API (akýkoľvek vision model OpenAI-kompatibilný, Gemini alebo Claude). (VentureBeat cez Zeniteq.) |
| 28 | Dostupnosť: Pro 100/200/500 mimo EHP, UK a Švajčiarska; Business Premium globálne; Plus/Business Standard len sviatočný trial 1 h/týždeň do 2. 1. 2027 | **NEROBÍME** (žiadne také obmedzenie) | OpenAI Help Center (cez TechDayBook, BotsDoThat, Interlinkey). Pilot PC nie je viazaný na predplatné OpenAI — stačí vlastný API kľúč používateľa u ľubovoľného podporovaného providera. Používateľ zo Slovenska (EHP, plán Plus) by Skydive oficiálne ani nemohol mať. |
| 29 | Týždenné hodiny zo zdieľanej kvóty (cca 5/10/25 h podľa plánu; počúvanie sa počíta, aj keď sa nehovorí) | **NEROBÍME** | Žiadne kvóty z našej strany; jediné limity sú limity providera používateľa a max. počet krokov na úlohu (default 25, nastaviteľné). (OpenAI cez Zeniteq, SmashingApps.) |
| 30 | Platformy: macOS 26+, Windows 10 2004+/11; nie je v mobilných appkách ani na webe; žiadne verejné API; žiadny Linux | **ČIASTOČNE** | Pilot PC cieli na Windows (ctypes/Win32). Na Linuxe/macOS beží len plánovanie a Test režim (dry-run) — skutočné klikanie tam nie je implementované. (iForAI, Help Center cez Interlinkey.) |

## Súhrn

- Položiek: 30 (z toho 1 informatívna o red-teamingu).
- **ROBÍME: 12** · **ČIASTOČNE: 8** · **NEROBÍME: 8** (plus 1 „robíme inak" — voľba modelu). Stav po verzii 1.3.0.

Najdôležitejšie limity nášho Pilota oproti Skydive, povedané rovno:
1. **Žiadny živý video stream** — slučka screenshot/akcia je pomalšia a medzi
   snímkami je model „slepý".
2. **Žiadne kreslenie na obrazovku** (Guide režim) a žiadne priame
   prepínanie/spúšťanie aplikácií cez API OS — len klik a klávesy.
3. **Bezpečnostný monitoring je len heuristika** potvrdení, nie
   dvojstupňový systém ako u OpenAI.
4. **Reálne ovládanie len na Windowse**; inde dry-run.
5. Úspešnosť úloh závisí od zvoleného vision modelu používateľa — slabý
   model = slabý Pilot. Snímky obrazovky odchádzajú tomuto providerovi.

## Zdroje

- OpenAI — oznámenie „Meet Skydive" a Help Center „Using Skydive on Mac
  and Windows" / „Skydive holiday promo" (primárne zdroje, citované cez
  články nižšie)
- OpenAI — GPT-6.1 Terra System Card, Skydive appendix (cez Zeniteq)
- Zeniteq — „OpenAI Skydive: how ChatGPT's live computer control works"
  https://www.zeniteq.com/editorial/deep-dives/openai-skydive-how-chatgpt-s-live-computer-control-works-ecwl1j
- SmashingApps — „What Is ChatGPT Skydive? Who Can Use It and Who Cannot"
  https://www.smashingapps.com/what-is-chatgpt-skydive/
- Geeky Gadgets — „ChatGPT Skydive Tested: Live Desktop Control Examples"
  https://www.geeky-gadgets.com/chatgpt-skydive-desktop-automation/
- iForAI — „OpenAI Skydive Explained: Real-Time Desktop Control, Quotas
  and Limits" https://iforai.com/en/15234/
- SiliconANGLE — „Understanding OpenAI's Skydive: It's a copilot seat,
  not an autopilot"
  https://siliconangle.com/2026/12/28/understanding-openais-skydive-its-a-co-pilot-seat-not-an-autopilot/
- TechDayBook — „ChatGPT Skydive: what it is and how to try it free on
  Plus" https://techdaybook.com/articles/chatgpt-skydive/
- Interlinkey — „ChatGPT Skydive Limits (2026)"
  https://ai.interlinkey.com/blog/chatgpt-skydive-limits/
- BotsDoThat — „How to use ChatGPT Skydive on Mac and Windows"
  https://botsdothat.com/how-to-use-chatgpt-skydive/
- The Threshold — „ChatGPT Skydive: who gets it, usage limits, how to
  use it" https://thethreshold.media/blog/chatgpt-skydive-mac-who-gets-it-usage-limits-2026
- VGV Studio — „Skydive Watches Your Whole Mac. Clear the Desk First."
  https://www.vgvstudio.com/2026/12/openai-skydive-screen-privacy.html
- Lexology — „OpenAI Introduces Skydive…"
  https://www.lexology.com/library/detail.aspx?g=73551bb3-fa4a-4dc8-9b90-75420595038b
