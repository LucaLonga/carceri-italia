// Parametri del metodo. Un solo punto: ogni pagina e ogni grafico li legge da qui.

// Soglia della Corte EDU (Torreggiani c. Italia, 2013): 3 m² calpestabili per persona.
export const SOGLIA_M2 = 3;

// Superficie occupata dagli arredi fissi per persona (letto, armadietto, sgabello), in m².
// Serve per il limite basso della banda: spazio calpestabile ≈ spazio lordo − arredo.
// [ipotesi] DA FISSARE con una fonte
export const ARREDO_M2_PERSONA = 1.5;

// Capienza regolamentare (nota del Ministero alla tabella mensile): 9 m² per il primo posto
// della stanza, 5 m² per ogni posto in più.
export const M2_PRIMO_POSTO = 9;
export const M2_ALTRI_POSTI = 5;

// Regola di affidabilità: il dato di una visita di Antigone prevale sulla stima dal Ministero,
// salvo che la visita sia "datata", cioè più vecchia di questo numero di mesi rispetto alla data
// delle schede trasparenza usate.
// [DA DECIDERE: Luca] valore provvisorio
export const VISITA_DATATA_MESI = 24;

// Regola asimmetrica sui 3 m² (dal 3.12.2026): un NO recente di Antigone (almeno una cella visitata sotto 3 m²
// calpestabili) prevale sulla stima; un SÌ recente è solo annotato, perché le celle visitate sono un campione e
// non dimostrano che nessuna cella dell'istituto stia sotto la soglia.

// Confronto delle capienze (visita di Antigone contro scheda del DAP) solo se le due date distano al più questi
// mesi: una capienza di anni prima non dice niente sulla scheda di oggi.
// [DA DECIDERE: Luca] valore provvisorio
export const CAPIENZA_CONFRONTO_MESI = 6;
