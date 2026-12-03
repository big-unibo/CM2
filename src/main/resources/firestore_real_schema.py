"""
Struttura REALE dei documenti e degli indici su Firestore (edition Standard, eur3).

Tutto cio' che e' specifico del database vero sta qui, cosi' il resto del modello
resta generico. Fonti: esempi_collezioni.json, screenshot delle esenzioni e tabella
degli indici compositi creati a mano.
"""

# ---------------------------------------------------------------------------
# 1. Collezioni
# ---------------------------------------------------------------------------
# Nome usato nel modello -> ID reale della collezione su Firestore
# (conta nel nome del documento: "alpha_1" = 8 byte, "c_alpha_1" = 10 byte).
COLLECTION_IDS = {
    "c_alpha_1": "alpha_1", "c_alpha_2": "alpha_2", "c_alpha_3": "alpha_3",
    "c_beta_1": "beta_1", "c_beta_2": "beta_2", "c_beta_3": "beta_3",
    "c_beta_4": "beta_4", "c_beta_5": "beta_5",
}

# Lunghezza (caratteri) dei document ID e dei campi "_id" annidati.
# Dagli esempi sono ObjectId esadecimali di 24 caratteri (es. 68494ab3720cbf43cabf92c5).
DOC_ID_LEN = 24

# ---------------------------------------------------------------------------
# 2. Nomi reali dei campi
# ---------------------------------------------------------------------------
# (entita', attributo del modello) -> nome del campo su Firestore.
# Le chiavi esterne hanno il nome dell'entita' referenziata (customer, carrier, ...).
ATTR_NAMES = {
    ("Cu", "idC"): "id", ("Cu", "name"): "name", ("Cu", "country"): "country",
    ("Or", "idO"): "id", ("Or", "date"): "date", ("Or", "totalPrice"): "totalprice",
    ("Or", "deliveryDate"): "deliverydate", ("Or", "idC"): "customer",
    ("Or", "idR"): "carrier", ("Or", "idY"): "payment",
    ("It", "idI"): "id", ("It", "quantity"): "quantity", ("It", "idO"): "orders",
    ("It", "idP"): "product",
    ("Pr", "idP"): "id", ("Pr", "price"): "price", ("Pr", "description"): "description",
    ("Pr", "idS"): "supplier", ("Pr", "idT"): "category",
    ("Cr", "idR"): "id", ("Cr", "name"): "name", ("Cr", "contacts"): "contacts",
    ("Py", "idY"): "id", ("Py", "paymentDate"): "paymentdate",
    ("Su", "idS"): "id", ("Su", "name"): "name", ("Su", "contacts"): "contacts",
    ("Ct", "idT"): "id", ("Ct", "description"): "description", ("Ct", "type"): "type",
}

# Nome del campo (mappa o array di mappe) con cui un'entita' compare annidata.
# Se coincide con il nome di una chiave esterna (es. "customer"), la mappa
# sostituisce quel campo, come negli esempi.
NESTED_NAMES = {
    "Cu": "customer", "Or": "order", "It": "item", "Cr": "carrier",
    "Py": "payment", "Su": "supplier", "Ct": "category", "Pr": "product",
}

# Liste "piatte" create nel documento radice per indicizzare attributi annidati
# (entita', attributo) -> nome del campo lista.
LIST_NAMES = {
    ("Or", "date"): "listDate", ("Or", "idO"): "listIdO",
    ("Cr", "name"): "listCrName", ("Cr", "idR"): "listIdR",
    ("It", "quantity"): "listQuantity", ("It", "idI"): "listIdI",
    ("It", "idP"): "listIdP",
}

# ---------------------------------------------------------------------------
# 3. Indici
# ---------------------------------------------------------------------------
# Indici automatici: Ascending + Descending + Array contains, ambito "collection"
# (come da screenshot). Si applicano a ogni campo, anche dentro le mappe.
#
# "exemptions": campi con TUTTI e 3 i tipi disattivati. L'esenzione di un campo
#               mappa/array vale anche per i suoi sottocampi.
# "composite" : indici compositi creati a mano; (percorso campo, modo)
#               modo = "ASC" | "DESC" | "AC" (array-contains)
# "nestedAttrs": attributi annidati copiati nelle liste piatte del documento radice.
FIRESTORE_INDEXES = {
    "c_alpha_1": {
        "nestedAttrs": [("Or", "date"), ("Or", "idO"), ("Cr", "name"), ("Cr", "idR")],
        "exemptions": ["order"],
        "composite": [
            [("country", "ASC"), ("listCrName", "AC")],   # 1: Q5 a1, Q8 a1
            [("country", "ASC"), ("listIdO", "AC")],      # 2: Q11 a1, Q17 a1
        ],
    },
    "c_alpha_2": {
        "nestedAttrs": [("It", "quantity"), ("It", "idI")],
        "exemptions": ["item"],
        "composite": [
            [("price", "ASC"), ("supplier.name", "ASC")],  # 3: Q14 a1
        ],
    },
    "c_alpha_3": {"nestedAttrs": [], "exemptions": [], "composite": []},
    "c_beta_1": {
        "nestedAttrs": [("It", "quantity"), ("It", "idP"), ("It", "idI")],
        "exemptions": ["item"],
        "composite": [
            [("customer.country", "ASC"), ("listQuantity", "AC")],  # 4: Q11 b1
            [("customer.country", "ASC"), ("listIdP", "AC")],       # 5: Q17 b1
            [("carrier", "ASC"), ("customer.country", "ASC")],      # 6: Q8 b1
        ],
    },
    "c_beta_2": {
        "nestedAttrs": [],
        "exemptions": [],
        "composite": [
            [("order.customer.country", "ASC"), ("quantity", "ASC")],  # 7: Q11 b2
            [("order.customer.country", "ASC"), ("product", "ASC")],   # 8: Q17 b2
            [("order.carrier", "ASC"), ("order.customer.country", "ASC")],  # 9: Q8 b2
        ],
    },
    "c_beta_3": {
        "nestedAttrs": [], "exemptions": [],
        "composite": [[("id", "ASC"), ("name", "ASC")]],             # 10: Q5 b1/b2
    },
    "c_beta_4": {"nestedAttrs": [], "exemptions": [], "composite": []},
    "c_beta_5": {
        "nestedAttrs": [], "exemptions": [],
        "composite": [[("id", "ASC"), ("name", "ASC")]],             # 11: Q14 b1/b2
    },
}
