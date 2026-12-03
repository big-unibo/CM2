collections_paper = {
    "c_alpha_1": {"Cu": {"Or": {"Cr", "Py"}}},
    "c_alpha_2": {"Pr": {"It", "Su"}},          
    "c_alpha_3": {"Ct": None},                  

    "c_beta_1": {"Or": {"Cu", "It", "Py"}},     
    "c_beta_2": {"It": {"Or": {"Cu", "Py"}}},   
    "c_beta_3": {"Cr": None},                   
    "c_beta_4": {"Pr": {"Ct"}},                 
    "c_beta_5": {"Su": None},                   
}

collections_paper_ex = {
    "c_paper_ex_1": {"Cu": {"Or"}},
    "c_paper_ex_2": {"Ct": {"Pr": {"It", "Su"}}},
}


indexes_paper_ex = {
    "c_paper_ex_1": {
        "IX": [
            # [('Cu', 'idC')],
            [('Cu', 'country'), ('Or', 'date')],
            [('Or', 'idO')],
        ],
        "nestedAttrs": [
            ('Or', 'idO'),
        ]
    },
    "c_paper_ex_2": {
        "IX": [
             [('It', 'idO'), ('Su', 'name')],
        ],
        "nestedAttrs": [
            ('It', 'idO'),
            ('Su', 'name')
        ]
    },
}


indexes_paper = {
    "c_alpha_1": {
        "IX": [
            [('Or', 'idO')],
            [('Cu', 'idC')], #PK
            [('Or', 'date')],
            [('Cu', 'country'), ('Or', 'idO')],
            [('Cu', 'country')],
            [('Cr', 'name')],
            [('Cr', 'idR')],
            [('Cr', 'name'), ('Cu', 'country')],
            [('Cu', 'country'), ('Cr', 'name')],
            [('Cu', 'country'), ('Or', 'date')]],
        "nestedAttrs": [
            ("Or","date"),
            ('Or', 'idO'),
            ('Cr', 'name'),
            ('Cr', 'idR'),
        ],
    },
    "c_alpha_2": {
        "IX": [
            [('Pr', 'price'), ('Su', 'name')],
            [('It', 'quantity')],
            [('Pr', 'idP')], #PK
            [('It', 'idI')],
            [('Pr', 'idT')],
            [('Pr', 'price')]],
        "nestedAttrs": [
            ("It","quantity"),
            ("It","idI")
        ],
    },
    "c_alpha_3": {
        "IX": [
            [('Ct', 'idT')], #PK
            [('Ct', 'description')]],
        "nestedAttrs": [],
    },
    "c_beta_1": {
        "IX": [
            [('Cu', 'country'), ('It', 'idP')],
            [('It', 'quantity')],
            [('It', 'quantity'), ('Cu', 'country')],
            [('Or', 'idO')],#PK
            [('Cu', 'idC')],
            [('Or', 'date')],
            [('Cu', 'country'), ('Or', 'idR')],
            [('Cu', 'country')],
            [('It', 'idI')],
            [('It', 'idP')],
            [('Or', 'idR')]],
        "nestedAttrs": [
            ('It', 'quantity'),
            ('It', 'idP'),
            ('It', 'idI')
        ],
    },
    "c_beta_2": {
        "IX": [
            [('Cu', 'country'), ('It', 'idP')],
            [('It', 'quantity')],
            [('It', 'quantity'), ('Cu', 'country')],
            [('Or', 'idO')],
            [('Cu', 'idC')],
            [('Or', 'date')],
            [('Cu', 'country'), ('Or', 'idR')],
            [('Cu', 'country')],
            [('It', 'idI')],#PK
            [('It', 'idP')],
            [('Or', 'idR')]],
        "nestedAttrs": [],
    },
    "c_beta_3": {
        "IX": [
            [('Cr', 'name'), ('Cr', 'idR')],
            [('Cr', 'name')],
            [('Cr', 'idR')]#PK
        ],
        "nestedAttrs": [],
    },
    "c_beta_4": {
        "IX": [
            [('Ct', 'idT')],
            [('Pr', 'price')],
            [('Ct', 'description')],
            [('Pr', 'idP')]#PK
        ],
        "nestedAttrs": [],
    },
    "c_beta_5": {
        "IX": [
            [('Su', 'name'), ('Su', 'idS')], 
            [('Su', 'idS')]#PK
        ],
        "nestedAttrs": [],
    },
    
}

qps_paper_ex = {
    "qp_paper_r": {"freq": 1000000, "type": "r", "aps": [
        { "c": collections_paper_ex["c_paper_ex_1"], "r": None, "sp": [["Cu","idC",1],], "jp": None },
        { "c": collections_paper_ex["c_paper_ex_2"], "r": "consists_of", "sp": [["Su","name",5],], "jp": [["Or","idO"],["It","idO"]] },
    ]},
    "qp_paper_w": {"freq": 100000, "type": "w", "aps": [
        { "c": collections_paper_ex["c_paper_ex_1"], "r": None, "sp": [["Or","idO",1],], "jp": None },
    ]},
}
# "qp_E1: Or
qps_paper = {
    "qp_e1_or_f1_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Or","idO",1],], "jp": None },
    ]},
    "qp_e1_or_f1_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["Or","idO",1],], "jp": None },
    ]},
    "qp_e1_or_f1_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["Or","idO",1],], "jp": None },
    ]},

    "qp_e1_or_f2_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Or","date",3],], "jp": None },
    ]},
    "qp_e1_or_f2_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["Or","date",3],], "jp": None },
    ]},
    "qp_e1_or_f2_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["Or","date",3],], "jp": None },
    ]},

    # "qp_E3: Cu > Or > Cr 

    "qp_e3_cu_f1_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Cu","idC",1],], "jp": None },
    ]},
    "qp_e3_cu_f1_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["Cu","idC",1],], "jp": None },
        { "c": collections_paper["c_beta_3"], "r": "delivers", "sp": [], "jp": [["Or","idR"],["Cr","idR"]] },
    ]},
    "qp_e3_cu_f1_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["Cu","idC",1],], "jp": None },
        { "c": collections_paper["c_beta_3"], "r": "delivers", "sp": [], "jp": [["Or","idR"],["Cr","idR"]] },
    ]},

    "qp_e3_cu_f2_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Cu","country",10],], "jp": None }, 
    ]},
    "qp_e3_cu_f2_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["Cu","country",10],], "jp": None },
        { "c": collections_paper["c_beta_3"], "r": "delivers", "sp": [], "jp": [["Or","idR"],["Cr","idR"]] },
    ]},
    "qp_e3_cu_f2_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["Cu","country",10],], "jp": None },
        { "c": collections_paper["c_beta_3"], "r": "delivers", "sp": [], "jp": [["Or","idR"],["Cr","idR"]] },
    ]},


    "qp_e3_cu_f3_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Cu","country",10],["Cr","name",10],], "jp": None },
    ]},
    "qp_e3_cu_f3_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["Cu","country",10],], "jp": None },
        { "c": collections_paper["c_beta_3"], "r": "delivers", "sp": [["Cr","name",10],], "jp": [["Or","idR"],["Cr","idR"]] },
    ]},
    "qp_e3_cu_f3_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["Cu","country",10],], "jp": None },
        { "c": collections_paper["c_beta_3"], "r": "delivers", "sp": [["Cr","name",10],], "jp": [["Or","idR"],["Cr","idR"]] },
    ]},


    # "qp_E3: Cr > Or > Cu

    "qp_e3_cr_f1_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Cr","idR",1],], "jp": None },
    ]},
    "qp_e3_cr_f1_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_3"], "r": None, "sp": [["Cr","idR",1],], "jp": None },
        { "c": collections_paper["c_beta_1"], "r": "delivers", "sp": [], "jp": [["Cr","idR"],["Or","idR"]] },
    ]},
    "qp_e3_cr_f1_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_3"], "r": None, "sp": [["Cr","idR",1],], "jp": None },
        { "c": collections_paper["c_beta_2"], "r": "delivers", "sp": [], "jp": [["Cr","idR"],["Or","idR"]] },
    ]},

    "qp_e3_cr_f2_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Cr","name",2],], "jp": None },
    ]},
    "qp_e3_cr_f2_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_3"], "r": None, "sp": [["Cr","name",2],], "jp": None },
        { "c": collections_paper["c_beta_1"], "r": "delivers", "sp": [], "jp": [["Cr","idR"],["Or","idR"]] },
    ]},
    "qp_e3_cr_f2_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_3"], "r": None, "sp": [["Cr","name",2],], "jp": None },
        { "c": collections_paper["c_beta_2"], "r": "delivers", "sp": [], "jp": [["Cr","idR"],["Or","idR"]] },
    ]},

    "qp_e3_cr_f3_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Cr","name",2],["Cu","country",30],], "jp": None },
    ]},
    "qp_e3_cr_f3_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_3"], "r": None, "sp": [["Cr","name",2],], "jp": None },
        { "c": collections_paper["c_beta_1"], "r": "delivers", "sp": [["Cu","country",30],], "jp": [["Cr","idR"],["Or","idR"]] },
    ]},
    "qp_e3_cr_f3_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_3"], "r": None, "sp": [["Cr","name",2],], "jp": None },
        { "c": collections_paper["c_beta_2"], "r": "delivers", "sp": [["Cu","country",30],], "jp": [["Cr","idR"],["Or","idR"]] },
    ]},


    # "qp_E7: It > (Or > (Py, Cu), Pr > (Ct, Su))

    # f1: It,idI,1
    "qp_e7_it_f1_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_2"], "r": None, "sp": [["It","idI",1]], "jp": None },
        { "c": collections_paper["c_alpha_3"], "r": "catalogues", "sp": [], "jp": [["Pr","idT"],["Ct","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_it_f1_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["It","idI",1]], "jp": None },
        { "c": collections_paper["c_beta_4"], "r": "references", "sp": [], "jp": [["It","idP"],["Pr","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},
    "qp_e7_it_f1_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["It","idI",1]], "jp": None },
        { "c": collections_paper["c_beta_4"], "r": "references", "sp": [], "jp": [["It","idP"],["Pr","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},

    # f2: It,quantity,10
    "qp_e7_it_f2_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_2"], "r": None, "sp": [["It","quantity",10]], "jp": None },
        { "c": collections_paper["c_alpha_3"], "r": "catalogues", "sp": [], "jp": [["Pr","idT"],["Ct","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_it_f2_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["It","quantity",10]], "jp": None },
        { "c": collections_paper["c_beta_4"], "r": "references", "sp": [], "jp": [["It","idP"],["Pr","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},
    "qp_e7_it_f2_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["It","quantity",10]], "jp": None },
        { "c": collections_paper["c_beta_4"], "r": "references", "sp": [], "jp": [["It","idP"],["Pr","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},

    # f3: It,quantity,10 Cu,country,2
    "qp_e7_it_f3_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_2"], "r": None, "sp": [["It","quantity",10]], "jp": None },
        { "c": collections_paper["c_alpha_3"], "r": "catalogues", "sp": [], "jp": [["Pr","idT"],["Ct","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [["Cu","country",2]], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_it_f3_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["It","quantity",10],["Cu","country",2]], "jp": None },
        { "c": collections_paper["c_beta_4"], "r": "references", "sp": [], "jp": [["It","idP"],["Pr","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},
    "qp_e7_it_f3_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["It","quantity",10],["Cu","country",2]], "jp": None },
        { "c": collections_paper["c_beta_4"], "r": "references", "sp": [], "jp": [["It","idP"],["Pr","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},


    # "qp_E7: Pr > (It > Or > (Py, Cu), (Ct, Su))

    # f1: Pr,idP,1
    "qp_e7_pr_f1_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_2"], "r": None, "sp": [["Pr","idP",1]], "jp": None },
        { "c": collections_paper["c_alpha_3"], "r": "catalogues", "sp": [], "jp": [["Pr","idT"],["Ct","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_pr_f1_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Pr","idP",1]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_1"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},
    "qp_e7_pr_f1_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Pr","idP",1]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_2"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},

    # f2: Pr,price,10
    "qp_e7_pr_f2_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_2"], "r": None, "sp": [["Pr","price",10]], "jp": None },
        { "c": collections_paper["c_alpha_3"], "r": "catalogues", "sp": [], "jp": [["Pr","idT"],["Ct","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_pr_f2_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Pr","price",10]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_1"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},
    "qp_e7_pr_f2_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Pr","price",10]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_2"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},

    #f3: Pr,price,50 Su,name,10
    "qp_e7_pr_f3_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_2"], "r": None, "sp": [["Pr","price",50],["Su","name",10]], "jp": None },
        { "c": collections_paper["c_alpha_3"], "r": "catalogues", "sp": [], "jp": [["Pr","idT"],["Ct","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_pr_f3_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Pr","price",50]], "jp": None },
        { "c": collections_paper["c_beta_1"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [["Su","name",10]], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},
    "qp_e7_pr_f3_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Pr","price",50]], "jp": None },
        { "c": collections_paper["c_beta_2"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [["Su","name",10]], "jp": [["Pr","idS"],["Su","idS"]] },
    ]},

    # "qp_E7: Ct > Pr > (It > Or > (Py, Cu), Su)

    # f1: Ct,idC,1
    "qp_e7_ct_f1_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_3"], "r": None, "sp": [["Ct","idT",1]], "jp": None },
        { "c": collections_paper["c_alpha_2"], "r": "catalogues", "sp": [], "jp": [["Ct","idT"],["Pr","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_ct_f1_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Ct","idT",1]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_1"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},
    "qp_e7_ct_f1_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Ct","idT",1]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_2"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},

    # f2: Ct,description,2
    "qp_e7_ct_f2_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_3"], "r": None, "sp": [["Ct","description",2]], "jp": None },
        { "c": collections_paper["c_alpha_2"], "r": "catalogues", "sp": [], "jp": [["Ct","idT"],["Pr","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_ct_f2_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Ct","description",2]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_1"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},
    "qp_e7_ct_f2_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Ct","description",2]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_2"], "r": "references", "sp": [], "jp": [["Pr","idP"],["It","idP"]] },
    ]},

    # f3: Ct,description,2 Cu,country,2
    "qp_e7_ct_f3_a1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_alpha_3"], "r": None, "sp": [["Ct","description",2]], "jp": None },
        { "c": collections_paper["c_alpha_2"], "r": "catalogues", "sp": [], "jp": [["Ct","idT"],["Pr","idT"]] },
        { "c": collections_paper["c_alpha_1"], "r": "consists_of", "sp": [["Cu","country",2]], "jp": [["It","idO"],["Or","idO"]] },
    ]},
    "qp_e7_ct_f3_b1": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Ct","description",2]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_1"], "r": "references", "sp": [["Cu","country",2]], "jp": [["Pr","idP"],["It","idP"]] },
    ]},
    "qp_e7_ct_f3_b2": {"freq": 1, "type": "r", "aps": [
        { "c": collections_paper["c_beta_4"], "r": None, "sp": [["Ct","description",2]], "jp": None },
        { "c": collections_paper["c_beta_5"], "r": "furnishes", "sp": [], "jp": [["Pr","idS"],["Su","idS"]] },
        { "c": collections_paper["c_beta_2"], "r": "references", "sp": [["Cu","country",2]], "jp": [["Pr","idP"],["It","idP"]] },
    ]},

    # u1: Or,idO,1
    "qp_u1_or_a1": {"freq": 1, "type": "w", "aps": [
        { "c": collections_paper["c_alpha_1"], "r": None, "sp": [["Or","idO",1]], "jp": None }]},
    "qp_u1_or_b1": {"freq": 1, "type": "w", "aps": [
        { "c": collections_paper["c_beta_1"], "r": None, "sp": [["Or","idO",1]], "jp": None },
    ]},
    "qp_u1_or_b2": {"freq": 1, "type": "w", "aps": [
        { "c": collections_paper["c_beta_2"], "r": None, "sp": [["Or","idO",1]], "jp": None },
    ]},
        
}