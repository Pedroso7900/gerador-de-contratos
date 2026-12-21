import json
import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
MODEL = BASE / "modelos" / "Financiamento.docx"
HOME = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "GeradorContratos"
SEED = [
    ("Volvo", "FH 540"),
    ("Volvo", "VM 270"),
    ("Mack", "Anthem"),
    ("Mack", "Granite"),
    ("VCE", "Escavadeira EC220"),
    ("VCE", "Pá carregadeira L120"),
]


class Storage:
    def __init__(self, root=HOME):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS config(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS vehicles(id INTEGER PRIMARY KEY AUTOINCREMENT,company TEXT COLLATE NOCASE,model TEXT COLLATE NOCASE, UNIQUE(company,model));
            CREATE TABLE IF NOT EXISTS contracts(id TEXT PRIMARY KEY,created TEXT DEFAULT CURRENT_TIMESTAMP, buyer TEXT,company TEXT,model TEXT,details TEXT,template TEXT,docx TEXT,pdf TEXT,engine TEXT);
            """)
            if db.execute(
                "INSERT OR IGNORE INTO config VALUES ('initialized','1')"
            ).rowcount:
                db.executemany("INSERT INTO vehicles(company,model) VALUES (?,?)", SEED)

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.root / "contratos.sqlite3")) as db, db:
            db.row_factory = sqlite3.Row
            yield db

    def settings(self):
        with self.connect() as db:
            prefs = dict(db.execute("SELECT * FROM config"))
        return Path(prefs.get("template") or MODEL), Path(
            prefs.get("output") or self.root / "Gerados"
        )

    def set(self, key, value):
        with self.connect() as db:
            db.execute("INSERT OR REPLACE INTO config VALUES (?,?)", (key, str(value)))

    def vehicles(self):
        with self.connect() as db:
            return db.execute(
                "SELECT * FROM vehicles ORDER BY company, model"
            ).fetchall()

    def add(self, company, model):
        if not company.strip() or not model.strip():
            raise ValueError("Preencha a empresa e o modelo.")
        with self.connect() as db:
            db.execute(
                "INSERT INTO vehicles(company,model) VALUES (?,?)",
                (company.strip(), model.strip()),
            )

    def remove(self, table, key):
        if table not in ("vehicles", "contracts"):
            raise ValueError("Tabela inválida.")
        with self.connect() as db:
            db.execute(f"DELETE FROM {table} WHERE id=?", (key,))

    def save(self, data, template, docx, pdf, engine):
        with self.connect() as db:
            db.execute(
                """INSERT INTO contracts(id,buyer,company,model,details,template,docx,pdf,engine)
                       VALUES(?,?,?,?,?,?,?,?,?)""",
                (
                    data["registro"],
                    data["comprador"],
                    data["empresa"],
                    data["veiculo"],
                    json.dumps(data, ensure_ascii=False),
                    str(template),
                    str(docx),
                    str(pdf),
                    engine,
                ),
            )

    def history(self):
        with self.connect() as db:
            return db.execute("SELECT * FROM contracts ORDER BY rowid DESC").fetchall()
