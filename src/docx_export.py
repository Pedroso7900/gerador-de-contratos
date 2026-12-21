import re
import uuid
from pathlib import Path
from tempfile import TemporaryDirectory

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml.ns import qn

from contracts import FIELDS, normalize
from pdf_export import convert

TOKEN = re.compile(r"\{\{\{\s*([^{}]+?)\s*\}\}\}")
KEYS = set(FIELDS) | {
    "registro",
    "caminhao",
    "modelo",
    "taxa_juros",
    "prazo_anos",
    "primeiro_pagamento",
}


def parts(doc):
    yield doc.element
    for rel in doc.part.rels.values():
        if rel.reltype in (RT.HEADER, RT.FOOTER):
            yield rel.target_part.element


def replace(doc, values=None):
    found = set()
    for part in parts(doc):
        for p in part.iter(qn("w:p")):
            nodes = [
                n for n in p.iter(qn("w:t")) if next(n.iterancestors(qn("w:p"))) is p
            ]
            original = "".join(n.text or "" for n in nodes)
            rest = TOKEN.sub("", original)
            if "{{{" in rest or "}}}" in rest:
                raise ValueError("Chave incompleta no modelo: " + original[:100])
            # Work backwards so a replacement never shifts earlier offsets.
            for match in reversed(list(TOKEN.finditer(original))):
                key = match[1].strip().lower()
                if key not in KEYS:
                    raise ValueError("Chave desconhecida no modelo: " + match[0])
                found.add(key)
                if values is None:
                    continue
                offset = 0
                for n in nodes:
                    text = n.text or ""
                    end = offset + len(text)
                    if offset < match.end() and end > match.start():
                        insert = values[key] if offset <= match.start() else ""
                        n.text = (
                            text[: max(0, match.start() - offset)]
                            + insert
                            + text[max(0, match.end() - offset) :]
                        )
                        n.set(qn("xml:space"), "preserve")
                    offset = end
                    if offset >= match.end():
                        break
    if not found:
        raise ValueError(
            "O modelo deve conter pelo menos uma chave, como {{{comprador}}}."
        )
    return sorted(found)


def read_model(path):
    if path.suffix.lower() != ".docx" or not path.is_file():
        raise ValueError("Selecione um arquivo .docx existente na aba Modelos.")
    try:
        return Document(path)
    except Exception as exc:
        raise ValueError(
            "Não foi possível abrir o DOCX. Confira o arquivo e a proteção por senha."
        ) from exc


def generate(db, data):
    values = normalize(data)
    code = "CTR-" + uuid.uuid4().hex[:12].upper()
    values["registro"] = code
    template, folder = db.settings()
    doc = read_model(template)
    replace(
        doc,
        dict(
            values,
            caminhao=values["veiculo"],
            modelo=values["veiculo"],
            taxa_juros=values["juros"],
            prazo_anos=values["prazo"],
            primeiro_pagamento=values["carencia"],
        ),
    )
    folder.mkdir(parents=True, exist_ok=True)
    word, pdf = (folder / (code + ext) for ext in (".docx", ".pdf"))
    with TemporaryDirectory(dir=folder) as temp:
        source = Path(temp) / word.name
        target = Path(temp) / pdf.name
        doc.save(source)
        engine = convert(source, target)
        if word.exists() or pdf.exists():
            raise FileExistsError("ID já usado. Tente novamente.")
        source.rename(word)
        try:
            target.rename(pdf)
            try:
                db.save(values, template, word, pdf, engine)
            except Exception:
                pdf.unlink()
                raise
        except Exception:
            word.unlink()
            raise
    return word, pdf, engine
