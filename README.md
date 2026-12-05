# Napredni-SWE — AgenticWorkflow
__Repozitorijum namenjen za čuvanje materijala i dokumentacije potrebne za razvoj i razumevanje aplikacije zasnovane na više inteligentnih agenata__

## Tutorijal: Razvoj aplikacije sa više agenata koja samostalno rešava programerske zadatke — iz terminala i direktno sa GitHub-a

> 📸 **[SCREENSHOT — naslovna slika]** Kolaž: issue na GitHub-u sa `/agent ...` → PR koji je agent otvorio.
> Fajl: `docs/screenshots/00-hero.png`
<!-- Zameni blok iznad sa: ![AgenticWorkflow](docs/screenshots/00-hero.png) -->

---

## Sadržaj

1. [O samom README.md fajlu](#1-o-samom-readmemd-fajlu)
2. [Šta je sistem sa više agenata?](#2-šta-je-sistem-sa-više-agenata)
3. [Problemi koje sistem rešava](#3-problemi-koje-sistem-rešava)
4. [Koraci za kreiranje i pokretanje sistema sa više agenata](#4-koraci-za-kreiranje-i-pokretanje-sistema-sa-više-agenata)
5. [Pregled projekta](#5-pregled-projekta)
6. [Glavne mogućnosti](#6-glavne-mogućnosti)
7. [Struktura projekta](#7-struktura-projekta)
8. [Arhitektura sistema](#8-arhitektura-sistema)
9. [Komponente](#9-komponente)
10. [Pokretanje sistema](#10-pokretanje-sistema)
11. [Režim 1 — CLI (terminal)](#11-režim-1--cli-terminal)
12. [Režim 2 — GitHub servis (issue → odgovor ili Pull Request)](#12-režim-2--github-servis-issue--odgovor-ili-pull-request)
13. [Bezbednost](#13-bezbednost)
14. [Logovanje](#14-logovanje)
15. [Rešavanje problema](#15-rešavanje-problema)
16. [Napomene i ograničenja](#16-napomene-i-ograničenja)
17. [Slični proizvodi](#17-slični-proizvodi)
18. [Spisak screenshot-ova za demonstraciju](#18-spisak-screenshot-ova-za-demonstraciju)

---

## **1. O samom README.md fajlu**

Ovaj fajl služi kao uvod i vodič kroz projekat koji implementira sistem zasnovan na više agenata. Glavni cilj je da se:
- Ukaže na prednosti korišćenja više specijalizovanih agenata unutar jedne aplikacije.
- Prikaže kako sistem samostalno prepoznaje različite tipove zahteva (ćaskanje, pitanje o kodu, prijava buga, nova funkcionalnost) i za svaki bira odgovarajući način rada.
- Objasni osnovna arhitektura i način rada sistema — od zahteva u terminalu ili na GitHub-u do odgovora, popravke ili Pull Request-a.

Ovaj tutorijal će vas postepeno uvesti u koncepte dizajna sistema, komunikacije između agenata i organizacije logike potrebne za izgradnju fleksibilne i proširive aplikacije.

## **2. Šta je sistem sa više agenata?**

Sistem sa više agenata predstavlja softversku arhitekturu u kojoj više specijalizovanih komponenti (agenata) sarađuje kako bi obradilo korisnički zahtev i generisalo što kvalitetniji odgovor. Svaki agent ima jasno definisanu ulogu i odgovornost, što omogućava efikasniju obradu složenih zadataka u poređenju sa jednim centralizovanim sistemom.

Ovakav pristup omogućava podelu posla na manje celine, gde svaki agent rešava određeni problem — na primer, jedan agent procenjuje šta korisnik zapravo traži, drugi ćaska sa korisnikom, a treći piše, pokreće i testira kod.

### **Istorija i koncept**

Ideja sistema sa više agenata potiče iz oblasti distribuiranih sistema i veštačke inteligencije. Kroz razvoj softverskog inženjerstva, pojavila se potreba za sistemima koji mogu paralelno da obrađuju zadatke, budu fleksibilni i lako proširivi.

Sa pojavom velikih jezičkih modela (LLM) koji umeju da pozivaju alate (*tool calling*), agenti više ne samo da odgovaraju tekstom — oni mogu da čitaju i pišu fajlove, pokreću programe, čitaju rezultate i na osnovu njih odlučuju o sledećem koraku.

Ovaj pristup je postao posebno značajan jer omogućava:
- bolju organizaciju kompleksnih sistema
- lakše održavanje i nadogradnju
- efikasnije rešavanje specifičnih problema kroz specijalizaciju

### **Kako funkcioniše?**
___

Sistem funkcioniše tako što korisnički zahtev prolazi kroz više agenata. Svaki agent obrađuje deo zadatka i prosleđuje rezultat dalje.

U ovom projektu:
1. **Classifier** prima zahtev i samostalno procenjuje *šta* korisnik traži (ćaskanje, pitanje, bug, feature).
2. **Router** (ili GitHub servis) na osnovu procene bira agenta i uputstva za rad.
3. **Conversational agent** odgovara na ćaskanje, a **Coding agent** čita kod, menja ga, pokreće testove i na kraju podnosi izveštaj.
4. Rezultat se vraća korisniku — u terminalu, kao komentar na GitHub-u ili kao Pull Request.

Ovakva arhitektura omogućava fleksibilnost i lako dodavanje novih funkcionalnosti bez potrebe za izmenom celog sistema.

### **Ključne prednosti sistema sa više agenata**
- **Modularnost**: Sistem je podeljen na manje, nezavisne komponente koje je lako razvijati i održavati.
- **Fleksibilnost**: Moguće je dodavati nove agente ili menjati postojeće bez velikih promena u ostatku sistema.
- **Specijalizacija**: Svaki agent je optimizovan za određeni tip zadatka, što poboljšava ukupne performanse.
- **Skalabilnost**: Sistem može da raste dodavanjem novih agenata ili praćenjem većeg broja repozitorijuma.
- **Bolja organizacija logike**: Kompleksni problemi se razbijaju na manje, lakše rešive celine.

## **3. Problemi koje sistem rešava**

- **Ponavljajući programerski zadaci**
Mali bugovi, jednostavne funkcionalnosti, testovi i objašnjenja koda oduzimaju vreme. Agent ih rešava samostalno, a programer samo pregleda rezultat.

- **Preopterećenje jednog sistema**
Jedan monolitni sistem teško može efikasno da obrađuje različite tipove zahteva. Podela na više agenata omogućava da svaki tip zahteva dobije odgovarajući tretman.

- **Pogrešno tumačenje zahteva**
Sistemi zasnovani na ključnim rečima ne razumeju prirodan jezik (naročito srpski). Ovde zahtev procenjuje LLM, koji razume *smisao*, a ne pojedinačne reči.

- **Izmene bez kontrole**
Agent nikada ne menja `main` granu direktno — sve izmene stižu kao Pull Request koji čovek pregleda i odobri.

- **Loša organizacija koda**
Veliki sistemi često postaju neuredni i teški za održavanje. Modularni pristup kroz agente donosi jasnu strukturu i odgovornosti.

- **Održavanje i debagovanje**
Lakše je identifikovati problem kada je sistem podeljen na manje, izolovane komponente, a svaka odluka je zabeležena u logu.

## **4. Koraci za kreiranje i pokretanje sistema sa više agenata**

Za razliku od kompleksnih sistema, ovde je fokus na dobroj organizaciji i jasnoj podeli odgovornosti između agenata.

1. **Definišite cilj sistema** – šta treba da radi i koje probleme rešava.
2. **Podelite sistem na agente** – svaki agent ima svoju ulogu (procena zahteva, razgovor, rad nad kodom).
3. **Definišite komunikaciju** – kako agenti razmenjuju podatke i redosled izvršavanja.
4. **Dajte agentima alate** – čitanje/pisanje fajlova, pokretanje komandi, završni izveštaj.
5. **Povežite agente sa okruženjem** – terminal (CLI) i GitHub (issue → PR).
6. **Testirajte, logujte i unapređujte** – proverite rad i pratite odluke agenata kroz log.

---

## **5. Pregled projekta**

**AgenticWorkflow** je multi-agentni sistem koji samostalno izvršava programerske zadatke na zadatom projektu. Pokreće ga model **Kimi** (`kimi-for-coding`) preko biblioteke **LiteLLM**.

Sistem radi u **dva režima**:

| Režim | Kako zadaješ zadatak | Gde agent radi | Šta dobijaš |
|---|---|---|---|
| **CLI** | kucaš u terminalu | direktno u folderu tvog projekta | odgovor i izveštaj u terminalu |
| **GitHub servis** | napišeš `/agent ...` u issue-u ili komentaru | u privremenom klonu repozitorijuma | komentar sa odgovorom **ili** Pull Request |

U oba režima sistem automatski:

1. **Proceni vrstu zahteva** — ćaskanje, pitanje o projektu, bug ili nova funkcionalnost (bez ključnih reči).
2. **Izabere agenta i uputstva** za tu vrstu zahteva.
3. **Analizira projekat** i izvršava potrebne operacije (čitanje/pisanje fajlova, pokretanje programa i testova).
4. **Proveri svoj rad** — pokrene kod i testove i pročita rezultat.
5. **Vrati detaljan izveštaj** — šta je urađeno, koji fajlovi su menjani, koje komande su pokrenute.

> 📸 **[SCREENSHOT — pregled oba režima]** Levo terminal sa CLI sesijom, desno GitHub PR koji je agent otvorio.
> Fajl: `docs/screenshots/01-pregled.png`
<!-- Zameni blok iznad sa: ![Pregled](docs/screenshots/01-pregled.png) -->

---

## **6. Glavne mogućnosti**

| Mogućnost | Opis |
|---|---|
| 🧠 **Autonomna procena zahteva** | `TaskClassifier` (Kimi) sam odlučuje da li je zahtev ćaskanje, pitanje, bug ili feature — na srpskom, engleskom ili bilo kom jeziku. |
| 💬 **Ćaskanje** | Prijateljski odgovori na srpskom, bez diranja koda. |
| ❓ **Pitanja o kodu** | Agent pročita (i po potrebi pokrene) kod i odgovori — **bez ikakvih izmena**. |
| 🐛 **Popravka bugova** | Reprodukuje grešku → nađe uzrok → minimalna popravka → regresioni test → ponovno testiranje. |
| ✨ **Nove funkcionalnosti** | Implementira u stilu postojećeg projekta, dodaje testove i pokreće ih. |
| 🐙 **GitHub integracija** | `/agent ...` u issue-u ili komentaru → komentar sa odgovorom ili Pull Request. |
| 🌿 **Standardne grane i commit-ovi** | `fix/issue-N-...` + `fix: ...`, `feature/issue-N-...` + `feat: ...` (Conventional Commits). |
| 🔁 **Izmene u postojećem PR-u** | `/agent ...` u komentaru na PR-u dodaje commit u isti PR. |
| 📦 **Svi repoi odjednom** | `AGENT_REPOS="vlasnik/*"` — servis sam pronalazi sve repoe i nove uključuje automatski. |
| 🐍 **Izolovan Python (venv)** | Sve komande rade u virtuelnom okruženju — `pip install` nikad ne ide u sistemski Python. |
| 🧪 **Testiranje aplikacije** | Agent pokreće programe, šalje im ulaz (`stdin`), čita `stdout`/`stderr`/kod izlaska, uz timeout. |
| 📝 **Logovanje** | Svaka procena i akcija se beleži u konzolu i u `logs/agentic_workflow.log`. |
| 🔒 **Zaštite** | Samo dozvoljeni korisnici, nikad direktno na `main`, token se ne upisuje nigde, jedan servis u isto vreme. |

---

## **7. Struktura projekta**

```
AgenticWorkflow/
├── agentic_workflow/            # Python paket sa celim sistemom
│   ├── __main__.py              # python -m agentic_workflow  → interaktivni CLI
│   ├── cli.py                   # CLI petlja (unos → router → agent)
│   ├── config.py                # učitava .env (Kimi, GitHub, podešavanja servisa, logovanje)
│   ├── logging_config.py        # logovanje u konzolu i logs/agentic_workflow.log
│   ├── utils.py                 # pomoćne funkcije (project root, struktura foldera)
│   ├── agents/
│   │   ├── base.py              # BaseAgent: pozivi Kimi modela preko LiteLLM, streaming
│   │   ├── classifier.py        # TaskClassifier: ćaskanje / pitanje / bug / feature
│   │   ├── router.py            # AgentRouter: šalje zahtev agentu prema proceni classifier-a
│   │   ├── coding.py            # CodingAgent: petlja sa alatima
│   │   ├── conversational.py    # ConversationalAgent: ćaskanje
│   │   ├── prompts.py           # system prompt + uputstva za pitanje / bug / feature
│   │   ├── schemas.py           # Pydantic modeli za streaming odgovore
│   │   └── task_completion.py   # izveštaj o završenom zadatku
│   ├── tools/
│   │   ├── definitions.py       # JSON šeme alata koje dobija LLM
│   │   └── project_tools.py     # izvršavanje alata (fajlovi, komande, venv, timeout)
│   └── github/
│       ├── __main__.py          # python -m agentic_workflow.github  → GitHub servis
│       ├── service.py           # polling issue-a/komentara → classifier → agent → komentar/PR
│       ├── client.py            # GitHub REST API (issue-i, komentari, reakcije, PR, labeli)
│       └── git_ops.py           # clone, grana, commit, push
├── docs/screenshots/            # slike za ovaj README
├── state/                       # stanje GitHub servisa i zaključavanje (ne ide u git)
├── logs/                        # agentic_workflow.log (ne ide u git)
├── .env                         # ključevi i podešavanja (ne ide u git)
├── .example.env                 # primer .env fajla
└── requirements.txt             # litellm, python-dotenv, requests
```

---

## **8. Arhitektura sistema**

```
                         ┌────────────────────────────┐
   Režim 1: CLI          │  cli.py                    │
   (kucaš u terminalu) ─►│    └── AgentRouter         │──┐
                         └────────────────────────────┘  │
                                                         ▼
                                              ┌─────────────────────┐
                                              │   TaskClassifier    │  ← Kimi: šta korisnik traži?
                                              │ chat / question /   │
                                              │   bug / feature     │
                                              └─────────────────────┘
                                                         ▲
                         ┌────────────────────────────┐  │
   Režim 2: GitHub       │  github/service.py         │──┘
   (/agent u issue-u) ──►│  polling na 30s            │
                         └────────────────────────────┘

   Procena            Agent                   Rezultat (CLI)          Rezultat (GitHub)
   ─────────────────────────────────────────────────────────────────────────────────────
   💬 chat      →  ConversationalAgent   →  odgovor u terminalu   →  komentar ❤️
   ❓ question  →  CodingAgent (čita)    →  odgovor + izveštaj    →  komentar „❓ Odgovor“ 👍
   🐛 bug       →  CodingAgent (menja)   →  popravka + izveštaj   →  fix/… grana + PR 🐛 🚀
   ✨ feature   →  CodingAgent (menja)   →  kod + izveštaj        →  feature/… grana + PR ✨ 🚀

   CodingAgent
     ├── ProjectTools    read_file, write_file, exec_command (venv, stdin, timeout)
     ├── definitions.py  šeme alata za LLM
     └── TaskCompletion  završni izveštaj (complete_task)
```

---

## **9. Komponente**

### BaseAgent

**Fajl:** `agentic_workflow/agents/base.py`

Zajednička osnova svih agenata. Šalje poruke modelu preko **LiteLLM**-a. Kimi API je kompatibilan sa OpenAI API-jem, pa se model poziva kao `openai/kimi-for-coding` na adresi iz `.env` (`LLM_KIMI_API_URL`).

- Podržava **običan** režim (čeka ceo odgovor) i **streaming** (ispisuje tekst dok stiže i sklapa pozive alata iz delova).
- Kimi je *reasoning* model — njegovo razmišljanje (`reasoning_content`) se vraća nazad uz svaku poruku sa pozivom alata, jer ga API inače odbija.

---

### TaskClassifier

**Fajl:** `agentic_workflow/agents/classifier.py`

Mali, poseban poziv modelu koji se izvršava **pre** glavnog agenta. Jedini posao mu je da proceni vrstu zahteva. Ne čita kod, ne koristi alate i ništa ne menja.

| Vrsta | Kada | Primeri |
|---|---|---|
| 💬 `chat` | pozdrav, zahvalnica, opšte pitanje koje ne zahteva kod projekta | „Zdravo!“, „hvala“, „šta je rekurzija?“ |
| ❓ `question` | informacija o **ovom** projektu — objašnjenje, review, savet | „šta radi divide?“, „da li je ovo bezbedno?“ |
| 🐛 `bug` | nešto postojeće ne radi ili radi pogrešno | „divide(5,0) ruši program“, „vraća 5 umesto 4“ |
| ✨ `feature` | nešto novo treba napraviti, dodati, refaktorisati | „napravi login“, „dodaj export u CSV“ |

**Kako odlučuje:**
1. **GitHub labeli imaju prednost** — `question`, `bug`, `enhancement`/`feature` odmah određuju vrstu (bez poziva modelu).
2. Inače pita **Kimi**, koji vraća JSON: `{"type": "bug", "reason": "..."}`.
3. Ako odgovor nije jasan ili poziv ne uspe → **`question`** (jedina vrsta koja ništa ne menja u repou).

Svaka odluka se loguje (vidi [Logovanje](#14-logovanje)).

---

### AgentRouter

**Fajl:** `agentic_workflow/agents/router.py`

Koristi se u CLI režimu. **Ne koristi ključne reči** — svaki unos prvo proceni `TaskClassifier`, a router ga prosledi:

| Procena | Agent | Uputstva |
|---|---|---|
| 💬 ćaskanje | `ConversationalAgent` | slobodan odgovor |
| ❓ pitanje o projektu | `CodingAgent` | čita i pokreće kod, ne menja fajlove, odgovor u rezimeu |
| 🐛 bug | `CodingAgent` | reprodukuj → uzrok → minimalna popravka → regresioni test |
| ✨ feature | `CodingAgent` | implementiraj i testiraj |

---

### CodingAgent

**Fajl:** `agentic_workflow/agents/coding.py`

Centralna komponenta sistema. Nasleđuje `BaseAgent` i odgovorna je za:

- inicijalizaciju konteksta (system prompt + struktura projekta + zadatak)
- komunikaciju sa modelom u petlji
- izvršavanje poziva alata koje model vrati
- detektovanje završetka zadatka

**Ključni parametri:**

| Parametar | Tip | Opis |
|---|---|---|
| `project_root` | `str` | Putanja do korena projekta |
| `model` | `str` | Model iz `.env` (`LLM_MODEL`, podrazumevano `kimi-for-coding`) |
| `interactive` | `bool` | `True` (CLI) = pita `y/n` pre svake komande; `False` (GitHub) = ne pita |
| `allowed_commands` | `List[str]` | Opcioni spisak dozvoljenih komandi (prazno = sve dozvoljeno) |
| `venv_dir` | `str` | Virtuelno okruženje za komande (podrazumevano `.venv` projekta) |

**Tok rada agenta:**

1. Inicijalizuje poruke sa system promptom, strukturom projekta i zadatkom
2. U petlji poziva model (maksimalno **20 iteracija**)
3. Ako model vrati pozive alata, izvršava ih i vraća rezultate modelu
4. Ako alat pukne (fajl ne postoji, loši argumenti), greška se **vraća modelu** da pokuša drugačije — ceo rad se ne ruši
5. Kada model pozove `complete_task`, petlja se završava i vraća se izveštaj
6. Ako model ne pozove nijedan alat, agent ga podseti da mora da pozove `complete_task`

---

### ConversationalAgent

**Fajl:** `agentic_workflow/agents/conversational.py`

Lagan agent namenjen za slobodan razgovor. Nasleđuje `BaseAgent` i ne koristi alate.

- Ne izvršava nikakve operacije nad projektom
- Nema petlju ni pozive alata — radi u jednom pozivu ka modelu
- Komunicira na **srpskom jeziku** i može koristiti emoji-je

**Primer interakcije:**

```
Ti: Zdravo, kako si?

Agent: Zdravo! 😊 Hvala na pitanju, dobro sam! Kako si ti?
       Ima li nešto u čemu mogu da ti pomognem danas?
```

---

### TaskCompletion

**Fajl:** `agentic_workflow/agents/task_completion.py`

Klasa koja čuva i formatira izveštaj o završenom zadatku. Popunjava se kada model pozove alat `complete_task`.

| Atribut | Tip | Opis |
|---|---|---|
| `summary` | `str` | Detaljan opis izvršenih akcija (kod pitanja: ceo odgovor) |
| `files_modified` | `List[str]` | Lista kreiranih ili izmenjenih fajlova |
| `commands_executed` | `List[str]` | Lista izvršenih komandi |
| `success` | `bool` | Da li je zadatak uspešno završen |
| `next_steps` | `Optional[str]` | Opcioni predlozi za sledeće korake |

**Primer formatiranog izlaza:**

```
============================================================
TASK FINISHED
============================================================

📋 SUMMARY:
Created calculator.py with add, subtract, multiply and divide (divide raises
ValueError for division by zero) and test_calculator.py with 22 pytest tests.
All 22 tests PASSED.

📁 MODIFIED/CREATED FILES:
  • calculator.py
  • test_calculator.py

⚙️  EXECUTED COMMANDS:
  • pip install pytest
  • python -m pytest test_calculator.py -v

💡 NEXT STEPS:
A requirements.txt could be added later to pin the pytest dependency.

============================================================
```

---

### Alati (Tools)

**Fajl:** `agentic_workflow/tools/definitions.py` (izvršavanje: `agentic_workflow/tools/project_tools.py`)

Model ne menja fajlove sam — on kaže „pozovi alat X sa ovim argumentima“, a Python kod to izvrši i vrati mu rezultat (*tool calling*).

#### `read_file`
Čita sadržaj fajla. Dozvoljeno samo unutar `project_root`, nikad u `.git` folderu.

```json
{ "path": "src/config.py" }
```

#### `write_file`
Kreira ili prepisuje fajl (i potrebne foldere) unutar `project_root`, nikad u `.git` folderu.

```json
{ "path": "src/main.py", "content": "print('Zdravo, svete!')" }
```

#### `exec_command`
Pokreće komandu u folderu projekta i vraća `stdout`, `stderr` i `returncode`. Služi da agent **pokrene i testira** ono što napravi.

```json
{ "command": "python add.py", "input": "2\n5\n", "timeout": 30 }
```

| Argument | Opis |
|---|---|
| `command` | komanda (`python app.py`, `pytest`, `npm test`, `dir`, ...) |
| `input` | opciono — tekst koji se šalje programu na `stdin` (npr. odgovori na `input()`) |
| `timeout` | opciono — sekunde do prekida (podrazumevano 300, najviše 1800) |

- Sve komande rade u **virtuelnom okruženju projekta** — `python`, `pip` i `pytest` automatski pokazuju na venv, pa `pip install` nikad ne ide u sistemski Python. U CLI režimu to je `.venv` projekta (pravi se pri prvoj komandi ako ne postoji), a u GitHub režimu poseban venv za svaki zadatak koji se briše na kraju.
- Kada istekne timeout, gasi se **ceo stablo procesa** (i programi koje je komanda pokrenula), pa beskonačna petlja ili pokrenut server ne mogu da zaglave agenta.
- Izlaz se skraćuje na poslednjih 20.000 znakova da ne pretrpa model.

> ⚠️ **Napomena:** Za pisanje sadržaja u fajl agent uvek koristi `write_file`, a ne `exec_command`.

#### `complete_task`
Poziva se kada je zadatak **u potpunosti završen**. Bez ovog poziva agent ne završava rad.

```json
{
  "summary": "Opis svega što je urađeno...",
  "files_modified": ["calc.py", "test_calc.py"],
  "commands_executed": ["python -m pytest test_calc.py -v"],
  "success": true,
  "next_steps": "Dodati validaciju ulaza."
}
```

---

### System Prompt i uputstva po vrsti zadatka

**Fajl:** `agentic_workflow/agents/prompts.py`

**Osnovna pravila** (važe uvek):
- ne pretpostavljaj postojanje fajlova koji nisu u strukturi projekta; sve putanje su relativne u odnosu na `project_root`
- **pokreni i testiraj** ono što napraviš i proveri rezultat pre završetka
- privremene pomoćne skripte stavljaj u `.agent_tmp/` i obriši ih na kraju
- za kod u više linija napravi skriptu (`python -c` sa više linija ne radi u Windows `cmd`-u)

**Pravila opreznosti** (agent radi na pravom računaru):
- **nikad ne briši i ne prepisuj ništa što zadatak ne traži**; bez širokih komandi za brisanje (`rm -rf`, `del /s`, `rmdir /s`, `git clean`, ...)
- ne diraj `.git` i ne pokreći git komande koje menjaju istoriju ili fajlove
- ne radi van foldera projekta, ne čitaj tajne (`.env`, tokeni, ključevi)
- ne instaliraj ništa u sistemski Python i ne menjaj sistemska podešavanja

**Uputstva po vrsti zadatka** (`get_task_instructions`):

| Vrsta | Uputstvo agentu |
|---|---|
| ❓ pitanje | ne menjaj fajlove; pročitaj i po potrebi pokreni kod; ceo odgovor (na jeziku pitanja, u Markdown-u) stavi u `summary` |
| 🐛 bug | 1) reprodukuj, 2) nađi uzrok, 3) minimalna popravka, 4) regresioni test, 5) ponovo pokreni testove |
| ✨ feature | implementiraj u stilu projekta, dodaj testove, pokreni ih i popravi greške |

---

### GitHub servis

**Fajlovi:** `agentic_workflow/github/service.py`, `client.py`, `git_ops.py`

| Fajl | Odgovornost |
|---|---|
| `service.py` | glavna petlja: pronalazi zadatke, poziva classifier, vodi tok za svaku vrstu, piše komentare i otvara PR |
| `client.py` | GitHub REST API: issue-i, komentari, reakcije, PR-ovi, labeli, spisak repoa; automatski ponavlja zahteve za čitanje kad GitHub prekine konekciju i prati limit zahteva |
| `git_ops.py` | clone u temp folder, grana, commit, push; token ide **samo kroz HTTP header** i nikad se ne upisuje u `.git/config` ni u log |

Detaljan opis rada je u [Režim 2 — GitHub servis](#12-režim-2--github-servis-issue--odgovor-ili-pull-request).

---

## **10. Pokretanje sistema**

### Preduslovi

#### Python

Projekat zahteva **Python 3.12+**.

```bash
python --version
# ili
python3 --version
```

Ako Python nije instaliran:
- **Windows** — preuzmi sa [python.org/downloads](https://www.python.org/downloads/) i tokom instalacije obavezno čekiraj **"Add Python to PATH"**
- **Linux (Debian/Ubuntu)** — `sudo apt update && sudo apt install python3 python3-pip python3-venv`
- **Linux (Fedora/RHEL)** — `sudo dnf install python3 python3-pip`
- **macOS** — `brew install python3` (zahteva [Homebrew](https://brew.sh/))

---

#### Git

Potreban za kloniranje projekta i za GitHub servis (agent klonira repoe i push-uje grane).

```bash
git --version
```

Ako Git nije instaliran:
- **Windows** — preuzmi sa [git-scm.com](https://git-scm.com/downloads)
- **Linux** — `sudo apt install git` / `sudo dnf install git`
- **macOS** — `brew install git`

---

#### Kimi API ključ

Projekat koristi model **Kimi** preko OpenAI-kompatibilnog API-ja (`https://api.kimi.com/coding/v1/`).

1. Napravi nalog / pretplatu na Kimi platformi i generiši API ključ
2. Ključ upiši u `.env` kao `LLM_KIMI_API_KEY`
3. Model biraš sa `LLM_MODEL` (npr. `kimi-for-coding`, `k3`, `k3.1-pro`, `kimi-for-coding-highspeed`)

> ⚠️ Upotreba API-ja se naplaćuje / troši kvotu pretplate. Proveri uslove svog plana — neki planovi su ograničeni na određene alate.

---

#### GitHub token (samo za GitHub servis)

Servis koristi **fine-grained personal access token** tvog naloga — poseban bot nalog nije potreban.

1. Otvori **[github.com/settings/personal-access-tokens](https://github.com/settings/personal-access-tokens)** → **Generate new token**
2. **Token name:** npr. `coding-agent`, **Expiration:** npr. 90 dana, **Resource owner:** tvoj nalog
3. **Repository access:** **All repositories** (preporuka, da novi repoi rade automatski) ili *Only select repositories*
4. **Repository permissions:**

   | Permission | Nivo |
   |---|---|
   | **Contents** | Read and write |
   | **Issues** | Read and write |
   | **Pull requests** | Read and write |
   | Metadata | Read-only (automatski) |

5. **Generate token** → odmah kopiraj (prikazuje se samo jednom) i upiši u `.env` kao `GITHUB_TOKEN`

> 📸 **[SCREENSHOT — permisije tokena]** Stranica fine-grained tokena sa Contents / Issues / Pull requests = Read and write.
> Fajl: `docs/screenshots/10-github-token.png`
<!-- Zameni blok iznad sa: ![GitHub token](docs/screenshots/10-github-token.png) -->

---

### Instalacija projekta

**Linux / macOS:**
```bash
git clone <repo-url>
cd AgenticWorkflow
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .example.env .env   # pa upiši svoje ključeve u .env
```

**Windows (PowerShell):**
```powershell
git clone <repo-url>
cd AgenticWorkflow
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .example.env .env   # pa upiši svoje ključeve u .env
```

> ⚠️ Na Windowsu, ako dobijete grešku `execution of scripts is disabled`, pokrenite sledeće u PowerShell-u:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

---

### Podešavanje (`.env`)

| Promenljiva | Primer | Opis |
|---|---|---|
| `LLM_KIMI_API_URL` | `https://api.kimi.com/coding/v1/` | adresa Kimi API-ja |
| `LLM_KIMI_API_KEY` | `sk-kimi-...` | Kimi API ključ |
| `LLM_MODEL` | `kimi-for-coding` | model koji koriste svi agenti |
| `GITHUB_TOKEN` | `github_pat_...` | fine-grained token (samo za GitHub servis) |
| `AGENT_REPOS` | `hottered123/*` | `vlasnik/*` = svi repoi tog vlasnika, ili lista `vlasnik/a,vlasnik/b` |
| `AGENT_REPO_REFRESH_SECONDS` | `600` | koliko često se traže novi repoi kod `vlasnik/*` |
| `AGENT_TRIGGER` | `/agent` | okidač u issue-u ili komentaru |
| `AGENT_LABEL` | `agent` | label koji takođe okida agenta |
| `AGENT_ALLOWED_USERS` | `hottered123` | ko sme da pokrene agenta (podrazumevano: vlasnik tokena) |
| `AGENT_POLL_SECONDS` | `30` | koliko često se proverava GitHub |
| `AGENT_ALLOWED_COMMANDS` | *(prazno)* | opciono: dozvoljene komande; prazno = sve komande dozvoljene |
| `LOG_LEVEL` | `INFO` | nivo logovanja u konzoli (`DEBUG` za više detalja) |

> 🔐 `.env` je u `.gitignore` i **nikad ne ide na GitHub**. Ključeve nikad ne lepi u chat, issue ili commit.

---

### Verifikacija instalacije

```bash
python -m agentic_workflow
```

Očekivan ispis:
```
Enter project root:
```

Ako se pojavi greška vezana za pakete, proveri da li je venv aktivan — u terminalu treba da se vidi `(venv)` ispred prompta.

---

## **11. Režim 1 — CLI (terminal)**

### Pokretanje

```powershell
cd E:\Python\AgenticWorkflow
venv\Scripts\python.exe -m agentic_workflow
```

Sistem traži putanju do projekta na kome agent radi:

```
Enter project root: E:\Python\moj-projekat
Multi-Agent System running!
Press 'exit' or 'quit' to leave the session.

Ti:
```

Ako putanja ne postoji ili nije folder, sistem traži ponovni unos. Pre svake komande agent pita za dozvolu: `Are you sure you want to run ...? (y/n)`.

> 📸 **[SCREENSHOT — pokretanje CLI-ja]** Terminal posle pokretanja i unosa putanje.
> Fajl: `docs/screenshots/11-cli-start.png`
<!-- Zameni blok iznad sa: ![CLI start](docs/screenshots/11-cli-start.png) -->

### Tok sistema (CLI)

```
cli.py
  └── AgentRouter.route(user_input)
        ├── TaskClassifier.classify(user_input)   ← Kimi procenjuje vrstu zahteva (log: "Task type: ...")
        │     ├── chat                      → ConversationalAgent.run()
        │     └── question / bug / feature  → CodingAgent.run(zadatak + uputstva za tu vrstu)
        │
        └── CodingAgent.run(task)
              ├── _initialize_messages()   ← system prompt + struktura projekta
              ├── petlja (max 20 iteracija)
              │     ├── read_file
              │     ├── write_file
              │     ├── exec_command        ← y/n potvrda, venv, stdin, timeout
              │     └── complete_task       ← završava petlju
              └── vraća TaskCompletion (izveštaj)
```

---

### Use Case 1 — 💬 Ćaskanje

**Trigger:** classifier proceni da je unos pozdrav, zahvalnica ili opšte pitanje koje ne zahteva kod projekta.

```
Ti: Zdravo, kako si?
[13:40:47] Task type: chat (by model: Pozdrav je small talk, ne zahteva rad na kodu.) | source=cli | request='Zdravo, kako si?'
[💬 ćaskanje]

Agent: Zdravo! 😊 Hvala na pitanju, dobro sam! Kako si ti?
```

**Šta se dešava ispod haube:**
1. `TaskClassifier.classify()` proceni unos kao `chat`
2. `AgentRouter` ga šalje `ConversationalAgent`-u
3. Model odgovara slobodnim tekstom, bez alata

> 📸 **[SCREENSHOT — CLI ćaskanje]** Fajl: `docs/screenshots/12-cli-chat.png`
<!-- Zameni blok iznad sa: ![CLI ćaskanje](docs/screenshots/12-cli-chat.png) -->

---

### Use Case 2 — ✨ Nova funkcionalnost

**Trigger:** classifier proceni da treba nešto napraviti ili dodati — **bez ključnih reči**, na bilo kom jeziku.

```
Ti: Napiši mi skriptu pozdrav.py koja pita za ime i ispiše 'Zdravo, <ime>!'
[✨ feature]

  [exec] python -m unittest test_pozdrav -v
  [exec] python pozdrav.py

============================================================
TASK FINISHED
============================================================
📋 SUMMARY:
Created pozdrav.py (testable function napravi_pozdrav + main() with input())
and test_pozdrav.py with unit tests. All tests pass; the script was also run
end-to-end with real input.
...
```

**Šta se dešava ispod haube:**
1. `TaskClassifier` → `feature`; `CodingAgent` dobija zadatak + uputstva za feature
2. Agent piše fajlove (`write_file`), pravi testove i pokreće ih (`exec_command`)
3. Na kraju poziva `complete_task` i vraća izveštaj

> 📸 **[SCREENSHOT — CLI feature]** Fajl: `docs/screenshots/13-cli-feature.png`
<!-- Zameni blok iznad sa: ![CLI feature](docs/screenshots/13-cli-feature.png) -->

---

### Use Case 3 — ❓ Pitanje o projektu

**Trigger:** classifier proceni da korisnik traži objašnjenje ili mišljenje o kodu projekta.

```
Ti: Šta tačno radi pozdrav.py i šta se desi ako ne unesem ime?
[❓ pitanje o projektu]

  [exec] python pozdrav.py        ← agent proverava ponašanje sa praznim unosom

📋 SUMMARY:
## Šta radi `pozdrav.py`
Skripta pita korisnika za ime i ispisuje pozdrav ... Ako ne uneseš ime,
ispisuje se `Zdravo, !` ...
```

Agent **ne menja nijedan fajl** — samo čita, po potrebi pokreće kod i odgovara.

> 📸 **[SCREENSHOT — CLI pitanje]** Fajl: `docs/screenshots/14-cli-question.png`
<!-- Zameni blok iznad sa: ![CLI pitanje](docs/screenshots/14-cli-question.png) -->

---

### Use Case 4 — 🐛 Popravka buga

**Trigger:** classifier proceni da nešto postojeće ne radi kako treba.

```
Ti: Kad ne unesem ime, pozdrav.py ispiše 'Zdravo, !' - treba da ispiše 'Zdravo, neznanče!'
[🐛 bug]

  [exec] python pozdrav.py                     ← 1. reprodukcija
  [exec] python -m unittest test_pozdrav -v
  [exec] python pozdrav.py                     ← 5. provera posle popravke
  [exec] python -m unittest test_pozdrav -v

📋 SUMMARY:
BUG: empty name printed 'Zdravo, !'.
ROOT CAUSE: napravi_pozdrav() interpolated the name with no fallback; the
existing test even asserted the buggy output.
FIX: return 'Zdravo, neznanče!' for empty/whitespace names; fixed the test
and added regression tests. All tests pass.
```

> 📸 **[SCREENSHOT — CLI bug]** Fajl: `docs/screenshots/15-cli-bug.png`
<!-- Zameni blok iznad sa: ![CLI bug](docs/screenshots/15-cli-bug.png) -->

---

### Izlaz iz sesije

```
Ti: exit

Goodbye... :(
```

Podržane komande za izlaz: `exit`, `quit`, `izlaz`.

---

## **12. Režim 2 — GitHub servis (issue → odgovor ili Pull Request)**

Servis radi na tvom računaru, prati tvoje GitHub repoe i reaguje kada napišeš `/agent ...` u issue-u ili komentaru. Za pitanja i ćaskanje odgovara **komentarom**, a za bugove i nove funkcionalnosti otvara **Pull Request**.

### Pokretanje

```powershell
cd E:\Python\AgenticWorkflow
venv\Scripts\python.exe -m agentic_workflow.github
```

Očekivan ispis:

```
[14:10:02] Logged in as hottered123. Repo config: hottered123/*
[14:10:02] Trigger: '/agent' in issue/comment or label 'agent'. Allowed users: hottered123
[14:10:02] Ignoring everything before 2026-12-05T10:40:45Z. Polling every 30s. Ctrl+C to stop.
[14:10:04] Watching hottered123/AgentWorkflow
[14:10:04] Watching hottered123/test123
...
```

Servis radi dok je prozor otvoren; zaustavlja se sa **Ctrl+C**. Može da radi **samo jedan** servis u isto vreme — drugi pokušaj odbija uz poruku `Servis već radi (PID ...)`.

> 📸 **[SCREENSHOT — pokrenut servis]** Terminal sa servisom koji prati repoe.
> Fajl: `docs/screenshots/20-service-start.png`
<!-- Zameni blok iznad sa: ![Servis](docs/screenshots/20-service-start.png) -->

---

### Kako aktiviraš agenta na GitHub-u

U **bilo kom praćenom repou** uradi jedno od sledećeg:

| Način | Primer |
|---|---|
| **Nov issue** sa `/agent` u naslovu ili opisu | `Title: Deljenje nulom ruši program` / `Body: /agent divide(5, 0) baca ZeroDivisionError...` |
| **Nov komentar** sa `/agent` na issue-u ili PR-u | `/agent dodaj i funkciju power(a, b)` |
| **Label `agent`** na bilo kom issue-u | bez kucanja — desno *Labels → agent* |

Ništa drugo nije obavezno — mod (odgovor ili PR) agent bira sam.

**Pravila:**

| ✅ Okida | ❌ Ne okida |
|---|---|
| `/agent dodaj login` (bilo gde u tekstu, velika/mala slova svejedno) | `ovo/agent ...` — mora biti zasebna reč |
| nov issue ili nov komentar posle prvog pokretanja servisa | naknadna izmena starog issue-a (napiši komentar ili dodaj label) |
| label `agent` na bilo kom (i starom) issue-u | isti issue drugi put — za novi zadatak napiši **novi komentar** |
| korisnik iz `AGENT_ALLOWED_USERS` | bilo ko drugi |

> 📸 **[SCREENSHOT — issue sa /agent]** Novi issue sa `/agent` u opisu.
> Fajl: `docs/screenshots/21-issue-trigger.png`
<!-- Zameni blok iznad sa: ![Issue](docs/screenshots/21-issue-trigger.png) -->

---

### Vrste zadataka na GitHub-u

| Vrsta | Šta agent radi | Rezultat na GitHub-u |
|---|---|---|
| 💬 **ćaskanje** | kratak odgovor, bez kloniranja repoa | komentar ❤️ |
| ❓ **pitanje** | klonira repo, čita (i po potrebi pokreće) kod | komentar **„❓ Odgovor“** 👍 — **bez grane i PR-a** |
| 🐛 **bug** | reprodukuje → uzrok → popravka → regresioni test | grana `fix/issue-N-naslov`, commit `fix: ...`, PR **🐛 fix: ...** 🚀 |
| ✨ **feature** | implementira i testira | grana `feature/issue-N-naslov`, commit `feat: ...`, PR **✨ feat: ...** 🚀 |

**Nametanje vrste labelom** (kad ne želiš da agent procenjuje):

| Label | Vrsta |
|---|---|
| `question` | ❓ pitanje |
| `bug` | 🐛 bug |
| `enhancement` ili `feature` | ✨ feature |

> ⚠️ Label važi i za komentare na tom issue-u. Ako issue ima label `bug`, komentar `/agent šta radi ova funkcija?` biće obrađen kao bug.

**Komentar na PR-u koji je agent napravio:** pitanje dobija odgovor o kodu iz tog PR-a, a bug/feature zahtev dodaje **novi commit u isti PR**.

---

### Šta se dešava korak po korak

```
na svakih 30s, za svaki praćeni repo:
  nađi nove issue-e / komentare sa /agent (ili label agent)
  proveri autora (AGENT_ALLOWED_USERS) i da nije komentar samog agenta
      │
      ▼
  👀 reakcija
      │
      ▼
  TaskClassifier → chat / question / bug / feature        (log: "Task type: ...")
      │
      ├── chat      → ConversationalAgent → komentar ❤️
      │
      └── ostalo    → git clone u %TEMP%\agent-xxxx  (+ poseban venv)
            │
            ├── question → CodingAgent čita/pokreće kod → komentar „❓ Odgovor“ 👍
            │                                             (eventualne izmene se odbacuju)
            │
            └── bug / feature
                  ├── prazan repo? → početni commit sa README.md na main
                  ├── issue → nova grana fix/... ili feature/...
                  │   PR    → postojeća grana tog PR-a
                  ├── CodingAgent radi (bez y/n pitanja)
                  ├── nema izmena? → komentar „nisam ništa promenio“ 😕
                  ├── commit "fix: ..." / "feat: ..." → push
                  ├── otvori PR (u opisu „Closes #N“ + rezime) ili dopuni postojeći
                  └── komentar sa linkom ka PR-u i rezimeom 🚀
      │
      ▼
  obriši temp folder (klon + venv)
  greška bilo gde → komentar sa greškom 😕
```

> 📸 **[SCREENSHOT — 👀 reakcija]** Issue odmah posle preuzimanja zadatka.
> Fajl: `docs/screenshots/22-eyes-reaction.png`
<!-- Zameni blok iznad sa: ![Reakcija](docs/screenshots/22-eyes-reaction.png) -->

> 📸 **[SCREENSHOT — log servisa tokom rada]** Terminal: `Task ...`, `Task type: ...`, `[exec] ...`, `Opened PR ...`.
> Fajl: `docs/screenshots/23-service-log.png`
<!-- Zameni blok iznad sa: ![Log servisa](docs/screenshots/23-service-log.png) -->

---

### Use Case 5 — ❓ Pitanje na GitHub-u

```
Title: Kako radi autentifikacija?
Body:  /agent Objasni mi kako radi login u ovom projektu i gde se čuva lozinka.
```

Rezultat: komentar **„🤖 Agent: ❓ Odgovor“** sa objašnjenjem, delovima koda i putanjama fajlova. **Nema grane ni PR-a.**

> 📸 **[SCREENSHOT — odgovor na pitanje]** Issue sa komentarom „❓ Odgovor“.
> Fajl: `docs/screenshots/24-github-question.png`
<!-- Zameni blok iznad sa: ![Pitanje](docs/screenshots/24-github-question.png) -->

---

### Use Case 6 — 🐛 Bug na GitHub-u

```
Title: Deljenje nulom ruši program
Body:  /agent Kad pozovem divide(5, 0) program se sruši sa ZeroDivisionError.
       Treba da vrati poruku "Deljenje nulom nije dozvoljeno".
```

Rezultat: grana `fix/issue-N-deljenje-nulom-rusi-program`, PR **„🐛 fix: Deljenje nulom ruši program“** sa opisom buga, uzroka, popravke i načina provere, i komentar sa linkom na issue-u.

> 📸 **[SCREENSHOT — bug PR]** PR „🐛 fix: ...“ (opis + tab *Files changed*).
> Fajl: `docs/screenshots/25-github-bug-pr.png`
<!-- Zameni blok iznad sa: ![Bug PR](docs/screenshots/25-github-bug-pr.png) -->

---

### Use Case 7 — ✨ Feature na GitHub-u

```
Title: Napravi kalkulator
Body:  /agent Napravi calculator.py sa funkcijama add, subtract, multiply i divide
       (divide baca ValueError za deljenje nulom). Napravi i test_calculator.py
       sa pytest testovima i pokreni ih.
```

Rezultat (pravi test): za ~40 sekundi grana `feature/issue-N-napravi-kalkulator`, PR **„✨ feat: Napravi kalkulator“** sa `calculator.py` i `test_calculator.py` (22 testa, svi prolaze) i komentar sa rezimeom.

> 📸 **[SCREENSHOT — feature PR]** PR „✨ feat: ...“ i komentar agenta na issue-u.
> Fajl: `docs/screenshots/26-github-feature-pr.png`
<!-- Zameni blok iznad sa: ![Feature PR](docs/screenshots/26-github-feature-pr.png) -->

---

### Use Case 8 — 🔁 Izmena u postojećem PR-u

U PR-u koji je agent napravio napiši komentar:

```
/agent dodaj funkciju power(a, b) i testove za nju
```

Rezultat: novi commit u **isti PR** i komentar „Dodao sam izmene u ovaj PR“.

> 📸 **[SCREENSHOT — dopuna PR-a]** PR sa komentarom `/agent ...` i novim commit-om agenta.
> Fajl: `docs/screenshots/27-github-pr-followup.png`
<!-- Zameni blok iznad sa: ![Dopuna PR-a](docs/screenshots/27-github-pr-followup.png) -->

---

### Ostale osobine servisa

- **Svi repoi odjednom:** `AGENT_REPOS="vlasnik/*"` — servis sam pronađe sve repoe (preskače arhivirane, one bez issue-a i one gde token nema pravo pisanja) i na svakih 10 minuta uključuje nove.
- **Label `agent`** servis sam napravi u svakom praćenom repou (to je ujedno provera da token ima pravo pisanja).
- **Pamćenje** (`state/github_state.json`): vreme prvog pokretanja (stariji zadaci se ignorišu), poslednja provera po repou i obrađeni zadaci — posle restarta ništa se ne radi dvaput.
- **Ne reaguje na sebe:** sve što agent napiše nosi skriveni marker `<!-- coding-agent -->`.
- **Autor commit-ova** je vlasnik tokena, sa privatnom GitHub *noreply* email adresom.
- **Limit GitHub API-ja** (5000 zahteva/sat) se prati; kad ostane manje od 100, servis pauzira do resetovanja. Preporuka: do ~20 repoa sa `AGENT_POLL_SECONDS=30`, za više povećaj na 60.
- **Fajlovi koji nikad ne ulaze u commit:** `__pycache__/`, `*.pyc`, `.pytest_cache/`, `node_modules/`, `venv/`, `.venv/`, `.env`, `.agent_tmp/`.

---

## **13. Bezbednost**

| Rizik | Zaštita |
|---|---|
| Neko drugi otvori issue i natera agenta da nešto pokrene | samo korisnici iz `AGENT_ALLOWED_USERS` |
| Agent pokvari `main` granu | uvek radi na posebnoj grani i otvara PR; ti odlučuješ o merge-u |
| Agent izađe iz foldera ili dira `.git` | provera putanja u `read_file` / `write_file` |
| Instalacije zagade računar | sve komande rade u venv-u; u GitHub režimu se venv briše posle zadatka |
| Komanda se zaglavi | timeout + gašenje celog stabla procesa |
| Curenje ključeva | ključevi su samo u `.env` (u `.gitignore`); token ide kroz HTTP header, ne upisuje se u `.git/config` ni u log |
| Dva servisa rade istovremeno (dupli PR-ovi) | zaključavanje `state/service.lock` — drugi servis odbija da se pokrene |

> ⚠️ **Važno:** agent izvršava komande **na tvom računaru**, ne u izolovanom kontejneru. Pravila opreznosti u system promptu su uputstvo modelu, a ne zatvor. Prava zaštita je: samo ti možeš da ga pokreneš, u GitHub režimu radi u privremenom klonu, i svaka izmena prolazi kroz PR koji ti pregledaš.

---

## **14. Logovanje**

Ceo sistem koristi Python `logging` (`agentic_workflow/logging_config.py`). Zapisi idu:

- u **konzolu**, kratko: `[13:40:51] Task type: bug (by model: ...) | source=cli | request='...'`
- u **`logs/agentic_workflow.log`**, sa datumom, nivoom i modulom (rotira se na 5 MB, čuva se 5 starih fajlova)

**Za svaki zahtev se loguje procena classifier-a:**

| Polje | Primer |
|---|---|
| vrsta | `chat`, `question`, `bug`, `feature` |
| ko je odlučio | `model` (Kimi), `label` (GitHub label) ili `fallback` |
| obrazloženje | zašto je tako procenio |
| izvor | `cli` ili `hottered123/test123#issue-5` |
| zahtev | prvih 150 znakova |

```
2026-12-05 13:40:51 DEBUG   agentic_workflow.agents.classifier: Classifier raw answer: '{"type": "bug", "reason": "..."}'
2026-12-05 13:40:51 INFO    agentic_workflow.agents.classifier: Task type: bug (by model: ...) | source=cli | request='...'
```

U isti fajl idu i zadaci sa GitHub-a, grane, PR-ovi, svaka komanda agenta (`[exec]`, `[timeout]`) i greške sa punim traceback-om.

**Korisne komande:**
```powershell
# sve procene
Select-String "Task type:" logs\agentic_workflow.log

# više detalja u konzoli (u .env)
LOG_LEVEL=DEBUG
```

> 📸 **[SCREENSHOT — log fajl]** `logs/agentic_workflow.log` sa nekoliko procena.
> Fajl: `docs/screenshots/30-log-file.png`
<!-- Zameni blok iznad sa: ![Log](docs/screenshots/30-log-file.png) -->

---

## **15. Rešavanje problema**

| Problem | Uzrok i rešenje |
|---|---|
| `Skipping vlasnik/repo: token has no write access` | Token nema pristup tom repou → u podešavanjima tokena dodaj repo (ili *All repositories*) i restartuj servis. |
| `403 Resource not accessible by personal access token` | Permisije tokena nisu *Read and write* za Contents / Issues / Pull requests. |
| `Servis već radi (PID ...)` | Već radi jedan servis → koristi njega ili ga zaustavi (Ctrl+C u njegovom prozoru). |
| Agent ne reaguje na issue | Proveri: servis radi, repo je u logu kao `Watching ...`, `/agent` je zasebna reč, issue je nov (ili dodaj label `agent`), pisao si ga ti. |
| Za pitanje je otvoren PR | Proveri da li ne radi neka stara verzija servisa; pogledaj `Task type:` u logu. Ako je procena pogrešna, dodaj label `question`. |
| `execution of scripts is disabled` (Windows) | `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| `LLM_KIMI_API_KEY is not set` | U `.env` nedostaje Kimi ključ (vidi `.example.env`). |

---

## **16. Napomene i ograničenja**

- Agent **ne sme** da menja fajlove van `project_root` foldera i nikad ne dira `.git`.
- Svaki zadatak počinje sa svežim kontekstom — agent nema memoriju prethodnih zadataka (na GitHub-u vidi tekst issue-a i komentara koji ga je pokrenuo).
- Agent radi najviše 20 koraka po zadatku.
- PR-ovi iz forkova se ne mogu dopunjavati (agent push-uje samo u grane istog repoa).
- Servis mora da radi na tvom računaru da bi agent reagovao na GitHub-u.

---

## **17. Slični proizvodi**

Postoji nekoliko sličnih alata i platformi koji rešavaju isti problem — autonomno AI kodiranje. Svaki ima drugačiji pristup, nivo autonomije i okruženje u kome radi.

### Aider
**Tip:** Open-source CLI alat
**Repozitorijum:** [github.com/paul-gauthier/aider](https://github.com/paul-gauthier/aider)

Aider je popularan terminal-first alat koji radi direktno sa Git repozitorijumom. Karakteriše ga git-native pristup — sve promene se commituju u malim, preglednim diff-ovima, što ga čini odličnim za refaktoring i code review petlje. Podržava GPT-4, Claude i druge modele putem API ključa.

**Sličnosti sa ovim projektom:** LLM pozivi sa alatima za čitanje/pisanje fajlova, rad nad project root-om, git-orijentisan tok.
**Razlike:** nema automatsku procenu vrste zahteva ni GitHub servis koji reaguje na issue-e.

---

### OpenHands (bivši OpenDevin)
**Tip:** Open-source platforma, SaaS i self-hosted opcija
**Repozitorijum:** [github.com/All-Hands-AI/OpenHands](https://github.com/All-Hands-AI/OpenHands)

OpenHands je platforma koja se ponaša kao pravi developer — može da menja fajlove, izvršava shell komande, pretražuje web, poziva API-je i kreira kompleksne aplikacije od nule. Ima bogat interfejs sa chat panelom, VS Code integracijom, Jupyter notebook podrškom i terminalom. Podržava više LLM modela putem `litellm` biblioteke.

**Sličnosti sa ovim projektom:** isti koncept agenta sa alatima (`write_file`, `exec_command`), petlja do završetka zadatka, system prompt sa pravilima, `litellm`, rešavanje GitHub issue-a.
**Razlike:** mnogo širi scope (web browsing, API pozivi), sandbox okruženje (Docker), kompleksniji UI.

---

## **18. Spisak screenshot-ova za demonstraciju**

Slike se čuvaju u `docs/screenshots/`. Kada napraviš sliku, sačuvaj je pod navedenim imenom i zameni odgovarajući blok `📸 [SCREENSHOT ...]` linijom iz komentara ispod njega (npr. `![CLI ćaskanje](docs/screenshots/12-cli-chat.png)`).

| # | Fajl | Šta prikazati |
|---|---|---|
| 00 | `00-hero.png` | naslovna slika: issue sa `/agent` → PR agenta |
| 01 | `01-pregled.png` | CLI sesija i GitHub PR jedno pored drugog |
| 10 | `10-github-token.png` | permisije fine-grained tokena |
| 11 | `11-cli-start.png` | pokretanje CLI-ja i unos putanje |
| 12 | `12-cli-chat.png` | CLI: ćaskanje (`[💬 ćaskanje]`) |
| 13 | `13-cli-feature.png` | CLI: nova funkcionalnost sa `[exec]` komandama i izveštajem |
| 14 | `14-cli-question.png` | CLI: pitanje o kodu (bez izmena) |
| 15 | `15-cli-bug.png` | CLI: popravka buga (reprodukcija → uzrok → popravka) |
| 20 | `20-service-start.png` | pokrenut GitHub servis sa spiskom `Watching ...` |
| 21 | `21-issue-trigger.png` | nov issue sa `/agent` |
| 22 | `22-eyes-reaction.png` | 👀 reakcija na issue-u |
| 23 | `23-service-log.png` | log servisa tokom rada na zadatku |
| 24 | `24-github-question.png` | komentar „❓ Odgovor“ na pitanje |
| 25 | `25-github-bug-pr.png` | PR „🐛 fix: ...“ |
| 26 | `26-github-feature-pr.png` | PR „✨ feat: ...“ i komentar agenta |
| 27 | `27-github-pr-followup.png` | `/agent` komentar u PR-u i novi commit |
| 30 | `30-log-file.png` | `logs/agentic_workflow.log` sa procenama |
