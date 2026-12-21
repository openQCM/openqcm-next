# Revisione scientifica e piano operativo per la v0.5

**Decisione consigliata — revisione maggiore prima dell’invio.** Base esaminata al 21 dicembre 2026, ramo `impedance-analysis`, commit `5ab147c`, manoscritto e SI v0.4. I percorsi sono relativi a `research/paper/` salvo indicazione diversa. Le righe del testo si riferiscono a `manuscript/manuscript.md`. A indica massimo di G e semilarghezza a metà altezza, P il fit della lorentziana ruotata, M il massimo del modulo. Salvo indicazione diversa uso `asis` e n = 3, 5, 7, 9.

## 1. Decisione editoriale

Il risultato più solido è il confronto appaiato sulla stessa conduttanza. In acqua, P riduce lo scarto assoluto relativo di frequenza rispetto a Kanazawa–Gordon (KG) in **8 confronti su 8**. La media descrittiva di |εf| scende dal **26,65% al 7,72%**, con miglioramenti da 12,86 a 26,24 punti percentuali. Per Γ passa dal **4,10% al 3,88%**, con miglioramento in 5 casi su 8. Questi otto confronti appartengono a due sole sessioni. Nessun test binomiale su otto osservazioni indipendenti è giustificato.

La combinazione di inversione del partitore, uso della fase senza segno per G, stima P e confronto quantitativo su due serie merita una comunicazione metodologica. La validazione assoluta dell’ammettenza complessa, l’identificazione dell’elettronica come causa esclusiva e la risoluzione metrologica in concentrazione superano le evidenze. **Con i dati attuali consiglio di restringere la conclusione a un confronto retrospettivo con il modello newtoniano.** Per mantenere una promessa di accuratezza assoluta eseguire prima gli esperimenti E1–E3.

**Titolo proposto in inglese**

> Overtone frequency and half-bandwidth from a DDS and a gain–phase detector in quartz crystal microbalance measurements of Newtonian liquids

**Nucleo proposto per l’abstract, da aggiornare dopo i controlli**

> We analysed 120 sweeps from two instrument–crystal pairs, each measured in one session. We reconstructed conductance from the divider magnitude and unsigned phase and fitted a phase-shifted Lorentzian. In water, across overtones 3, 5, 7 and 9, the mean absolute deviation of the frequency shift from the Kanazawa–Gordon prediction decreased from 26.6% with peak picking to 7.7% with the fit. The corresponding half-bandwidth deviations were 4.1% and 3.9%. Glucose solutions gave ordered responses, with the frequency channel capturing 59–72% of the predicted increment above water when averaged over overtones. Liquid temperature was unmeasured, and absolute accuracy remains to be established against an independent instrument.

## 2. Perimetro e verifiche effettive

- Base corrente in `README.md`, `manuscript/`, `analysis/`, `analysis/results/v2/`, `figures_v2/` e `arxiv/`. Ho confrontato testo, template SI, tabelle generate, codice e risultati con archivio v0.1–0.3, changelog, note e dossier bibliografico. Le versioni storiche, i file intermedi e le figure superate sono stati consultati selettivamente. Le conclusioni riguardano la v0.4. Ho ispezionato le miniature delle 15 pagine del PDF principale e delle 36 del supplemento e i log, senza ricompilare LaTeX o verificare ogni glifo.
- In copia temporanea, con `results/` inizialmente vuota, ho eseguito le stime DS-2 e DS-3 da NPZ per entrambe le varianti, `run_v2.py`, `run_bias_theory.py` e `run_forward_model.py`. Ambiente Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.18.1. I report Markdown di teoria e simulazione coincidono con quelli archiviati. Le due copie dei dati DS-3 coincidono. La procedura documentata si interrompe al confronto CRC, vedi R1. Per completare la verifica ho ricostruito separatamente i due rapporti per n da `shifts.csv`, poi eseguito `run_glucose_kg3.py` e `make_si.py`. Le figure non sono state rigenerate.
- Per P, massimi scarti assoluti della nuova esecuzione rispetto ai CSV conservati, in Hz per f e Γ rispettivamente. Nessuna decisione di fold è cambiata fra esecuzioni della stessa variante.

| Serie | asis | fwfix |
|---|---:|---:|
| DS-2, 45 sweep | 0,00000136 / 0,00000300 | 0,0241 / 0,0146 |
| DS-3, 75 sweep | 0,0112 / 0,0081 | 0,0284 / 0,0392 |

Quattro righe delle SI cambiano all’arrotondamento, tra cui DS-3 acqua n = 3, Δf di P da −1318 a −1317 Hz. L’effetto è piccolo. Presentare separatamente precisione numerica, ripetibilità e accuratezza fisica. Le statistiche editoriali sotto provengono dai CSV archiviati, i controfattuali dai nuovi fit.

- Fonti esterne controllate in modo mirato per [AD8302 e intervallo di misura](https://www.analog.com/en/products/ad8302.html), [scheda tecnica Rev. B](https://www.analog.com/media/en/technical-documentation/data-sheets/AD8302.pdf) e [Johannsmann, Langhoff e Leppin, 2021](https://www.mdpi.com/1424-8220/21/10/3490). Nessuna nuova ricerca sistematica di anteriorità, verifica integrale delle 128 voci BibTeX o misura di laboratorio. Le proprietà dei liquidi sono quelle adottate dagli autori. L’accordo dei calcoli non certifica composizione e temperatura dei campioni.

## 3. P0 — interventi che condizionano le conclusioni

### R1 — Rendere riproducibile il calcolo da zero

**Evidenza.** Il README chiama `run_glucose_kg3.py` prima delle figure. In un ambiente pulito ho ottenuto `FileNotFoundError: results/v2/asis/glucose_ratios_to_water.csv`. Il produttore è `make_figures_v2b.py::write_glucose_ratios`, ma la figura 7 usa a sua volta il risultato CRC. Con CSV preesistenti si possono confrontare nuove stime con vecchi rapporti. Inoltre `make_figures_v2.py` importa `make_figures.py`, che alle righe 39–47 carica anche i vecchi `shifts_asis.csv` e `glucose_{shifts,conc,phi,phases}_asis.csv`. La sequenza README non li produce. L’esecuzione completa di `run_glucose.py` cerca a riga 205 il datalog integrale assente. L’estratto non copre l’intera sessione.

**Intervento.**

1. Spostare il calcolo dei rapporti in `run_v2.py` o in una funzione pura condivisa. Scrivere per ogni variante 20 righe, quattro mezzi × cinque n, con due rapporti ciascuna. Verificare chiavi uniche e acqua = 1. Generare le 15 righe CRC per variante o dichiarare esplicitamente la copertura di `asis`.
2. Separare le funzioni grafiche riusate dai caricamenti globali v0.1. Rendere indipendenti le analisi di concentrazione, deriva e finestra dal datalog completo. Fare fallire in modo esplicito solo la ricostruzione storica che lo richiede. Le funzioni grafiche devono leggere i numeri, senza produrre input per l’analisi.
3. Fornire un comando unico e versioni delle dipendenze verificate. Dichiarare anche i file esterni alla cartella, inclusi dati del 3, 10 e 11 settembre, OSL, `docs/impedance-analysis/reference-sweep/g1.txt`, `software/openQCM/sweep_data/fit_admittance.py`, palette e file sorgente della Fig. 1. Conservare SHA-256 degli input e versione del software.
4. Generare in ordine stime, statistiche e rapporti, CRC, teoria e simulazioni, figure, SI, TeX e PDF. Preferire una directory di output nuova. Evitare di cancellare i risultati storici. Scrivere un confronto automatico con la versione precedente per chiave, con valori mancanti e cambi di classificazione espliciti.

**Accettazione.** Una copia con soli sorgenti e input documentati genera 315 + 525 righe per variante, 120 fit P, 210 righe di shift, 8 figure principali inclusa la tavola statica, 12 figure SI e 12 tabelle. Ripetendo il calcolo in ambiente fissato si ottengono gli stessi dati entro tolleranze dichiarate prima dell’esecuzione. Nessuna dipendenza da file ignorati da Git o da risultati preesistenti. Aggiungere `notes/number_check_v0.5.md` con un riferimento macchina per ciascuna cifra di abstract e conclusioni.

### R2 — Correggere il riferimento dei dB e il modello di misura

**Dove.** §§2.1–2.2, §4, SI S3 e S6, `analysis/data.py`, `run_estimators.py:70`, `run_forward_model.py:34–51`.

Il rapporto agli ingressi del rivelatore è K·H. La variabile archiviata dopo compensazione descrive H. La differenza è 20 log₁₀ K ≈ 20,356 dB. Confrontare direttamente −22…−37 dB con il limite nominale ±30 dB dell’AD8302 confonde i due punti del circuito. Ho controllato tutti i campioni liquidi prima dello smoothing usando la convenzione di conversione del repository.

| Serie | 20 log₁₀ abs(H), dB | 20 log₁₀ abs(KH), dB |
|---|---:|---:|
| DS-2, 30 sweep liquidi | −36,63…−22,20 | −16,28…−1,85 |
| DS-3, 60 sweep liquidi | −40,48…−21,74 | −20,12…−1,38 |

Questi intervalli inferiti dalle tensioni non dimostrano saturazione per rapporto. Restano da verificare livelli assoluti in dBm, risposta in frequenza, linearità di fase vicino a zero e margini ADC. Ritirare la spiegazione «edge of the detector’s range» e la conseguente giustificazione di R17 maggiore finché non siano misurati. Tenere il cambio di resistenza come esperimento di progetto, valutando anche il peggioramento del condizionamento in aria.

**Intervento.** Nelle Eq. 1–2 distinguere V_MAG,raw e V_MAG,corr = V_MAG,raw − 0,6 log₁₀ K. Scrivere M = K R17 · 10^[(V_CP − V_MAG,raw)/0,6] oppure la forma compensata. Specificare la fase principale del rapporto e le unità della sensibilità in V/°. Nel simulatore una perturbazione della pendenza fisica deve agire su log₁₀|KH| prima di sottrarre la compensazione nominale. Oggi k_mag moltiplica solo log₁₀|H|. Distinguere le due prove. Il codice aggiunge rumore alla media e arrotonda a centesimi di conteggio, quindi qualificare cosa sia realmente simulato della quantizzazione e del clipping.

**Accettazione.** Test di andata e ritorno raw/compensato sugli stessi Z complessi, limiti di rapporto tabulati per serie, nuova tabella S6 con sensibilità per modello e nessuna attribuzione causale priva di misura.

### R3 — Limitare l’esattezza dell’inversione e separare i due angoli

Le Eq. 2–3 sono algebricamente coerenti per il partitore ideale. A M fissato, G è pari in φ e B è dispari. Coppie con fase opposta danno la stessa osservazione unsigned e B opposta. Con r = |φ + φ_b| − δ si ricava il modulo dell’angolo perturbato solo se δ è noto. Anche dopo aver scelto il ramo, φ_b rimane. La rotazione efficace ϕ del fit su G non identifica univocamente φ_b. La trasformazione di Möbius già derivata in S6 chiarisce perché.

- Righe 2–24, 55–67, 145–161 e Tab. 1. Presentare G come ricostruzione condizionata alla calibrazione e B come stima con ipotesi di ramo. Distinguere stima della forma da accuratezza di scala. Indicare in Fig. 2 quali rami sono presunti. Precisare che il fit P usa solo G.
- S3 scrive che δ = −min r viene sottratto. `qcmchain.py:163–164` applica **r + δ = r − min r**. Correggere testo e aggiungere un esempio numerico con minimo negativo. La derivata rispetto alla fase si annulla per sin φ = 0, condizione che non coincide necessariamente con la risonanza in presenza di C₀ e fase residua.
- La frase «in liquid … used as it is» omette il fold su n = 1 nei due dataset, n = 3 in tutti i liquidi DS-3 e una replica DS-2. S3 deve distinguere decisione dell’algoritmo e attraversamento fisico. Evitare di dichiarare che una stima libera di ϕ elimina per costruzione la correlazione con f e Γ.
- La relazione D = 2Γ/f è una grandezza derivata. Se resta nel titolo, riportare ΔD calcolato come differenza dei D di ogni stato, con incertezza e confronto esplicito. Distinguere l’approssimazione 2ΔΓ/(nf_F) dalla differenza esatta.

**Accettazione.** Test con φ e −φ, con offset interno ed esterno e con fase residua in aria. In tutte le sezioni l’esattezza riguarda l’algebra ideale. Nessuna promessa di B assoluta o di attribuzione univoca dell’angolo senza riferimento vettoriale.

### R4 — Quantificare la sensibilità a fold, finestra e velocità

**Caso decisivo.** Per `wat_0, wat_1, wat_2` a n = 3 le profondità sono 0,87862, 0,87816, 0,88040. La soglia 0,88 divide tre repliche quasi sovrapposte. Ho richiamato `qcmchain.chain(*sweep, fold=...)`, rifatto A e P sulla griglia completa e mantenuto invariata l’aria. I due scenari forzati sono test di sensibilità, senza assumerne uno come verità fisica.

| DS-2 acqua n = 3 | Δf Hz | ΔΓ Hz | ϕ medio ° | KG-1 | εΓ |
|---|---:|---:|---:|---:|---:|
| Regola corrente | −1261,89 | 1275,38 | −15,03 | 1,011 | +9,32% |
| Fold su tutte | −1285,90 | 1320,51 | −17,88 | 1,027 | +13,19% |
| Nessun fold | −1250,12 | 1253,14 | −13,63 | 1,002 | +7,41% |

La differenza fra gli estremi è 67,38 Hz su ΔΓ. La buona vicinanza a KG-1 sopravvive in questo caso, mentre l’errore assoluto cambia sensibilmente. Una decisione instabile può superare il controllo del fit. La frase «0% fallback» descrive solo i criteri numerici di accettazione.

**Finestra.** Con `f_Gmax + 3 Γ_hh > max(f)` ho contato 27/120 troncamenti a destra. DS-2 acqua n = 9 e IPA n = 5, 7, 9. DS-3 tutti i liquidi a n = 9 e glucosio 10% anche a n = 7. S5 omette due gruppi. Rifacendo P con raggio min(3Γ_hh, f_Gmax − f_min, f_max − f_Gmax), la variazione rispetto alla finestra corrente è +19,14 Hz in f e −30,29 Hz in Γ su `ipa_2`, n = 9, e +26,12 e −29,88 Hz su `gluc10_01`, n = 9. Sono differenze sui singoli sweep. Per KG-3 ricalcolare anche il denominatore acqua.

**Azione richiesta.** Aggiungere `analysis/run_sensitivity.py`. Mantenere la v0.4 come riferimento. Salvare per ogni sweep profondità, distanza dal massimo in Γ_hh, margine dalla soglia, decisione, intervallo disponibile, RMS, f, Γ, ϕ e motivo di fallback. Variare separatamente soglia (esempio 0,87, 0,88, 0,89), finestra, trattamento della baseline, smoothing, variante firmware e decimazione del fit. Confrontare poi le combinazioni che cambiano la decisione. Nessuna ottimizzazione sulla vicinanza a KG. Riportare l’effetto sulle stime aggregate e su IPA/acqua con e senza il gruppo critico, mantenendolo nell’analisi primaria.

**Rischio dinamico.** 18 kHz in circa 1,8 s implicano circa 10 kHz/s se la scansione è uniforme. Per un singolo polo, τ ≈ 1/(2πΓ). A Γ = 51 Hz si percorrono circa 31 Hz in τ, contro circa 1,6 Hz per Γ = 1 kHz. È un indice di rischio da verificare sui tempi effettivi. Il modello statico S6 non copre il transitorio. Il rapporto locale esterno e non versionato `../phase_folding_robustness_2026-10-20/REPORT.md` segnala effetti di velocità e ramo su altre acquisizioni. Controllarne provenienza e riproducibilità prima di citarlo. Non trasferire i suoi valori a DS-2/3 e non applicare automaticamente la patch proposta.

**Accettazione.** Tabella per dataset × liquido × n con intervallo di sensibilità e numero di decisioni cambiate. Esplicitare quali conclusioni restano valide in tutti gli scenari. Se mancano sweep consecutivi, dichiarare che il comportamento del latch dal vivo non è ricostruibile dai soli dump.

### R5 — Riscrivere il confronto KG e la statistica

**KG-1.** Il rapporto varia da 0,8611 a 1,0210. Il limite inferiore rappresenta circa −13,9% rispetto all’unità. Su DS-2 l’acqua dà 0,9230–1,0107 e IPA 0,9685–1,0210. Su DS-3 l’acqua dà 0,8611–0,9856. Le tre soluzioni danno circa 0,876–0,981. È legittimo parlare di avvicinamento all’unità rispetto ad A. «The three tests hold» richiederebbe margini di equivalenza motivati e incertezza compatibile con quei margini. Conservare il fondamentale come analisi secondaria, dichiarare il carattere retrospettivo della selezione n ≥ 3 e riportare anche i risultati con n = 1, già in S5. Una deviazione di Γ intorno a +29% in acqua e +36% in IPA su DS-2 merita una frase nel testo.

**KG-2.** Le Eq. 6–8 e l’uso di f_F nella normalizzazione sono coerenti. I §§2.5 e 3.4 confondono però le variabili. `run_v2.py:94` stima log₁₀(−Δf/n) e log₁₀(ΔΓ/n) contro log₁₀ n. Il valore atteso è −0,5 per queste variabili e +0,5 per gli shift grezzi in modulo. Per P le pendenze normalizzate vanno da −0,62461 a −0,45414, equivalenti a +0,37539…+0,54586 sui moduli. DS-2 acqua dà −0,57574 in f e −0,62461 in Γ. Quattro punti e due gradi di libertà residui per retta. Affiancare pendenza libera, residui del modello vincolato a −0,5 e analisi lasciando fuori un n per volta. Chiamare KG-1/2/3 verifiche complementari sugli stessi shift.

**KG-3.** Il rapporto R = (L − A₀)/(W − A₀) elimina una scala moltiplicativa comune. La stima di aria A₀ rimane condivisa. La derivata ∂R/∂A₀ = (R − 1)/(W − A₀) è generalmente diversa da zero. Correggere riga 105. Le altre derivate sono 1/(W − A₀) per L e −R/(W − A₀) per W. Per ciascun n calcolare la varianza con il gradiente e la matrice di covarianza. Mantenere la stessa aria e la stessa acqua nelle diverse soluzioni. Per KG-1 propagare congiuntamente f e Γ ottenuti dallo stesso fit. `run_v2.py::shifts` trascura la covarianza. Con tre repliche la stima di covarianza è fragile, quindi mostrare anche le osservazioni e l’effetto della rimozione di ogni replica.

**Unità sperimentale.** I 120 sweep sono 24 set di cinque armoniche distribuiti fra otto plateau di tre set. Solo l’acqua è comune alle due sessioni come carico liquido. Scheda, quarzo, anno, software, sequenza di carico e condizioni termiche sono confusi. Distinguere replica tecnica, dispersione tra n e riproducibilità tra sessioni. Per confrontare A e P mantenere l’appaiamento. Se si ricampiona, usare interi set di cinque n e preservare i riferimenti condivisi. Con tre set evitare intervalli di confidenza apparentemente precisi. Esplicitare che la somma in quadratura delle SD è una dispersione descrittiva. La varianza della differenza di medie richiede le numerosità e l’eventuale autocorrelazione.

**Temperatura.** Il rapporto è poco sensibile a uno spostamento termico comune solo quando le derivate sono simili. Usando S2 per IPA e acqua, la variazione logaritmica del rapporto è circa −1,6%/K · δT_IPA + 1,15%/K · δT_acqua. Con +2 K comuni vale −0,9%, con +2 K e −2 K circa −5,5%. Sono scenari, non intervalli di confidenza. L’argomento dello 0,1%/K per il glucosio non esclude differenze termiche fra versamenti. Separare temperatura del sensore e del liquido. Etichettare l’assunzione di riferimento aria trascurabile nel confronto con la teoria ed esaminare l’effetto di un carico d’aria finito.

**Accettazione.** Sostituire esiti binari con intervalli e scarti per canale. Usare «associated with the instrument–crystal pair» dove oggi compare «therefore instrumental». Nessuna soglia di successo definita a posteriori sulla base degli stessi dati.

### R6 — Rendere interpretabili sensibilità e accuratezza del glucosio

**Fonti.** `analysis/run_v2.py:241–259`, `run_glucose_kg3.py`, `results/v2/asis/glucose_resolution.csv` e `glucose_kg3_crc.csv` sotto `analysis/`, testo righe 137–139, 161, SI S9–S10.

| % m/V | x CRC | Rf medio | RΓ medio | errore medio f / Γ | quota dell’incremento f / Γ |
|---|---:|---:|---:|---:|---:|
| 5 | 1,0779 | 1,0460 | 1,0591 | −3,0% / −1,7% | 59% / 76% |
| 7,5 | 1,1214 | 1,0820 | 1,1010 | −3,5% / −1,8% | 68% / 83% |
| 10 | 1,1674 | 1,1208 | 1,1446 | −4,0% / −2,0% | 72% / 86% |

1. Esporre insieme R/x − 1 e (R − 1)/(x − 1). A 5% e n = 3, Rf = 1,03048 significa −4,40% sul rapporto ma solo il 39,1% dell’incremento atteso. A 10% e n = 9, Γ ne recupera il 113,9%. Il deficit medio cresce con la concentrazione in frequenza e cambia anche di segno tra armoniche in Γ. Eliminare l’indipendenza assoluta dal liquido. Aggiungere un pannello degli incrementi a Fig. 7 o una figura SI dedicata.
2. La separazione è |media₂ − media₁| / √(s₁² + s₂²) per canale e n. Il valore 13,99 appartiene ad **acqua → 5%**, n = 3, f. Per i soli passi da 2,5 punti m/V i minimi sono **34,38** in f e **37,58** in Γ, entrambi 7,5 → 10%, n = 9. La frase «almeno 14» è conservativa per quei passi, ma confonde i confronti. Descrivere il rapporto empirico senza convertirlo in significatività, limite di rivelazione o risoluzione validata.
3. Il codice divide la mediana delle SD entro i quattro plateau liquidi, inclusa acqua, per lo shift acqua–aria in modulo. Non calcola l’errore della media di tre sweep. Per P e n ≥ 3, 100σx è **0,0398–0,0764% in f** e **0,0143–0,0639% in Γ**. Lo 0,12% esula dal sottoinsieme dichiarato. Specificare «rumore equivalente di singolo sweep su scala KG» e denominatore. Per una stima per plateau includere l’incertezza del riferimento e giustificare l’indipendenza temporale prima di dividere per √3. Per la concentrazione usare una sensibilità empirica locale o chiarire che la conversione è modellistica.
4. `bredee_reference` stima log η relativa con tre concentrazioni da 10,02 a 30,20 g/100 mL e vincolo all’origine, poi usa una densità a 20/4. I valori bassi sono ricavati sotto il primo punto positivo. L’accordo entro 0,3% è un controllo fra parametrizzazioni. Citare anche la compilazione effettivamente consultata, documentare conversioni, temperatura e incertezze. Chiedere agli autori etichetta e base anidra/monoidrata dei prodotti, eventuali eccipienti, purezza IPA, volumi, risciacqui e stabilizzazione. Evitare di inventare valori mancanti.
5. La deriva interna sui tre sweep non esclude salti tra plateau o memoria della cella. Con soli quattro livelli sequenziali e senza ritorno all’acqua, ripresentare il residuo al 5% come osservazione esplorativa. Tenere separati rumore a breve termine ed errore sistematico.

**Accettazione.** Il codice deve produrre separatamente i riepiloghi per n = 1 e n ≥ 3, per passi da 5 e 2,5 punti, per singolo canale e per aggregato. I numeri di conclusioni, Fig. 7 e Tabelle S10/S12 devono avere lo stesso denominatore e lo stesso dominio.

## 4. P1 — controlli scientifici ed editoriali prima della nuova bozza

### R7 — Correggere il test della legge di bias

**Punto di forza.** La derivazione in S4 dell’Eq. 5 è corretta per la lorentziana con fondo costante noto. Il confronto di Fig. 4 usa gli stessi dati per il massimo e i parametri del modello. Quantifica la coerenza interna della forma, senza fornire un riferimento indipendente per f_res. Per spiegare lo shift differenziale confrontare direttamente (Δf_A − Δf_P) con la differenza tra le medie di Γ tan(ϕ/2) in liquido e aria. Mediare i prodotti sweep per sweep. Tabulare anche Δf_P − Δf_KG, che rimane fuori dalla spiegazione del bias A–P.

**Errore numerico circoscritto.** In `run_bias_theory.py:26–38`, con ϕ = −40° e Γ = 1600 Hz, `closed_forms_check.csv` dà Γ_hh/Γ = **0,99547**, mentre S4 riporta 1,1198. La previsione con fondo noto è 1,12470. Il midpoint numerico −1048,32 Hz differisce da −1164,70 Hz. Entrambi gli attraversamenti ideali cadono nello sweep, intorno a −2965 e +635 Hz nella finestra −12000…+6000 Hz. La media dei primi 100 campioni è 0,1980 mS contro G_off = 0,1000 mS. Con tale fondo si ottengono attraversamenti a −2641,07 e +544,43 Hz. L’attribuzione al taglio di un attraversamento è errata.

**Test richiesto.** Separare un test analitico con fondo noto e interpolazione su griglia progressivamente più fine dal test dell’estimatore operativo con fondo stimato. Per ϕ = 0 controllare il limite continuo. Per il caso sopra verificare con fondo noto lo scarto del midpoint entro 1 Hz e quello di Γ_hh/Γ entro 0,001 sulla griglia a 1 Hz. Registrare esplicitamente le situazioni a un solo attraversamento. Aggiornare insieme commento Python, S4 e Fig. S10.

**Altre correzioni numeriche.**

| Passaggio | Riscontro | Revisione |
|---|---|---|
| §3.2, Fig. 4 | Il massimo spostamento osservato in liquido è 0,276 Γ. Il massimo residuo assoluto è 0,0476 Γ in liquido e 0,1222 Γ in aria | Scrivere circa 0,28 Γ e distinguere scarto osservato da residuo del modello |
| §3.2, «0.5–6%» | Sui liquidi a n ≥ 3 il fattore teorico di allargamento dà circa +1,41…+7,89% | Tenere distinta la larghezza misurata con fondo finito |
| §3.5 e S4 | DS-3 liquido a n = 1 ha ϕ positivo. Tre sweep in aria a n = 1 hanno massimo sopra il fit | Esplicitare le eccezioni ovunque si menzionano tutti i 120 sweep |
| §3.5 e Fig. 8 | A 45 MHz in aria le medie sono −26,84° e −27,93°. −31,94° riguarda DS-3 acqua | Correggere l’intervallo in aria. Descrivere la tendenza non monotona, in particolare n = 3 → 5 su DS-3 |
| §3.5 e conclusioni | SD massima 2,455° nel gruppo instabile, 0,229° negli altri. Escursione fra medie liquide fino a 2,008° | Riportare l’eccezione anche nelle conclusioni e usare «circa 2°». Separare SD e range |

### R8 — Allineare software, dati pubblici e dichiarazioni di riproducibilità

- La fonte di `../../software/tests/data/psl_expected_2026-09-11.json` è `psl_lib.py` al commit indicato nel JSON, griglia piena, TRF. Il test `../../software/tests/test_lorentzian.py:179–201` usa quella catena per preparare G e poi prova fit e pubblicazione. Nella mia esecuzione P contro JSON su DS-2 gli scarti massimi sono 2,34·10⁻⁶ Hz su f e 8,37·10⁻⁶ Hz su Γ. Il confronto a 10⁻⁵ Hz riguarda questa regressione offline. Il test automatico consente 0,5 Hz sul fit pieno e 2/3 Hz su f/Γ pubblicati.
- Ripetendo il solo fit offline con `max_points=300` ho trovato differenze massime rispetto alla griglia piena di 0,290/0,466 Hz su DS-2 e 0,413/0,534 Hz su DS-3. Questa decimazione agisce dopo la ricostruzione. Non simula il latch né una riduzione dei campioni acquisiti. Correggere §2.5, S5, README e Data Availability. Aggiungere regressione DS-3 e verifica distinta del percorso completo su flussi consecutivi.
- S7 deve dichiarare l’ipotesi sul primo campione in `qcmchain.undo_firmware_carry`, modalità `steady`, perché il punto finale precedente è ignoto. Confrontare anche il primo campione invariato. Mostrare eccezioni e differenze ai margini di arrotondamento insieme al conteggio entro 2 Hz.
- Non attribuire automaticamente a DS-3 clock a 125 MHz, scheda identificata o calibrazioni OSL. Il README di DS-3 indica che non sono registrati. Inserire una tabella con anno, firmware, clock, cristallo, temperatura, volume, tempi, file disponibili e metadati ignoti. Distinguere il datalog di settembre usato come replica dalla sessione principale. Correggere «raw data and analysis code are released» dopo verifica di URL pubblico, licenza, tag e accessibilità da un clone pulito.
- Conservare la distinzione di S8 tra M a −3 dB, produzione a −0,3 dB e A dal vivo. Per le larghezze mancanti mostrare numeratore e denominatore per armonica. Un confronto di accuratezza limitato ai soli casi con due attraversamenti può selezionare i carichi meno smorzati.

### R9 — Rendere autonomi figure, bibliografia e versione di invio

1. **Letteratura.** Riprendere `literature/novelty_assessment.md`, `comparison_table.md` e `literature_review.md`. Inquadrare come contributo la combinazione su questo strumento. Distinguere il fit già noto, la ricostruzione da partitore campionato di Burda, il lavoro AD8302 di Sakti e i confronti KG su strumenti vettoriali. Evitare affermazioni universali sugli oscillatori. Citare la fonte puntuale per ogni «yes» di Tab. 1, incluso il dato vendor, e separare misura di S₁₁ da ammettenza ricavata dopo calibrazione. Sostituire «no» con «non riportato nella fonte» quando pertinente. Aggiornare la ricerca di anteriorità oltre la ricognizione di ottobre, con stringhe, date, banche dati e grado di verifica.
2. **SI S1.** Il testo promette la tabella completa ma il PDF rimanda a un percorso locale. Includere la tabella essenziale con riferimenti e gradi di verifica o allegare un file versionato e link permanente. S2 deve conservare i riferimenti verificabili ed eliminare formulazioni di processo come «not reachable from this session». Per S4 mostrare la convenzione di segno scelta e la corrispondenza nell’equazione reale, evitando di attribuire a terzi un errore senza verifica dell’intera convenzione.
3. **Figure.** Specificare DS-2 e replica nelle Figg. 2–3. In Fig. 5 le fasce sono convenzioni grafiche, non tempi di cambio misurati. Identificare i tre set per plateau, distinguere timestamp di scrittura da acquisizione, togliere «flat plateaus» non dimostrato e indicare deriva e salto di stato. In Fig. 6 spiegare le barre e marcare n = 3 instabile. In Fig. 7 identificare n anche nei rapporti e aggiungere incertezza sui riferimenti. In Fig. 8 distinguere intervallo tra liquidi e SD entro plateau. In `make_figures_v2.py` aggiornare provenienza Figg. 3–4 da Eq. 7/8 a 4/5. Numerare anche la provenienza della Fig. 1 e verificare attribuzione dello schema.
4. **Versioni.** Il README contiene ancora un riassunto v0.2 e date di compilazione storiche. Conservare le decisioni in `manuscript/CHANGELOG_v0.2.md` e gli audit precedenti come storia. Non ripristinare il vecchio rapporto inverso, la soglia uniforme dell’8% o risultati del datalog DS-3 assente. Aggiornare i commenti «no tabulated ρη» e i numeri di equazione obsoleti. Creare un changelog v0.4 → v0.5 con gli ID di questo piano.
5. **Impaginazione.** Nei log `arxiv/main.log` e `arxiv/si.log` compaiono righe oltre il margine fino a 27,49 e 48,09 pt, rispettivamente. Spezzare i percorsi lunghi. Nelle SI le pagine 24 e 27 hanno pochissimo testo prima delle tavole ruotate. Tenere titolo e tabella insieme, ripetere intestazioni e unità, controllare leggibilità al 100%. Rigenerare anche le copie numerate. Verificare che versione di invio e bozza arXiv abbiano gli stessi risultati e riferimenti.
6. **Autori.** Richiedere nominativi, affiliazioni, CRediT, finanziamenti, interessi commerciali o relazioni con openQCM, disponibilità e licenza. S12 è vuota. Documentare distinta e costi datati, separando elettronica, termostatazione e accessori, oppure eliminare promessa e quantificazione economica. Verificare il formato Communication della rivista scelta prima dell’invio. Nessun campo dichiarativo va inventato dall’agente.

## 5. P2 — esperimenti ordinati per domanda scientifica

| ID | Domanda | Disegno minimo proposto e criterio di lettura |
|---|---|---|
| E1 | Qual è l’errore assoluto su f, Γ e D? | Stesso quarzo, stessa cella e temperatura, aria e acqua, confronto alternato con analizzatore calibrato. Salvare risposta complessa, potenza, piano di calibrazione e tempi. Stimare differenze appaiate e limiti di accordo solo con repliche indipendenti sufficienti. Definire prima le tolleranze applicative |
| E2 | Quanto pesa il transitorio in aria? | Velocità multiple, sweep ascendenti e discendenti, finestra ampia e segnale grezzo. Ripetere in acqua, confrontare con misura stabilizzata a frequenza fissa e con il riferimento. Verificare convergenza al diminuire della velocità |
| E3 | L’effetto segue elettronica o cristallo? | Incrociare almeno due schede e due cristalli su più giorni, rimontare e alternare l’ordine, misurare temperatura all’interfaccia. Aggiungere standard RLC e rampa di fase attraverso zero. Separare contributi scheda, sensore e rimontaggio |
| E4 | La risposta al glucosio è riproducibile? | Preparazioni indipendenti, codice cieco, ordine controbilanciato, ritorni all’acqua, replica del 5%, controllo di densità e viscosità alla temperatura di prova. Valutare previsione su soluzioni lasciate fuori dalla calibrazione |
| E5 | La modalità live è stabile? | Almeno un’ora in acqua, salvataggio consecutivo di stati, soglie, fallback, A e P. Misurare deriva, autocorrelazione, frequenza dei cambi di stato e dipendenza dal tempo di media |

Questi disegni sono proposte da dimensionare con i dati pilota e la precisione richiesta. Se E1–E5 non sono disponibili, mantenere il perimetro retrospettivo. Rinviare modifiche hardware e film viscoelastici a lavori successivi, salvo che diventino l’obiettivo dichiarato.

## 6. Sequenza per l’agente implementatore

- [ ] **Prima modifica, R1.** Creare una copia di lavoro riproducibile, registrare input, ambiente e valori di riferimento. Lasciare intatti dati, archivio e firmware.
- [ ] **Seconda modifica, R2–R4 e R7.** Aggiungere test ed esportare `sensitivity.csv`, `detector_levels.csv` e `bias_checks.csv`. Conservare sia i risultati della pipeline originale sia quelli dei controfattuali. Nessuna correzione silenziosa della serie storica.
- [ ] **Terza modifica, R5–R6.** Generare una tabella per ciascun confronto con serie, mezzo, n, stimatore, variante, unità, formula, numerosità e fonte. Aggiornare figure e `analysis/make_si.py`. Verificare i riepiloghi sotto indicati.
- [ ] **Quarta modifica, R8–R9.** Scrivere in inglese nel manoscritto e in `manuscript/supporting_information.template.md`. Rigenerare `supporting_information.md`, senza modificarlo direttamente. Derivare da questi sorgenti i file in `arxiv/`. Aggiornare README, note e registro delle modifiche.
- [ ] **Verifica finale.** Ripetere in una seconda directory pulita. Controllare numeri, figure, fonti, link, overflow, differenze con la v0.4 e campi degli autori. Consegnare un elenco di esiti per ID con i file modificati e gli eventuali dati mancanti. Non presentare come svolti gli esperimenti proposti.

### Controllo rapido indipendente sulle tabelle di riferimento

Eseguire da `research/paper/analysis` con pandas. Queste asserzioni fotografano la v0.4 e servono a individuare cambiamenti da spiegare. Non sono soglie di accuratezza da ottimizzare.

```python
from pathlib import Path
import pandas as pd

base = Path("results/v2/asis")
sh = pd.read_csv(base / "shifts.csv")
water = sh.query("liquid == 'water' and n >= 3")
for metric in ("eps_f", "eps_G"):
    paired = water.pivot(index=["dataset", "n"], columns="estimator",
                         values=metric)[["argmax_hh", "psl"]].abs()
    assert len(paired) == 8 and paired.notna().all().all()
    print(metric, paired.mean() * 100, (paired.psl < paired.argmax_hh).sum())

res = pd.read_csv(base / "glucose_resolution.csv").query(
    "estimator == 'psl' and n >= 3"
)
assert len(res) == 4
for channel in ("f", "G"):
    steps = [f"step_{a}_{b}_sigma_{channel}" for a, b in
             [("gluc05", "gluc075"), ("gluc075", "gluc10")]]
    print(channel, res[steps].min().min(),
          100 * res[f"res_x_{channel}"].agg(["min", "max"]))

crc = pd.read_csv(base / "glucose_kg3_crc.csv").query("n >= 3")
assert len(crc) == 12
print(crc.groupby("conc_wv")[["dev_f", "dev_G", "incr_f", "incr_G"]].mean())
```

**Condizione per chiudere la revisione scientifica.** I risultati principali devono essere tracciabili fino agli sweep, l’incertezza deve essere descritta alla scala effettivamente misurata e ogni conclusione causale deve avere un controllo indipendente o essere qualificata come ipotesi. La validità del confronto appaiato sulla frequenza può essere conservata anche se restano aperte le cause dello scarto assoluto.
