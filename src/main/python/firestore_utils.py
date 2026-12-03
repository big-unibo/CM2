import math
import networkx as nx
from resources.firestore_real_schema import *

'''
MAIN PAPER FUNCTIONS
'''

def costNumDocs(domain,qp):
    for i in range(len(qp["aps"])):
        root = getRootOfColl(qp["aps"][i]["c"])
        sps = list(qp["aps"][i]["sp"])
        if i>0:
            sps.append(getJoinSp(domain,qp["aps"],i))
        qp["aps"][i]["sps"] = sps # Added to redo filterInst with a rerooted collection at a later stage if needed

        # get indexed attributes
        if "ix" not in qp["aps"][i].keys():
            qp["aps"][i]["ix"] = []
            for att in sps:
                qp["aps"][i]["ix"].append((att[0],att[1]))
        isps = []
        for sp in sps:
            for att in qp["aps"][i]["ix"]:
                if att[0]==sp[0] and att[1]==sp[1]:
                    isps.append(sp)
        qp["aps"][i]["isps"] = isps # Added to do getJoinSp at a later stage if needed

        #if len([sp for sp in sps if sp[0]==root and sp[1]==getPkOfEntity(domain,root)])>0:
        #if len(sps)==1 and (sps[0][0]==root and sps[0][1]==getPkOfEntity(domain,root)): 
        #    qp["aps"][i]["n_ix"] = 0
        #else:
        maxCardIx = math.prod([getCardOfAttr(domain,sp[0],sp[1]) for sp in isps]) 
        
        qp["aps"][i]["n_ix"] = math.prod([sp[2] for sp in sps]) * min(maxCardIx,maxCardInFilter(domain,sps)) / maxCardIx 
        qp["aps"][i]["n_doc"] = filterInst(domain,qp["aps"][i]["c"],root,isps)
        qp["aps"][i]["n_res"] = filterInst(domain,qp["aps"][i]["c"],root,sps)
    qp["n_ix"] = sum([qp["aps"][i]["n_ix"] for i in range(len(qp["aps"]))])
    qp["n_doc"] = sum([qp["aps"][i]["n_doc"] for i in range(len(qp["aps"]))])
    return


def relInst(domain,n_orig, e_orig, e_dest):
    n_dest = n_orig
    for (r,dir) in find_relationship_path(domain, e_orig, e_dest):
        if dir=="to-many":
            #n_dest = math.ceil(n_dest * domain["relationships"][r]["avgCard"]) # ceil version
            n_dest = (n_dest * domain["relationships"][r]["avgCard"]) # plain avgCard version
            # n_dest = (n_dest * round(domain["relationships"][r]["avgCard"])) # rounded avgCard version
            # n_dest = math.ceil(n_dest * round(domain["relationships"][r]["avgCard"])) # rounded ceil avgCard version
        else:
            e_par = domain["relationships"][r]["from"]
            n_dest = Cardenas(domain,n_dest, e_par)
            
    return n_dest

def getJoinSp(domain,qp,i):
    if i==0:
        return []
    api = qp[i]
    r = domain["relationships"][api["r"]]
    e_join_i = r["from"] if r["from"] in get_entities_in_coll(api["c"]) else r["to"]
    e_join_j = r["to"] if r["from"]==e_join_i else r["from"]

    l_prev = []
    for j in range(min(i,len(qp))):
        if e_join_j in get_entities_in_coll(qp[j]["c"]):
            l_prev.append(j)
    prev = max(l_prev)
    nv = filterInst(domain,reroot(qp[prev]["c"],e_join_j,domain),e_join_j,qp[prev]["isps"]) # prendo la cardinalità dell'entità di e_join_j in funzione dei filtri che sono già stati applicati
    if(e_join_j==r["to"]):
        nv = relInst(domain,nv,e_join_j,e_join_i) # poi propago la cardinalità fino a e_join_i
    ja = getJoinAttr(e_join_i,r)
    return (e_join_i,ja,nv)

def filterInst(domain,c,e,sps):
    n_inst = domain["entities"][e]["card"]
    if get_children_of_e_in_c(e,c):
        for e_nested in get_children_of_e_in_c(e,c):
            nestedFilterInst = filterInst(domain,c,e_nested,sps)
            if nestedFilterInst<domain["entities"][e_nested]["card"]:
                n_inst = n_inst * relInst(domain,nestedFilterInst,e_nested,e)/domain["entities"][e]["card"]
    for sp in sps:
        if sp[0]==e:
            n_inst = n_inst * sp[2]/domain["entities"][e]["attr"][sp[1]]["card"]
    return n_inst


'''
UTILS
'''


def firestoreDocumentNameSize(domain, pm, c):
    """
    Dimensione del nome del documento (regola ufficiale Firestore):
        (collection ID + 1) + (document ID + 1) + 16
    Il document ID reale e' lungo pm["doc_id_len"] caratteri (default 24, ObjectId).
    """
    collection_id = collectionId(c[0])
    doc_id_len = pm.get("doc_id_len", DOC_ID_LEN)
    return firestoreStringSize(collection_id) + (doc_id_len + 1) + 16


def collectionId(name):
    """Da nome del modello (c_alpha_1) a ID reale della collezione (alpha_1)."""
    if name in COLLECTION_IDS:
        return COLLECTION_IDS[name]
    return name[2:] if name.startswith("c_") else name


def pretty_size(size_in_bytes):
    if size_in_bytes < 1000:
        return f"{size_in_bytes:.2f} B"
    elif size_in_bytes < 1000 ** 2:
        size_kb = size_in_bytes / 1000
        return f"{size_kb:.2f} KB"
    elif size_in_bytes < 1000 ** 3:
        size_mb = size_in_bytes / (1000 ** 2)
        return f"{size_mb:.2f} MB"
    else:
        size_gb = size_in_bytes / (1000 ** 3)
        return f"{size_gb:.2f} GB"
    
def pretty_gib(size_in_bytes):
    """Dimensione in GiB (1024^3), come la mostra la console Firestore."""
    return f"{size_in_bytes / 1024 ** 3:.2f} GiB"


# Cardenas funtion
def cardenas_function(n1,n2):
    return round(n2*(1-(1-1/n2)**n1),5)

# Call to Cardenas' function according with paper
def Cardenas(domain,n,e):
    card = domain["entities"][e]["card"]
    #return math.ceil(cardenas_function(n,card))
    return cardenas_function(n,card)

# Get max cardinality of an entity in a collection
def maxCard(domain,c):
    maxCard = 0
    for e in get_entities_in_coll(c):
        if e and domain["entities"][e]["card"]>maxCard:
            maxCard = domain["entities"][e]["card"]
    return maxCard

# Get max cardinality of an entity in a filter
def maxCardInFilter(domain,sps):
    maxCard = 0
    for sp in sps:
        e= sp[0]
        if e and domain["entities"][e]["card"]>maxCard:
           maxCard = domain["entities"][e]["card"]
    return maxCard

# Returns the name of the attribute that is the join attribute of a relationship
def getJoinAttr(e,r):
    return r["fromAtt"] if r["from"]==e else r["toAtt"]

# Returns the name of the primary key of an entity
def getPkOfEntity(domain,e):
    for attKey in domain["entities"][e]["attr"]:
        att = domain["entities"][e]["attr"][attKey]
        if att["pk"]:
            return attKey
    return None

# Returns the name of the primary entity of a collection
def getRootOfColl(c):
    if isinstance(c, dict):
        return list(c.keys())[0]
    elif isinstance(c, set):
        return list(c)[0]
    else:
        raise TypeError("Input must be a dictionary or a set")

# Utility function to navigate the tree of relationships
def build_graph(domain):
    G = nx.Graph()  # Change to undirected graph to allow bidirectional navigation
    
    for rel, details in domain["relationships"].items():
        G.add_edge(details["from"], details["to"], label=rel, direction=(details["from"], details["to"]))
    
    return G

# Returns the (unique) path between two entities (start and end)
# It returns tuples in the form (rel, label) where rel is the relationship and label is "to-one" or "to-many"
def find_relationship_path(domain, start, end):
    G = build_graph(domain)
    path = nx.shortest_path(G, source=start, target=end)
    
    relationships = []
    for i in range(len(path) - 1):
        rel = G[path[i]][path[i + 1]]['label']
        correct_direction = (path[i], path[i + 1]) == G[path[i]][path[i + 1]]['direction']
        relationships.append((rel, "to-many" if correct_direction else "to-one"))
    
    return relationships
# Example usage:
# start_entity = "Cu"
# end_entity = "Py"
# print(find_relationship_path(domain, start_entity, end_entity))

# Returns the set of entity names in a collection (recursive function)
def get_entities_in_coll(c, keys_set=None):
    if keys_set is None:
        keys_set = set()
    
    if isinstance(c, set):
        keys_set.update(c)
    elif isinstance(c, dict):
        for key, value in c.items():
            keys_set.add(key)
            if isinstance(value, dict):
                get_entities_in_coll(value, keys_set)
            else:
                if isinstance(value, set):
                    keys_set.update(value)
                else:
                    keys_set.add(value)
    else:
        keys_set.add(c)
    
    returned_key_set = { k for k in keys_set if k is not None }
    return returned_key_set
# Example usage
# c = {"Ct": {"Pr": {"It", "Su"}}}
# all_keys_and_leaves = get_entities_in_coll(c)
# print(all_keys_and_leaves)  # Output: {'Ct', 'Pr', 'It', 'Su'}

# Returns the set of entity names of the DIRECT CHILDREN of e in a collection (recursive function)
def get_children_of_e_in_c(e, c):
    if e in c:
        return set(c[e].keys()) if isinstance(c[e], dict) else c[e]
    for key, value in c.items():
        if isinstance(value, dict):
            result = get_children_of_e_in_c(e, value)
            if result is not None:
                return result
    return None




def derive_tree_from_graph(graph, root, node_list):
    """
    Derives a tree from the given graph with the specified root and nodes.

    Parameters:
        graph (nx.Graph): The input graph.
        root (str): The name of the root node.
        node_list (list): List of node names to include in the tree.

    Returns:
        nx.DiGraph: A directed tree derived from the graph.
    """
    # Create a subgraph with only the specified nodes
    subgraph = graph.subgraph(node_list)
    
    # Initialize an empty directed graph for the tree
    tree = nx.DiGraph()
    
    # Perform BFS from the root node
    for parent, child in nx.bfs_edges(subgraph, root):
        tree.add_edge(parent, child)
    
    return tree

def extract_node_names(tree_signature):
    """
    Extracts all node names from a tree signature.

    Parameters:
        tree_signature (dict): The tree signature in nested dictionary format.

    Returns:
        list: A list of all node names in the tree.
    """
    nodes = []

    def traverse(tree):
        if isinstance(tree, dict):
            for key, value in tree.items():
                nodes.append(key)  # Add the key (node name)
                traverse(value)    # Recursively traverse the value
        elif isinstance(tree, set):
            nodes.extend(tree)  # Add all elements in the set

    traverse(tree_signature)
    return nodes

import networkx as nx

def derive_tree_signature(tree):
    def find_root(tree):
        """
        Finds the root of a directed tree.

        Parameters:
            tree (nx.DiGraph): The input directed tree.

        Returns:
            str: The root node of the tree.
        """
        for node in tree.nodes:
            if tree.in_degree(node) == 0:  # No incoming edges
                return node
        return None  # No root found (e.g., cyclic graph)

    """
    Derives the tree signature from a NetworkX tree.

    Parameters:
        tree (nx.DiGraph or nx.Graph): The input tree.
        root (str): The root node of the tree.

    Returns:
        dict: The tree signature in nested dictionary format.
    """
    def build_signature(node):
        children = list(tree.successors(node))  # Get children of the node
        if not children:
            return {}  # Leaf node, return empty dictionary
        signature = {}
        for child in children:
            signature[child] = build_signature(child)
        return signature

    root = find_root(tree)
    return {root: build_signature(root)}

def reroot(coll,newRoot,domain):
    node_names = extract_node_names(coll)

    if(len(node_names) == 1):
        return coll
    else:
        tree = derive_tree_from_graph(build_graph(domain), newRoot, node_names)
        return derive_tree_signature(tree)
    
def getCardOfAttr(domain, e, a):
    return domain["entities"][e]["attr"][a]["card"]



def firestoreStringSize(value):
    """Dimensione di una stringa Firestore: UTF-8 + 1 byte."""
    return len(str(value).encode("utf-8")) + 1


def firestoreValueSize(pm, a_val):
    """Dimensione media di un singolo valore Firestore."""
    value_type = a_val["type"]
    value_len = a_val["len"]

    size = value_len * pm[value_type]

    if value_type == "str":
        size += 1

    return size


def attSize(pm, a_key, a_val, n):
    """
    Dimensione di un attributo secondo le regole Firestore.
    Mantiene la struttura della formula CM2.
    """
    field_name_size = firestoreStringSize(a_key)
    value_size = firestoreValueSize(pm, a_val)

    return field_name_size + n * value_size


# ---------------------------------------------------------------------------
# STORAGE FIRESTORE (Standard edition)
#
# Regole ufficiali (docs "Storage size calculations"):
#   stringa            = byte UTF-8 + 1          (anche nomi di campo e ID)
#   numero / timestamp = 8     booleano = 1
#   mappa              = come un documento (somma di nome campo + valore dei sottocampi)
#   array              = somma dei valori
#   nome documento     = (collection ID + 1) + (document ID + 1) + 16
#   documento          = nome documento + campi (nome + valore) + 32
#   index entry singola    = nome doc + nome campo + valore + 32
#   index entry composita  = nome doc + valori (senza nomi di campo) + 32
#   i valori indicizzati sono troncati a 1500 byte
#
# Indici automatici (doc "Index types"):
#   campo scalare : 1 entry ASC + 1 entry DESC
#   array         : 1 ASC + 1 DESC sull'array intero + 1 array-contains per elemento
#   mappa         : 1 ASC + 1 DESC sulla mappa intera + ricorsione sui sottocampi
#   esenzione su un campo mappa/array => vale anche per i sottocampi
# ---------------------------------------------------------------------------

INDEX_VALUE_MAX_BYTES = 1500

# Byte aggiunti per ogni mappa (anche gli elementi di un array di mappe).
# 0 = la mappa pesa solo la somma dei suoi campi; 32 = trattata come un documento.
MAP_OVERHEAD_BYTES = 0


def resolveAttr(domain, e, a):
    """Se l'attributo e' una chiave esterna, restituisce l'attributo referenziato
    (tipo e lunghezza del valore sono quelli della chiave primaria di destinazione)."""
    att = domain["entities"][e]["attr"][a]
    if att.get("fk"):
        for r in domain["relationships"].values():
            if r["to"] == e and r["toAtt"] == a:
                return domain["entities"][r["from"]]["attr"][r["fromAtt"]]
    return att


def _distinctListLen(domain, e_orig, e_att, a, n_inst):
    """Elementi di una lista piatta di (e_att, a) a partire da n_inst istanze."""
    card_a = domain["entities"][e_att]["attr"][a]["card"]
    if card_a >= domain["entities"][e_att]["card"]:
        return n_inst                                   # attributo univoco: nessun duplicato
    return cardenas_function(n_inst, card_a)            # attributo con pochi valori distinti


def buildEntityFields(domain, pm, c, e, is_root, nestedAttrs):
    """
    Costruisce l'albero dei campi reali del documento (o della mappa) dell'entita' e.
    Nodi:
      scalar    {"name","kind","value"}
      array     {"name","kind","count","elem"}              (lista piatta di scalari)
      map       {"name","kind","children"}
      array_map {"name","kind","count","children"}
    """
    fields = {}
    for a in domain["entities"][e]["attr"]:
        name = ATTR_NAMES.get((e, a), a)
        fields[name] = {"name": name, "kind": "scalar",
                        "value": firestoreValueSize(pm, resolveAttr(domain, e, a))}

    if not is_root and pm.get("nested_id", True):  # le entita' annidate portano anche il loro _id (ObjectId)
        fields["_id"] = {"name": "_id", "kind": "scalar",
                         "value": firestoreValueSize(pm, {"type": "str", "len": pm.get("doc_id_len", DOC_ID_LEN)})}

    for e_n in (get_children_of_e_in_c(e, c[1]) or []):
        key = NESTED_NAMES[e_n]
        children = list(buildEntityFields(domain, pm, c, e_n, False, nestedAttrs).values())
        directions = [d for _, d in find_relationship_path(domain, e, e_n)]
        if "to-many" in directions:
            fields[key] = {"name": key, "kind": "array_map",
                           "count": relInst(domain, 1, e, e_n), "children": children}
        else:
            fields[key] = {"name": key, "kind": "map", "children": children}

    if is_root:      # liste piatte per indicizzare gli attributi annidati
        for (e_att, a) in nestedAttrs:
            name = LIST_NAMES.get((e_att, a), "list" + a[0].upper() + a[1:])
            n_inst = relInst(domain, 1, e, e_att)
            count = _distinctListLen(domain, e, e_att, a, n_inst) if pm.get("list_distinct", True) else n_inst
            fields[name] = {"name": name, "kind": "array", "count": count,
                            "elem": firestoreValueSize(pm, resolveAttr(domain, e_att, a))}
    return fields


def buildDocFields(domain, pm, c, indexes):
    nested = (indexes or {}).get(c[0], {}).get("nestedAttrs", [])
    return list(buildEntityFields(domain, pm, c, getRootOfColl(c[1]), True, nested).values())


def nodeValueSize(n):
    """Dimensione del solo valore del nodo (senza il nome del campo)."""
    if n["kind"] == "scalar":
        return n["value"]
    if n["kind"] == "array":
        return n["count"] * n["elem"]
    inner = sum(nodeSize(ch) for ch in n["children"]) + MAP_OVERHEAD_BYTES
    return inner * n["count"] if n["kind"] == "array_map" else inner


def nodeSize(n):
    """Nome del campo + valore."""
    return firestoreStringSize(n["name"]) + nodeValueSize(n)


def getSingleDocSpace(domain, pm, c, indexes, log=False):
    nodes = buildDocFields(domain, pm, c, indexes)
    name_size = firestoreDocumentNameSize(domain, pm, c)
    fields_size = sum(nodeSize(n) for n in nodes)
    if log:
        print(f"{c[0]}: nome doc {name_size} + campi {fields_size:.1f} + 32")
        _printNodes(nodes)
    return name_size + fields_size + pm.get("docOverhead", 32)


def _printNodes(nodes, indent=0):
    for n in nodes:
        extra = f" x{n['count']:.2f}" if "count" in n else ""
        print(f"{' ' * indent}{n['name']} [{n['kind']}{extra}] = {nodeSize(n):.1f} B")
        if "children" in n:
            _printNodes(n["children"], indent + 2)


def getDocSpace(domain, pm, c, indexes, log=False):
    cr = getRootOfColl(c[1])
    return getSingleDocSpace(domain, pm, c, indexes, log=log) * domain["entities"][cr]["card"]


def _isExempt(path, exemptions):
    return any(path == x or path.startswith(x + ".") for x in exemptions)


def getSingleFieldIndexRows(domain, pm, c, indexes):
    """Indici automatici (meno le esenzioni). Righe: (etichetta, entry per doc, byte per entry)."""
    nodes = buildDocFields(domain, pm, c, indexes)
    docname = firestoreDocumentNameSize(domain, pm, c)
    exemptions = (indexes or {}).get(c[0], {}).get("exemptions", [])
    cap = lambda v: min(v, INDEX_VALUE_MAX_BYTES)
    ix_overhead = pm.get("index_entry_overhead", 32)   # 32 = valore ufficiale; 64 = calibrato sul database reale
    rows = []

    def entry(path, value):          # una index entry a campo singolo
        return docname + firestoreStringSize(path) + cap(value) + ix_overhead

    def walk(nodes, prefix):
        for n in nodes:
            path = prefix + n["name"]
            if _isExempt(path, exemptions):
                continue
            if n["kind"] == "scalar":
                rows.append((f"{path} ASC+DESC", 2, entry(path, n["value"])))
            elif n["kind"] == "array":
                rows.append((f"{path} ASC+DESC (array intero)", 2, entry(path, nodeValueSize(n))))
                rows.append((f"{path} array-contains", n["count"], entry(path, n["elem"])))
            elif n["kind"] == "map":
                rows.append((f"{path} ASC+DESC (mappa intera)", 2, entry(path, nodeValueSize(n))))
                walk(n["children"], path + ".")
            else:  # array_map: array intero + un array-contains per elemento (mappa); sottocampi non indicizzati
                elem = sum(nodeSize(ch) for ch in n["children"]) + MAP_OVERHEAD_BYTES
                rows.append((f"{path} ASC+DESC (array intero)", 2, entry(path, nodeValueSize(n))))
                rows.append((f"{path} array-contains", n["count"], entry(path, elem)))

    walk(nodes, "")
    return rows


def _findNode(nodes, path):
    cur, node = nodes, None
    for part in path.split("."):
        node = next((n for n in cur if n["name"] == part), None)
        if node is None:
            raise KeyError(f"Campo '{path}' non trovato nel documento")
        cur = node.get("children", [])
    return node


def getCompositeIndexRows(domain, pm, c, indexes):
    """Indici compositi manuali. Righe: (etichetta, entry per doc, byte per entry)."""
    nodes = buildDocFields(domain, pm, c, indexes)
    docname = firestoreDocumentNameSize(domain, pm, c)
    rows = []
    for ix in (indexes or {}).get(c[0], {}).get("composite", []):
        values, n_entries = 0, 1
        for path, mode in ix:
            node = _findNode(nodes, path)
            if mode == "AC":                      # una entry per elemento dell'array
                values += min(node["elem"], INDEX_VALUE_MAX_BYTES)
                n_entries *= node["count"]
            else:
                values += min(nodeValueSize(node), INDEX_VALUE_MAX_BYTES)
        label = ", ".join(f"{p} {m}" for p, m in ix)
        rows.append((f"COMPOSITO ({label})", n_entries, docname + values + pm.get("index_entry_overhead", 32)))
    return rows


def getIxBreakdown(domain, pm, c, indexes):
    cr = getRootOfColl(c[1])
    card = domain["entities"][cr]["card"]
    rows = getSingleFieldIndexRows(domain, pm, c, indexes) + getCompositeIndexRows(domain, pm, c, indexes)
    return [(lbl, n, size, n * size * card) for (lbl, n, size) in rows]


def getIxSpace(domain, pm, c, indexes, log=False):
    rows = getIxBreakdown(domain, pm, c, indexes)
    if log:
        print(f"** COLLECTION {c[0]}\nindice\tentry/doc\tbyte/entry\ttotale")
        for lbl, n, size, tot in rows:
            print(f"{lbl}\t{n:.2f}\t{size:.1f}\t{pretty_size(tot)}")
    return sum(r[3] for r in rows)


def getSingleIxSpace(domain, pm, c, ix, log=False):
    """
    Stima lo spazio occupato da un indice Firestore.

    Assunzioni:
    - Indice con ambito collection.
    - Una entry per documento.
    - Tutti i documenti contengono gli attributi indicizzati.
    - Collezioni top-level: nessun parent document.
    """

    root = getRootOfColl(c[1])

    # Dimensione del nome del documento Firestore.
    doc_name_size = firestoreDocumentNameSize(domain, pm, c)

    # Dimensione dei valori degli attributi indicizzati.
    indexed_values_size = 0

    for na in ix:
        a = domain["entities"][na[0]]["attr"][na[1]]
        indexed_values_size += firestoreValueSize(pm, a)

    # Gli indici a campo singolo includono anche il nome del campo.
    # Gli indici composti non lo includono.
    field_names_size = 0

    if len(ix) == 1:
        field_names_size = firestoreStringSize(ix[0][1])

    # Overhead Firestore per ogni index entry.
    index_overhead = 32

    # Per una collezione top-level non c'è un documento padre.
    parent_doc_name_size = 0

    singleEntrySpace = (
        doc_name_size
        + parent_doc_name_size
        + field_names_size
        + indexed_values_size
        + index_overhead
    )

    # Firestore genera una entry per documento (ipotesi di supporto massimo).
    cardIx = domain["entities"][root]["card"]

    ixSpace = singleEntrySpace * cardIx

    if log:
        print(
            f", space = {singleEntrySpace} * {cardIx} "
            f"= {ixSpace}"
        )

    # Manteniamo il formato restituito dalla funzione originale.
    return (singleEntrySpace, ixSpace, 1)


'''
MONETARY COST FUNCTIONS
'''


def monetaryCostApW(pm, queries_scale, ap, freq, docsize, k_dw):
    return queries_scale * freq * max(
        pm["min_qw"], 
        k_dw(ap["n_doc"], docsize)
    )
def monetaryCostApR(pm, queries_scale, ap, freq, entrysize, docsize, k_ir, k_dr):
    return queries_scale * freq * max(
        pm["min_qr"], 
        k_ir(ap["n_ix"], entrysize) + k_dr(ap["n_doc"], docsize)
    )
def monetaryCostColl(colsize, ixsize, k_s):
    return k_s(colsize + ixsize)

def getIxType(domain, pm, ap):
    (_, _, ppe) = getSingleIxSpace(domain, pm, ("name", ap["c"]), ap["ix"])
    return "unique" if ppe==1 else "secondary"

def calculateApCost(domain, pm, queries_scale, indexes, qp, ap, k_ir, k_dr, k_dw):
    (entrysize, _, _) = getSingleIxSpace(domain, pm, ("name", ap["c"]), ap["ix"])
    docsize = getSingleDocSpace(domain, pm, ("name", ap["c"]), indexes)

    if(qp["type"]=="r"):
        ap["cost"] = monetaryCostApR(pm, queries_scale, ap, qp["freq"], entrysize, docsize, k_ir, k_dr)
    else:
        ap["cost"] = monetaryCostApW(pm, queries_scale, ap, qp["freq"], docsize, k_dw)

    return ap["cost"]





def getColName(cols, structure):
    return [k for k,v in cols.items() if v==structure][0]

def getQueryPaperName(qp_name):
    mapping = {
        "qp_e1_or_f1": "Q1",
        "qp_e1_or_f2": "Q2",
        "qp_e3_cu_f1": "Q3",
        "qp_e3_cu_f2": "Q4",
        "qp_e3_cu_f3": "Q5",
        "qp_e3_cr_f1": "Q6",
        "qp_e3_cr_f2": "Q7",
        "qp_e3_cr_f3": "Q8",
        "qp_e7_it_f1": "Q9",
        "qp_e7_it_f2": "Q10",
        "qp_e7_it_f3": "Q11",
        "qp_e7_pr_f1": "Q12",
        "qp_e7_pr_f2": "Q13",
        "qp_e7_pr_f3": "Q14",
        "qp_e7_ct_f1": "Q15",
        "qp_e7_ct_f2": "Q16",
        "qp_e7_ct_f3": "Q17",
        "qp_u1_or": "Q18",
    }
    return mapping.get(qp_name[0:(len(qp_name)-3)], qp_name)