"""Valida a referência contra o esquema CFF 1.2.0, gera metadados de pré-depósito."""

import jsonschema, yaml, hashlib, sys, json
from pathlib import Path
from reconstruir import ROOT, OUT, read, check, save, sha

r = read(ROOT / "release.json")
cff = yaml.load((ROOT / "CITATION.cff").read_text(), Loader=yaml.BaseLoader)
cff["references"][0]["year"] = int(cff["references"][0]["year"])
jsonschema.validate(
    cff, read(Path(sys.argv[1])), format_checker=jsonschema.FormatChecker()
)
check(
    cff["references"][0]["version"] == r["version"]
    and sha((ROOT / r["file"]).read_bytes()) == r["sha256"],
    "versão da base",
)
bib = (OUT / "iveem.bib").read_text()
files = []
for doc, kind in zip([cff, cff["references"][0]], ["Software", "Dataset"]):
    check(doc["version"] in bib and "doi =" not in bib.lower(), "BibLaTeX")
    person = doc["authors"][0]
    author = {
        "name": person["family-names"] + ", " + person["given-names"],
        "nameType": "Personal",
        "nameIdentifiers": [
            {
                "nameIdentifier": person["orcid"],
                "nameIdentifierScheme": "ORCID",
                "schemeUri": "https://orcid.org/",
            }
        ],
    }
    data = {
        "titles": [{"title": doc["title"], "lang": "pt-BR"}],
        "creators": [author],
        "publicationYear": 2026,
        "publisher": "Lucas Luft",
        "language": "pt-BR",
        "version": doc["version"],
        "types": {"resourceTypeGeneral": kind},
        "url": doc["url"],
    }
    if kind == "Dataset":
        data["rightsList"] = [
            {
                "rights": "Licença de acesso e uso dos resultados agregados do IVEEM Paraná",
                "rightsUri": "https://iveem.com.br/licenca-dados-v1.html",
            }
        ]
    else:
        data["alternateIdentifiers"] = [
            {
                "alternateIdentifierType": "URL",
                "alternateIdentifier": cff["repository-code"]
                + "/tree/v"
                + doc["version"],
            }
        ]
    files.append(data)
save(
    OUT / "07-pre-deposito.json",
    {
        "status": "rascunho sem DOI reservado ou registrado",
        "schema_CFF_verificado": sha(Path(sys.argv[1]).read_bytes()),
        "registros": files,
    },
)
print("CFF, versão, hash e vínculo com as referências conferidos.")
