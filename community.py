"""Local community catalog. HTTP can submit, never moderate or publish.

Owner CLI is the authority boundary; it is not an authenticated public service.
The database is independent of the live game and contains original audio bytes
only after an explicit owner review.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlsplit
from uuid import uuid4
from semantic import LOCATIONS

REGIONS=("northern-europe","western-europe","eastern-europe","east-africa","west-africa","east-asia","south-asia","middle-east","south-america","north-america","oceania")
PLACES={"general",*REGIONS,*(v["code"] for v in LOCATIONS.values())}
MOODS={"any","calm","building","tense","resolution"}
MAX_AUDIO=24*1024*1024
MAX_LIBRARY=300*1024*1024
MAX_ENTRIES=500
MIME={".mp3":"audio/mpeg",".wav":"audio/wav",".ogg":"audio/ogg",".m4a":"audio/mp4",".flac":"audio/flac",".opus":"audio/ogg"}
ID=re.compile(r"^[0-9a-f]{32}$")
STARTERS=[
 ("The Board Awakens","calm","A spacious instrumental opening theme."),
 ("Across the Borders","building","A restrained theme for journeys and developing positions."),
 ("The Long Game","tense","A sustained, thoughtful tension variant, without panic."),
 ("A Moment of Remembrance","resolution","A dignified reflective closing theme. No conflict spectacle."),
]
def db_path(save=None):
    p=Path(save or os.environ.get("SEMANTIC_SAVE_PATH") or Path(__file__).parent/".semantic-chess"/"session.json")
    return p.with_name(p.name+".community.sqlite3")

def clean(value,label,limit,required=True):
    if not isinstance(value,str):raise ValueError("Invalid "+label)
    value=value.strip()
    if len(value)>limit or (required and not value) or any(ord(c)<32 and c not in "\n\t" for c in value):
        raise ValueError("Invalid "+label)
    return value

def suno_url(value):
    if not value:return ""
    u=urlsplit(clean(value,"Suno link",400))
    if u.scheme!="https" or u.netloc not in ("suno.com","www.suno.com") or not re.fullmatch(r"/(?:s/[A-Za-z0-9_-]{1,100}|song/[A-Za-z0-9-]{1,100})/?",u.path):
        raise ValueError("Expected a Suno share link")
    return "https://suno.com"+u.path.rstrip("/")

def now():return datetime.now(timezone.utc).isoformat()

class Community:
    def __init__(self,path):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        with self.db() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS items (
              id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, credit TEXT NOT NULL,
              place TEXT NOT NULL, mood TEXT NOT NULL, note TEXT NOT NULL, link TEXT NOT NULL,
              rights INTEGER NOT NULL, bounty TEXT, status TEXT NOT NULL, created TEXT NOT NULL,
              review_note TEXT, reviewed TEXT, mime TEXT, digest TEXT, audio BLOB)""")
            for i,(title,mood,note) in enumerate(STARTERS):
                con.execute("""INSERT OR IGNORE INTO items(id,kind,title,credit,place,mood,note,link,rights,status,created)
                    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(f"{i+1:032x}","request",title,"Starter brief","general",mood,note,"",0,"approved","seeded"))

    @contextmanager
    def db(self):
        con=sqlite3.connect(self.path,timeout=5);con.row_factory=sqlite3.Row
        try:
            with con:yield con
        finally:con.close()

    def submit(self,body):
        fields={"kind","title","credit","place","mood","note","link","rights","bounty"}
        if not isinstance(body,dict) or set(body)-fields:raise ValueError("Unexpected submission fields")
        kind=body.get("kind")
        if kind not in ("request","track"):raise ValueError("Invalid contribution type")
        title=clean(body.get("title"),"title",120);credit=clean(body.get("credit"),"credit",80)
        note=clean(body.get("note",""),"significance / brief",1500,required=True)
        place=body.get("place");mood=body.get("mood")
        if not isinstance(place,str) or place not in PLACES or not isinstance(mood,str) or mood not in MOODS:raise ValueError("Invalid place or mood")
        rights=body.get("rights") is True
        link=suno_url(body.get("link",""))
        bounty=body.get("bounty") or None
        if kind=="track" and not rights:raise ValueError("Confirm that you can submit this recording for review")
        if kind=="request" and (link or bounty or rights):raise ValueError("Requests do not carry recording claims")
        if bounty and (not isinstance(bounty,str) or not ID.fullmatch(bounty)):raise ValueError("Invalid bounty reference")
        uid=uuid4().hex
        with self.db() as con:
            con.execute("BEGIN IMMEDIATE")
            if con.execute("SELECT COUNT(*) FROM items").fetchone()[0]>=MAX_ENTRIES:raise ValueError("Local contribution limit reached")
            if bounty and not con.execute("SELECT 1 FROM items WHERE id=? AND kind='request' AND status='approved'",(bounty,)).fetchone():
                raise ValueError("Bounty is not open for contributions")
            con.execute("""INSERT INTO items(id,kind,title,credit,place,mood,note,link,rights,bounty,status,created)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",(uid,kind,title,credit,place,mood,note,link,int(rights),bounty,"pending",now()))
        return {"id":uid,"status":"pending"}

    def public(self):
        with self.db() as con:
            rows=con.execute("""SELECT id,kind,title,credit,place,mood,note,link,bounty,created,digest
                FROM items WHERE status='approved' AND (kind='request' OR audio IS NOT NULL) ORDER BY created,id""").fetchall()
        return {"requests":[dict(r) for r in rows if r["kind"]=="request"],"tracks":[dict(r) for r in rows if r["kind"]=="track"]}

    def pending(self):
        with self.db() as con:
            return [dict(r) for r in con.execute("""SELECT id,kind,title,credit,place,mood,note,link,rights,bounty,status,created
                FROM items WHERE status='pending' ORDER BY created,id""")]

    def moderate(self,uid,action,note,*,file=None,listened=False,rights=False):
        if not isinstance(uid,str) or not ID.fullmatch(uid):raise ValueError("Invalid contribution ID")
        note=clean(note,"review note",1000)
        if action not in ("approve","reject","withdraw"):raise ValueError("Invalid moderation action")
        with self.db() as con:
            con.execute("BEGIN IMMEDIATE")
            row=con.execute("SELECT kind,status,rights FROM items WHERE id=?",(uid,)).fetchone()
            if not row or (action=="withdraw" and row["status"]!="approved") or (action!="withdraw" and row["status"]!="pending"):
                raise ValueError("Contribution is not in the required state")
            audio=mime=digest=None
            if action=="approve" and row["kind"]=="track":
                if not (listened and rights and row["rights"] and file):raise ValueError("Owner must listen, verify rights and supply the reviewed recording")
                path=Path(file);mime=MIME.get(path.suffix.lower())
                if not mime:raise ValueError("Unsupported audio extension")
                with path.open("rb") as f:audio=f.read(MAX_AUDIO+1)
                if not audio or len(audio)>MAX_AUDIO:raise ValueError("Audio must be 1 byte to 24 MiB")
                if con.execute("SELECT COALESCE(SUM(length(audio)),0) FROM items WHERE status='approved'").fetchone()[0]+len(audio)>MAX_LIBRARY:
                    raise ValueError("Local audio library capacity reached")
                digest=sha256(audio).hexdigest()
            elif file or listened or rights:raise ValueError("Recording approval fields apply only to track approval")
            status={"approve":"approved","reject":"rejected","withdraw":"withdrawn"}[action]
            con.execute("""UPDATE items SET status=?,review_note=?,reviewed=?,mime=?,digest=?,audio=?
                WHERE id=?""",(status,note,now(),mime,digest,audio,uid))
        return {"id":uid,"status":status,"sha256":digest}

    def audio(self,uid):
        if not ID.fullmatch(uid):return None
        with self.db() as con:
            row=con.execute("SELECT mime,audio,digest FROM items WHERE id=? AND kind='track' AND status='approved'",(uid,)).fetchone()
        if not row or row["audio"] is None:return None
        if sha256(row["audio"]).hexdigest()!=row["digest"]:raise ValueError("Recording integrity mismatch")
        return row["mime"],row["audio"]

def main():
    p=argparse.ArgumentParser(description="Owner-only local soundtrack moderation")
    p.add_argument("--db",type=Path,default=db_path())
    p.add_argument("action",choices=["pending","approve","reject","withdraw"])
    p.add_argument("id",nargs="?");p.add_argument("--note");p.add_argument("--file",type=Path)
    p.add_argument("--confirm-listened",action="store_true");p.add_argument("--confirm-rights",action="store_true")
    a=p.parse_args();catalog=Community(a.db)
    try:
        result=catalog.pending() if a.action=="pending" else catalog.moderate(a.id,a.action,a.note,file=a.file,listened=a.confirm_listened,rights=a.confirm_rights)
        print(json.dumps(result,indent=2,ensure_ascii=False))
    except (ValueError,OSError,sqlite3.Error) as e:p.exit(1,str(e)+"\n")
if __name__=="__main__":main()
