"""Private media in the Python web client. Use the caller's bearer for storage RLS."""
import asyncio
import base64
import binascii
import hmac
import json
import hashlib
import os
from uuid import UUID, uuid4

from fastapi import HTTPException, Request, Response

from web_account import CallerAPI
from media_render_contracts import DESIGN, RenderRow
from pydantic import ValidationError
from web_ai import (bad_core, choice, confirm, e, enabled, exact, invalid, link,
                    rows, text, uid, STATES, TERMINAL)
from web_auth import CSRF_COOKIE, valid_id, web_origin

TYPES = {"image/png":"png","image/jpeg":"jpg","image/webp":"webp",
         "video/mp4":"mp4","video/webm":"webm","video/quicktime":"mov","video/x-matroska":"mkv","image/bmp":"bmp",
         "audio/wav":"wav","audio/mpeg":"mp3","audio/aiff":"aiff","audio/flac":"flac","audio/ogg":"ogg","audio/mp4":"m4a",
         "text/vtt":"vtt","application/x-subrip":"srt"}
MAX_FILE = 32 * 1024 * 1024
BUCKET = "thinkframe-media"


def install_media(app, *, invoke, access, ui, action, hidden, read_form, redirect,
                  csrf_value, workflows_enabled, transport):
    storage = CallerAPI(transport)
    transfers = asyncio.Semaphore(2)

    def available():
        return workflows_enabled() and enabled("THINKFRAME_MEDIA_STORAGE_ENABLED")

    def speech(workspace):
        return enabled("THINKFRAME_LOCAL_SPEECH") and os.getenv("THINKFRAME_SPEECH_WORKSPACE") == workspace

    async def call(session, workspace, operation, **body):
        if not available():
            raise HTTPException(404, "Private media is disabled")
        result = rows(await invoke(session, "POST", "/v1/workflows",
            {"workspace_id":workspace,"operation":operation,**body},array=True),20)
        prefix = workspace + "/" + str(session.user_id) + "/"
        for item in result:
            path = item.get("path")
            if (item.get("workspace_id") != workspace or item.get("actor_id") != str(session.user_id)
                    or not isinstance(path,str) or not path.startswith(prefix)):
                bad_core()
            name, _, extension = path[len(prefix):].partition(".")
            uid(name,upstream=True)
            if extension not in TYPES.values():
                bad_core()
            if operation == "speech":
                uid(item.get("id"),upstream=True)
                if extension not in ("wav","aiff","mp3","flac","ogg","m4a","mp4","mov","webm","mkv") or item.get("state") not in STATES:
                    bad_core()
        return result

    @app.get("/app/workspaces/{workspace_id}/media")
    async def library(request: Request, workspace_id: UUID):
        session,row = await access(request,workspace_id)
        workspace = str(workspace_id)
        path = f"/app/workspaces/{workspace}/media"
        if not available() or row["role"] == "viewer":
            return ui(request,"Private media","<p>Private media requires an enabled library and write access.</p>",row=row)
        files = await call(session,workspace,"media_list")
        content = (
            '<p>Up to 20 private files of 32 MiB each. Empty upload slots expire after 15 minutes.</p>'
            '<form class="web-form" data-media-upload="true" method="post" action="'+path+'/upload">'
            + hidden("csrf",csrf_value(request)) +
            '<label>Private title (120 UTF-8 bytes)<input required name="title" maxlength="120"></label>'
            '<label>Image, audio, video or subtitle<input type="file" required name="source" accept="'+','.join((*TYPES,'audio/x-aiff','image/x-ms-bmp','.srt','.vtt'))+'"></label>'
            + confirm("Upload a new private copy to this workspace") +
            '<button disabled type="submit">Upload file</button><output role="status"></output></form>'
            '<noscript>File uploads require JavaScript.</noscript>'+link(path,"Refresh private files"))
        if not files:
            content += "<p>No private files yet.</p>"
        for item in files:
            name = item["path"].rsplit("/",1)[1]
            reference = hidden("name",name)
            content += "<article><h2>"+e(item["title"])+"</h2><p>"+e(item["created_at"])+" · "+e(name.split(".")[1])+"</p>"
            content += action(request,path+"/download",reference,"Download private copy")
            if speech(workspace) and name.endswith((".wav",".aiff",".mp3",".flac",".ogg",".m4a",".mp4",".mov",".webm",".mkv")):
                content += "<p>Uncompressed PCM WAV or AIFF, 8/16/24/32-bit, mono or stereo, 8–48 kHz, 0.25–20 seconds, up to 4 MiB.</p>"
                content += action(request,path+"/submit",reference+hidden("id",str(uuid4()))+
                    confirm("Let the local speech worker read this audio and retain its transcript for up to 24 hours"),"Transcribe")
            content += action(request,path+"/delete",reference+confirm("Permanently delete this file"),"Delete file")+"</article>"
        content += "<h2>Neural media</h2>"+link(path+"/neural","Open approved models and generation jobs")
        content += "<h2>Background renders</h2>"+link(path+"/renders","Open private background renders")
        content += "<h2>Transcripts</h2>"+link(path+"/speech","Open private speech history")
        return ui(request,"Private media",content,row=row)

    async def neural_call(session, workspace, op, **params):
        result=await invoke(session,"POST","/v1/workflows",{"workspace_id":workspace,
            "operation":"neural_media","action":op,**params})
        if (not isinstance(result,dict) or result.get("actor_id")!=str(session.user_id)
                or result.get("workspace_id")!=workspace
                or any(job.get("actor_id")!=str(session.user_id) or job.get("workspace_id")!=workspace
                       for job in rows(result.get("jobs"),20))
                or any(r.get("workspace")!=workspace for r in rows(result.get("deployments"),16))):
            bad_core()
        return result

    @app.get("/app/workspaces/{workspace_id}/media/neural")
    async def models(request: Request,workspace_id: UUID):
        session,row=await access(request,workspace_id)
        if not available() or row["role"]=="viewer":
            raise HTTPException(404,"Private media unavailable")
        workspace=str(workspace_id)
        path=f"/app/workspaces/{workspace}/media/neural"
        return await media_results(request,session,row,workspace,path,None)

    @app.post("/app/workspaces/{workspace_id}/media/neural/search")
    async def search_media(request:Request,workspace_id:UUID):
        session,row=await access(request,workspace_id)
        if not available() or row["role"]=="viewer":
            raise HTTPException(404,"Private media unavailable")
        values=await read_form(request)
        exact(values,"query")
        return await media_results(request,session,row,str(workspace_id),
            f"/app/workspaces/{workspace_id}/media/neural",text(values["query"],100))

    async def media_results(request,session,row,workspace,path,query):
        result=await neural_call(session,workspace,"list",query=query)
        content=link(path,"Refresh models and jobs")+"<p>Private storage for up to 24 hours.</p>"
        content+=action(request,path+"/search",'<label>Prompts, filenames or visual answers<input required maxlength="100" name="query"></label>',"Find private results")
        if query and not result["jobs"]:
            content+="<p>No retained results match.</p>"
        if not query and not result["deployments"]:
            content+="<p>No approved model is configured for this workspace.</p>"
        for route in result["deployments"]:
            content+="<h2>"+e(route["family"])+" · "+e(route["model"])+"</h2><pre>"+e(json.dumps(route,indent=2))+"</pre>"
            accepted=result["inputs"].get(route["family"],[])
            presets=result["presets"].get(route["family"],[])
            vision=bool(accepted)
            source=hidden("source","")
            caption=hidden("caption_source","")
            if vision:
                compatible=[x for x in rows(result["sources"],20) if x["mime"] in accepted]
                if not compatible:
                    content+="<p>Upload a private file up to 4 MiB ("+e(", ".join(accepted))+").</p>"
                    continue
                source='<label>Private upload<select required name="source">'+''.join(
                    '<option value="'+e(x["token"])+'">'+e(x["title"]+" · "+x["mime"]+" · "+x["object"])+'</option>'
                    for x in compatible)+'</select></label>'
                if route["family"]=="video-understanding":
                    caption_rows=[x for x in rows(result["sources"],20) if x["mime"] in ("text/vtt","application/x-subrip")]
                    caption='<label>Optional subtitle or caption file<select name="caption_source"><option value="">No sidecar captions</option>'+''.join(
                        '<option value="'+e(x["token"])+'">'+e(x["title"]+" · "+x["mime"])+'</option>'
                        for x in caption_rows)+'</select></label>'
                    source+=caption+'<p>Sampled frames, local audio transcript and optional sidecar captions share one source-bound job.</p>'
                else:
                    source+=caption
            else:
                source+=caption
            fields=('<label>Question, prompt or speech text<input name="prompt" maxlength="512" required></label>'
                    '<label>Seed<input name="seed" type="number" min="0" max="2147483647" required value="0"></label>')
            if presets:
                fields=hidden("seed","0")+'<label>Offline operation<select name="prompt" required>'+''.join(
                    '<option>'+e(x)+'</option>' for x in presets)+'</select></label>'
            content+=action(request,path+"/submit",hidden("id",str(uuid4()))+hidden("route",json.dumps(route))+source
                +fields+confirm("Use this exact deployment and retain the result privately"),"Process private upload" if vision else "Generate locally")
        for job in result["jobs"]:
            ref=hidden("id",uid(job["id"],upstream=True))
            content+="<h3>"+e(job["route"]["model"])+" · "+e(job["state"])+"</h3><pre>"+e(json.dumps(job,indent=2))+"</pre>"
            if job["state"] in ("queued","running"):
                content+=action(request,path+"/cancel",ref+confirm(),"Cancel generation")
            else:
                if job["state"]=="succeeded":
                    content+=action(request,path+"/preview",ref,"Preview private result")
                    content+=action(request,path+"/download",ref,"Download verified bytes")
                content+=action(request,path+"/erase",ref+confirm("Erase prompt and private result"),"Erase")
        return ui(request,"Private generation and processing",content,row=row)

    @app.post("/app/workspaces/{workspace_id}/media/neural/{operation}")
    async def neural_action(request:Request,workspace_id:UUID,operation:str):
        session,row=await access(request,workspace_id)
        if not available() or row["role"]=="viewer":
            raise HTTPException(404,"Private media unavailable")
        op=choice(operation,("submit","cancel","erase","preview","download"))
        read=op in ("preview","download")
        values=await read_form(request)
        if not read and values.pop("confirm",None)!="yes":
            invalid()
        exact(values,"id",*(["route","prompt","seed","source","caption_source"] if op=="submit" else []))
        workspace=str(workspace_id)
        params={"id":uid(values["id"]),"consent":op in ("submit","erase")}
        if op=="submit":
            try:
                params.update(route=json.loads(values["route"]),source=values["source"] or None,
                    caption_source=values["caption_source"] or None,prompt=values["prompt"],seed=int(values["seed"]))
            except (ValueError,RecursionError):
                invalid()
        result=await neural_call(session,workspace,"read" if read else op,**params)
        if read:
            if len(result["jobs"])!=1 or result["jobs"][0]["id"]!=params["id"]:
                bad_core()
            job=result["jobs"][0]
            if job["state"]!="succeeded" or not job.get("data"):
                raise HTTPException(409,"Generation not ready")
            receipt=job["receipt"]
            data=base64.b64decode(job["data"],validate=True)
            mime=receipt["mime"]
            if (not 44<=len(data)<=524288 or mime not in ("image/png","audio/wav","video/mp4","text/plain","application/x-subrip","text/vtt")
                or len(data)!=receipt["bytes"] or hashlib.sha256(data).hexdigest()!=receipt["sha256"]):
                bad_core()
            display="inline" if op=="preview" else "attachment"
            return Response(data,media_type=mime,headers={"X-Content-Type-Options":"nosniff",
                "Cache-Control":"private, no-store","Content-Security-Policy":"default-src 'none'; media-src 'self'; img-src 'self'; sandbox",
                "Content-Disposition":display+'; filename="'+params["id"]+"."+("txt" if mime=="text/plain" else TYPES[mime])+'"'})
        return redirect(f"/app/workspaces/{workspace}/media/neural")

    async def render_call(session, workspace, operation, **body):
        if not available():
            raise HTTPException(404,"Private rendering is disabled")
        result = rows(await invoke(session,"POST","/v1/workflows",{
            "operation":"media_render","workspace_id":workspace,"action":operation,**body},array=True),20)
        try:
            jobs=[RenderRow.model_validate(item) for item in result]
        except ValidationError:
            bad_core()
        if (len({job.id for job in jobs})!=len(jobs)
                or any(str(job.workspace_id)!=workspace or str(job.actor_id)!=str(session.user_id)
                       or (operation!="read" and job.artifact is not None) for job in jobs)):
            bad_core()
        if operation in ("submit","read") and (len(jobs)!=1 or str(jobs[0].id)!=body["id"]):
            bad_core()
        return jobs

    @app.get("/app/workspaces/{workspace_id}/media/renders")
    async def render_history(request: Request, workspace_id: UUID):
        session,row=await access(request,workspace_id)
        workspace=str(workspace_id)
        path=f"/app/workspaces/{workspace}/media/renders"
        if not available() or row["role"]=="viewer":
            raise HTTPException(404,"Private rendering unavailable")
        jobs=await render_call(session,workspace,"list")
        preset='{"kind":"graphic","palette":[[20,25,40],[240,170,60]],"shapes":[{"kind":"oval","x":24,"y":24,"w":80,"h":80,"color":1}]}'
        melody='{"kind":"melody","duration_ms":1000,"notes":[{"start_ms":0,"length_ms":450,"frequency_hz":440,"gain":600}]}'
        content=link(path.rsplit("/",1)[0],"Private files")+" · "+link(path,"Refresh renders")
        content+="<p>Local procedural graphics (128 × 128 BMP) and melodies (up to two seconds of PCM WAV). Designs and results expire after 24 hours. No hosted call.</p>"
        content+="<p>Melody example:</p><pre>"+e(melody)+"</pre>"
        content+=action(request,path+"/submit",hidden("id",str(uuid4()))+
            '<label>Reviewed design JSON<textarea name="design" rows="10" maxlength="8192" required>'+e(preset)+'</textarea></label>'+
            confirm("Authorize this exact design and retain the result privately for up to 24 hours"),"Submit render")
        for job in jobs:
            content+="<article><h2>"+e(job.state)+" · "+e(job.mime)+"</h2><p>"+e(str(job.id))+" · Expires "+e(str(job.expires_at))+"</p>"
            if job.state=="succeeded":
                content+=action(request,path+"/read",hidden("id",str(job.id)),"Download verified artifact")
            operation="erase" if job.state in TERMINAL else "cancel"
            content+=action(request,path+"/"+operation,hidden("id",str(job.id))+confirm(),
                "Erase design and artifact" if operation=="erase" else "Request cancellation")+"</article>"
        return ui(request,"Private background renders",content,row=row)

    @app.post("/app/workspaces/{workspace_id}/media/renders/{operation}")
    async def render_action(request: Request, workspace_id: UUID, operation: str):
        session,row=await access(request,workspace_id)
        if not available() or row["role"]=="viewer":
            raise HTTPException(404,"Private rendering unavailable")
        operation=choice(operation,("submit","read","cancel","erase"))
        values=await read_form(request)
        if operation!="read" and values.pop("confirm",None)!="yes":
            invalid()
        exact(values,"id",*(["design"] if operation=="submit" else []))
        workspace=str(workspace_id)
        job_id=uid(values["id"])
        body={"id":job_id}
        if operation=="submit":
            try:
                body["design"]=DESIGN.validate_json(text(values["design"],8192)).model_dump(mode="json")
            except ValidationError:
                invalid()
        if operation in ("submit","erase"):
            body["consent"]=True
        jobs=await render_call(session,workspace,operation,**body)
        if operation=="read":
            job=jobs[0]
            if job.state!="succeeded" or job.artifact is None:
                raise HTTPException(409,"Artifact not ready")
            return Response(bytes.fromhex(job.artifact["hex"]),media_type="application/octet-stream",headers={
                "X-Content-Type-Options":"nosniff","Cache-Control":"private, no-store",
                "Content-Security-Policy":"default-src 'none'; sandbox",
                "Content-Disposition":'attachment; filename="'+str(job.id)+"."+TYPES[job.mime]+'"'})
        return redirect(f"/app/workspaces/{workspace}/media/renders")

    @app.get("/app/workspaces/{workspace_id}/media/speech")
    async def history(request: Request, workspace_id: UUID):
        session,row = await access(request,workspace_id)
        workspace = str(workspace_id)
        path = f"/app/workspaces/{workspace}/media"
        jobs = await call(session,workspace,"speech",action="list")
        content = link(path,"Private files")+" · "+link(path+"/speech","Refresh history")
        if not jobs:
            content += "<p>No retained transcripts.</p>"
        for job in jobs:
            content += "<article><h2>"+e(job["state"])+"</h2><p>"+e(job["path"].rsplit("/",1)[1])+" · Expires "+e(job["expires_at"])+"</p>"
            if job["state"]=="succeeded" and job.get("text"):
                content += "<pre>"+e(job["text"])+"</pre><p>Review for recognition errors.</p>"
            operation = "erase" if job["state"] in TERMINAL else "cancel"
            content += action(request,path+"/"+operation,hidden("id",job["id"])+confirm(),
                              "Erase transcript" if operation=="erase" else "Request cancellation")+"</article>"
        return ui(request,"Local speech recognition",content,row=row)

    @app.post("/app/workspaces/{workspace_id}/media/upload")
    async def upload(request: Request, workspace_id: UUID):
        cookie = request.cookies.get(CSRF_COOKIE)
        token = request.headers.get("x-csrf-token")
        if (request.headers.get("origin")!=web_origin() or not valid_id(cookie)
                or not valid_id(token) or not hmac.compare_digest(cookie,token)):
            raise HTTPException(403,"Invalid upload origin or token")
        if not available():
            raise HTTPException(404,"Private media is disabled")
        session,row = await access(request,workspace_id)
        if row["role"]=="viewer":
            raise HTTPException(403,"Write access required")
        workspace = str(workspace_id)
        mime = choice(request.headers.get("content-type"),TYPES)
        encoded = text(request.headers.get("x-media-title",""),160)
        try:
            title = text(base64.b64decode(encoded,validate=True).decode("utf-8").strip(),120)
        except (UnicodeError, binascii.Error, ValueError):
            invalid()
        if not title.isprintable() or request.headers.get("x-private-copy")!="yes":
            invalid()
        if transfers.locked():
            raise HTTPException(429,"Transfer capacity reached")
        async with transfers, asyncio.timeout(55):
            data = bytearray()
            async for chunk in request.stream():
                if len(data)+len(chunk)>MAX_FILE:
                    raise HTTPException(413,"File exceeds 32 MiB")
                data.extend(chunk)
            if not data:
                invalid()
            reserved = await call(session,workspace,"media_reserve",title=title,mime=mime)
            if len(reserved)!=1 or not reserved[0]["path"].endswith("."+TYPES[mime]):
                bad_core()
            path = reserved[0]["path"]
            result = await storage.call(session,"POST","/storage/v1/object/"+BUCKET+"/"+path,
                content=bytes(data),extra_headers={"Content-Type":mime,"x-upsert":"false","Cache-Control":"max-age=0"})
            if not isinstance(result,dict) or result.get("Key")!=BUCKET+"/"+path:
                bad_core()
        return Response(status_code=204, headers={"Cache-Control":"no-store"})

    @app.post("/app/workspaces/{workspace_id}/media/{operation}")
    async def file_action(request: Request, workspace_id: UUID, operation: str):
        session,_ = await access(request,workspace_id)
        workspace = str(workspace_id)
        path = f"/app/workspaces/{workspace}/media"
        values = await read_form(request)
        if operation!="download" and values.pop("confirm",None)!="yes":
            invalid()
        if operation in ("cancel","erase"):
            exact(values,"id")
            await call(session,workspace,"speech",action=operation,id=uid(values["id"]))
            return redirect(path+"/speech")
        choice(operation,("submit","download","delete"))
        exact(values,"name",*(["id"] if operation=="submit" else []))
        key = workspace+"/"+str(session.user_id)+"/"+values["name"]
        if not any(item["path"]==key for item in await call(session,workspace,"media_list")):
            raise HTTPException(404,"Private file not found")
        if operation=="submit":
            if not speech(workspace) or not key.endswith((".wav",".aiff",".mp3",".flac",".ogg",".m4a",".mp4",".mov",".webm",".mkv")):
                invalid()
            await call(session,workspace,"speech",action="submit",id=uid(values["id"]),path=key,consent=True)
            return redirect(path+"/speech")
        if operation=="delete":
            result = await storage.call(session,"DELETE","/storage/v1/object/"+BUCKET,body={"prefixes":[key]})
            if len(rows(result,1))!=1 or result[0].get("name")!=key:
                bad_core()
            return redirect(path)
        if transfers.locked():
            raise HTTPException(429,"Transfer capacity reached")
        async with transfers, asyncio.timeout(55):
            data = await storage.call(session,"GET","/storage/v1/object/authenticated/"+BUCKET+"/"+key,
                binary=True,limit=MAX_FILE,extra_headers={"Accept-Encoding":"identity"})
        return Response(data,media_type="application/octet-stream",headers={
            "X-Content-Type-Options":"nosniff","Cache-Control":"private, no-store",
            "Content-Security-Policy":"default-src 'none'; sandbox",
            "Content-Disposition":'attachment; filename="thinkframe.'+key.rsplit(".",1)[1]+'"'})
