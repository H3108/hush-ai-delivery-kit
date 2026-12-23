"""Ingest markdown docs into kb.db with embeddings. Usage: python3 ingest.py docs/*.md"""
import os,sys,json,sqlite3
sys.path.insert(0,os.path.dirname(__file__)); from bot import embed,DB
con=sqlite3.connect(DB); con.execute("DROP TABLE IF EXISTS chunks")
con.execute("CREATE TABLE chunks(source TEXT,text TEXT,vec TEXT)")
n=0
for path in sys.argv[1:]:
    text=open(path,encoding="utf-8").read()
    for chunk in [c.strip() for c in text.split("\n\n") if len(c.strip())>20]:
        con.execute("INSERT INTO chunks VALUES(?,?,?)",(os.path.basename(path),chunk,"[]")); n+=1
con.commit(); print(f"ingested {n} chunks")
