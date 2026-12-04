#!/usr/bin/env python3
"""Valida os arquivos de dados, gera dados/indice.json e embute no index.html
o índice e a cópia offline da Região Norte. Uso: python3 ferramentas/montar.py"""
import json, re, sys, datetime, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
D = R / "dados"
ORDEM = ["norte", "nordeste", "centro-oeste", "sudeste", "sul"]
EMBUTIR = ["norte", "trf", "eleitoral"]
SEDES = {"TRF1": ("centro-oeste", "df-brasilia", "Brasília"), "TRF2": ("sudeste", "rj-riodejaneiro", "Rio de Janeiro"),
         "TRF3": ("sudeste", "sp-saopaulo", "São Paulo"), "TRF4": ("sul", "rs-portoalegre", "Porto Alegre"),
         "TRF5": ("nordeste", "pe-recife", "Recife"), "TRF6": ("sudeste", "mg-belohorizonte", "Belo Horizonte")}
erros = []
def data_ok(s):
    try: datetime.date.fromisoformat(s); return True
    except Exception: return False
regs = {}
for f in sorted(D.glob("*.json")):
    if f.name in ("indice.json", "nacional.json", "trf.json"): continue
    d = json.loads(f.read_text(encoding="utf-8"))
    rid = d.get("regiao")
    if rid != f.stem: erros.append(f"{f.name}: campo regiao difere do nome do arquivo")
    for k in ("nome", "atualizado_em", "tribunais", "locais"):
        if k not in d: erros.append(f"{f.name}: falta {k}")
    ids = set()
    for t, td in d.get("tribunais", {}).items():
        for k in td.get("dias", {}):
            if not data_ok(k): erros.append(f"{f.name}: data inválida {k} em {t}")
    for uf, sd in d.get("secoes", {}).items():
        for k in sd.get("dias", {}):
            if not data_ok(k): erros.append(f"{f.name}: data inválida {k} em seção {uf}")
    for l in d.get("locais", []):
        if l["id"] in ids: erros.append(f"{f.name}: id repetido {l['id']}")
        ids.add(l["id"])
        if l.get("trf") not in d.get("tribunais", {}): erros.append(f"{f.name}: {l['id']} sem tribunal {l.get('trf')}")
        for m, dd, n in l.get("fer", []) + l.get("conf", []):
            try: datetime.date(2024, m, dd)
            except Exception: erros.append(f"{f.name}: {l['id']} dia inválido {m}/{dd}")
        for k in l.get("dias", {}):
            if not data_ok(k): erros.append(f"{f.name}: {l['id']} data inválida {k}")
        for k, n in l.get("mov", []):
            if k not in ("cc", "asc", "scj", "penha"): erros.append(f"{f.name}: {l['id']} feriado móvel inválido {k}")
    regs[rid] = d
NAC = json.loads((D / "nacional.json").read_text(encoding="utf-8"))
for k in NAC.get("dias", {}):
    if not data_ok(k): erros.append(f"nacional.json: data inválida {k}")
for rid, d in regs.items():
    if d.get("nacional") != NAC:
        d["nacional"] = NAC
        (D / f"{rid}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
if erros:
    print("\n".join(erros)); sys.exit(1)
# 2º grau: um "local" por TRF, com os dados do tribunal e da cidade-sede (gerado a partir das regiões)
trf = {"regiao": "trf", "nome": "2º grau (TRFs)", "tribunais": {}, "secoes": {}, "locais": [], "avisos": [],
       "atualizado_em": max(regs[r]["atualizado_em"] for r, _, _ in SEDES.values()),
       "verificado_em": max(regs[r].get("verificado_em", "") for r, _, _ in SEDES.values()), "nacional": NAC}
for t, (rid, lid, cidade) in SEDES.items():
    rg = regs[rid]; l = dict(next(x for x in rg["locais"] if x["id"] == lid))
    l["id"] = t.lower(); l["nome"] = f"{t} · {cidade}/{l['uf']}"
    trf["tribunais"][t] = rg["tribunais"][t]
    if l["uf"] in rg.get("secoes", {}): trf["secoes"][l["uf"]] = rg["secoes"][l["uf"]]
    trf["locais"].append(l)
    trf["avisos"] += [a for a in rg.get("avisos", []) if a.get("trf") == t and a not in trf["avisos"]]
(D / "trf.json").write_text(json.dumps(trf, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
regs["trf"] = trf
indice = {
    "atualizado_em": max(r["atualizado_em"] for r in regs.values()),
    "verificado_em": max(r.get("verificado_em", r["atualizado_em"]) for r in regs.values()),
    "regioes": [{"id": i, "nome": regs[i]["nome"], "ufs": sorted({l["uf"] for l in regs[i]["locais"]}),
                 "locais": len(regs[i]["locais"]), "atualizado_em": regs[i]["atualizado_em"]}
                for i in ORDEM if i in regs],
    "outros": [i for i in ("trf", "eleitoral") if i in regs],
}
(D / "indice.json").write_text(json.dumps(indice, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
html = (R / "index.html").read_text(encoding="utf-8")
comp = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
html = re.sub(r"/\*INDICE\*/.*?/\*FIM_INDICE\*/", lambda m: "/*INDICE*/" + comp(indice) + "/*FIM_INDICE*/", html, flags=re.S)
html = re.sub(r"/\*EMBUTIDO\*/.*?/\*FIM_EMBUTIDO\*/", lambda m: "/*EMBUTIDO*/" + comp({i: regs[i] for i in EMBUTIR if i in regs}) + "/*FIM_EMBUTIDO*/", html, flags=re.S)
(R / "index.html").write_text(html, encoding="utf-8")
print(f"ok: {len(regs)} regiões, {sum(len(r['locais']) for r in regs.values())} locais")
