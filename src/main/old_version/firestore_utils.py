import math
import networkx as nx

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
    Stima la dimensione del nome del documento Firestore.
    Ipotesi: document ID derivato dalla chiave primaria.
    """
    root = getRootOfColl(c[1])

    pk_name = getPkOfEntity(domain, root)
    pk = domain["entities"][root]["attr"][pk_name]

    collection_id_size = firestoreStringSize(c[0])

    # Stima della lunghezza media dell'ID stringa.
    # Può essere sovrascritta con pm["doc_id_avg_bytes"].
    doc_id_size = pm.get(
        "doc_id_avg_bytes",
        {}
    ).get(c[0], pk["len"] + 1)

    return collection_id_size + doc_id_size + 16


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
    
def serialize_value(val):
    return val*0.5

def compress_list(val):
    return val*0.5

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


def getDocSpaceForEntity(domain, pm, c, e, n, indexes, key_prefix="", log=False):
    docSize = 0
    # if(log): 
    #     print(f"getDocSpace {e} {n}")
    for a in domain["entities"][e]["attr"].keys():
        docSize += attSize(pm, key_prefix+a, domain["entities"][e]["attr"][a], 1)
        if(log): 
            printn = 1 if e==getRootOfColl(c[1]) else n
            print(f"{a}\t{printn}\t{len(key_prefix+a)*pm['str']}\t{domain['entities'][e]['attr'][a]['len']*pm[domain['entities'][e]['attr'][a]['type']]}\t1")

    if get_children_of_e_in_c(e, c[1]):
        for e_nested in get_children_of_e_in_c(e, c[1]):
            # if(log): 
            #     print(f"{e_nested} {relInst(domain, 1, e, e_nested)}")
            size = getDocSpaceForEntity(domain, pm, c, e_nested, math.ceil(relInst(domain, 1, e, e_nested)), indexes, domain["entities"][e_nested]["name"], log)
            docSize += size
            # if(log): 
            #     print(f"extend to {math.ceil(relInst(domain, 1, e, e_nested))} instances of {e_nested}: {size}")

    if e == getRootOfColl(c[1]):
        docSize += pm["docOverhead"]
        docSize += firestoreDocumentNameSize(domain, pm, c)
        docSizeMainAttr = docSize
        # Create fields for indexes on nested attributes
        if indexes is not None and c[0] in indexes:
            for na in indexes[c[0]]["nestedAttrs"]:
                a = domain["entities"][na[0]]["attr"][na[1]]
                nr = math.ceil(relInst(domain, 1, e, na[0]))
                docSize += attSize(pm, key_prefix+"list"+na[1], a, nr)
                if(log):
                    print(f"{'list' + na[1]}\t{nr}\t{len(key_prefix+'list' + na[1])}\t{(int)((attSize(pm, key_prefix+'list' + na[1], a, nr) - len(key_prefix+'list' + na[1])) / nr)}\t{nr}")
        return docSize * n
        #         docSize += compress_list(attSize(pm, key_prefix+"list"+na[1], a, nr))
        #         if(log):
        #             print(f"{'list' + na[1]}\t1\t{len(key_prefix+'list' + na[1])}\t{(int)((attSize(pm, key_prefix+'list' + na[1], a, nr) - len(key_prefix+'list' + na[1])) / nr)}\t{nr}")
        # # docSizeExtraAttr = docSize - docSizeMainAttr
        # # if(log): 
        # #     print(f"** Doc size {e} is {docSize} ({docSizeMainAttr}+{docSizeExtraAttr}), given {n} it totals to {docSize * n}")    
        # # return (docSize * n, docSizeMainAttr * n, docSizeExtraAttr * n, docSize, docSizeMainAttr, docSizeExtraAttr)
        # return serialize_value(docSize) * n
    else:
        return docSize * n

def getDocSpace(domain, pm, c, indexes, log=False):
    cr = getRootOfColl(c[1])
    return getSingleDocSpace(domain, pm, c, indexes, log=log) * domain["entities"][cr]["card"]

def getSingleDocSpace(domain, pm, c, indexes, log=False):
    return getDocSpaceForEntity(domain, pm, c, getRootOfColl(c[1]), 1, indexes, log=log)

def getIxSpace(domain, pm, c, indexes, log=False):
    totIxSpace = 0
    if(log): 
        print(f"** COLLECTION {c[0]}")
    for ix in indexes[c[0]]["IX"]:
        singleEntrySpace, ixSpace, _ = getSingleIxSpace(domain, pm, c, ix, log=log)

        # Indice singolo (un solo campo): raddoppio lo spazio.
        # Indice composto (più campi): lascio invariato.
        if len(ix) == 1:
            ixSpace *= 2

        totIxSpace += ixSpace
    return totIxSpace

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